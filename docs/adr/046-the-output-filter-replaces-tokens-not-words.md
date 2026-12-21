# 046 — The output filter replaces tokens, not the words around them

**Status**: Accepted — shipped in 2.8.7
**Date**: 2026-12-20

## Context

`src/server/output_filter.cyr` was a faithful port of `rust-old/src/server/output_filter.rs`. A key was any occurrence of a prefix, to the
next whitespace. An address was a run of letters, an `@`, and a run with a dot in it. The Rust line never called it
([ADR 020](020-output-filter-wired-into-task-output.md)), so nobody had seen what it does to a file.

thoth, a coding agent, takes the `[lib.guard]` bundle and runs `agnosai_output_redact` over everything a tool answers before the model
reads it. Reproduced there:

| Text | What the model read |
|---|---|
| `className="task-list active"` | `className="ta[REDACTED] active"` |
| `flask-cors==4.0.0` | `fla[REDACTED]` |
| `lodash@4.17.21` | `[REDACTED]` |
| `git@github.com:org/repo` | `[REDACTED]:org/repo` |
| `const k = "AKIA…";` | `const k = "[REDACTED]`, without its quote and semicolon |
| `Authorization: Bearer eyJ…` | `Authorization: [REDACTED]eyJ…`, **the word gone and the token left** |

An agent that edits what it read writes that back. It was quadratic too: a megabyte of `x` took minutes, and each replacement rebuilt the
whole text on a heap that never frees. This file's header called the `Bearer` behaviour the oracle's and pinned it. The Rust line is
history and not a spec.

## Decision

**What is replaced is the secret, all of it and nothing else, and only where one is.**

| | Counts when | What goes |
|---|---|---|
| AWS | `AKIA` or `ASIA`, 16 capitals or digits, and then no letter or digit | the 20 characters |
| GitHub | `ghp_`, `gho_`, `ghr_`, `ghs_`, `ghu_` and 20 or more letters and digits | to the first that is neither |
| GitHub App | `ghs_` or `ghu_`, letters and digits and `_` or nothing, and `eyJ`; 20 or more in all | with `.`, `_` and `-` too |
| GitHub, fine-grained | `github_pat_` and 20 or more letters, digits and `_` | to the first that is none |
| `sk-` | 20 or more letters, digits, `_` and `-`, one of them a digit or a capital | to the first that is none |
| Slack | `xox`, a letter, `-`, and 10 or more letters, digits and `-` | to the first that is none |
| `Bearer` | in any case, spaces, and 16 or more of `A-Za-z0-9._~+/=-` with a digit | the token; the word stays |
| A URL's password | `://user:password@` a host with a dot in it | the password |
| Email | below | the address |
| SSN | `NNN-NN-NNNN` with no digit against either end | the 11 characters |

- **A token starts at a boundary**: the byte before is no letter, digit or `_`. The `n`, `r` or `t` of an escape is not one either, as
  the `\n` of a JSON string is two bytes and a key after it is a key.
- **An address** is letters, digits, `.`, `_`, `+` and `-` with a letter, a digit or `_` last, an `@`, and labels with single dots between
  them, the last of two or more letters. A `.` or `-` after it is the sentence's. **It is not one when** the domain starts as a version does
  (`1.2`, `v1.2`), or ends as an image or a systemd unit does (`logo@2x.png`, `getty@tty1.service`); when a `(` follows, which is a call;
  when a `:` and a path follow, which is where `scp` and git go, unless it is a password itself (`user:secret@host.com:8080`); when the
  local part is `git`, `this` or `super`; or when it is `$NAME`.
- **`scan` and `redact` are one walk.** What one finds the other replaces. A phone number and a leaked prompt are found and not replaced, as
  before.
- **The walk is linear and holds no state of its own.** It keeps six words on its caller's stack. With nothing to replace, the answer is the
  text it was given: a caller that keeps it longer than the original clones it.
- **`agnosai_output_redact_upto_a` answers the first `cap` bytes of a redacted text**, for a caller about to cut it. The tool loop gave the
  filter 256 bytes past its cut, which was enough while a prefix was a key by itself.

**Checked against the vendors, 2026-12-20.** AWS publishes the two prefixes, and shows 16 characters after one. Slack publishes `xoxb-` and
`xoxp-`, and shows tokens as short as 17 characters after the dash. RFC 6750 has the `Bearer` characters, and any number of spaces.
**GitHub is where this differs from what was asked for**: since October 2026 every installation token, an Actions `GITHUB_TOKEN` among them,
is `ghs_<app id>_<JWT>`, about 520 characters, and 20 letters and digits never come. GitHub's own expression is `ghs_[A-Za-z0-9\.\-_]{36,}`,
which also takes `ghs_client.installation.get_access_token`, so a JWT's first three letters are asked for. `ghu_` is theirs too, and was in no
list here.

## Consequences

- **Positive**: over 41 MB of Python and JavaScript packages and 92 MB of Go's own source, what is replaced is people's addresses and
  the passwords in example URLs.
- **Positive**: a megabyte of the worst text found takes 60 ms, and an ordinary one 7.
- **Negative**: a token that is short, or whose vendor changes its shape, is let through where any text after a prefix was taken. The
  filter is no boundary, as ADR 020 says, and what it lets through now it mostly mangled before.
- **Negative**: a key written against the end of a terminal colour (`ESC[32m`) or a percent escape (`%3D`) is not found, as the byte before
  it is a letter or a digit.
- **Negative**: some that are not addresses still read as one: `sk-ssh-ed25519@openssh.com`, an SSH algorithm's name; `m.Path@m.Version`;
  GNOME's `[method@Pango.Layout.get]`. An address after a login and a colon does not: `bob@example.com:hunter2` is what `scp` takes.
- **Neutral**: a scan reports two kinds it did not, `GitHub App user token` and `password in a URL`. `AGNOSAI_API_KEY_PATTERNS` is 12.
- **Neutral**: not looked for, as before: Stripe's `sk_live_`, which `sk-` never matched for all its description says, Slack's `xapp-` and
  `xwfp-`, a private key's PEM, and a password for a host with no dot.

## Alternatives considered

- **Keep the substrings and let thoth filter first.** Every consumer would then carry the rules, and only the scanner can say what it means.
- **A regular expression for each.** The stdlib's engine is there, but ten passes cost ten times one, and each rule here is a dozen lines.
- **An address's domain by a list of real top-level domains.** It is 1,400 names that change monthly, and `.rs`, `.py`, `.sh` and `.md` are
  among them.
- **Entropy**, as some scanners measure. It tells a key from a word, not from a hash, and source is full of hashes.
