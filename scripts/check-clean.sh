#!/usr/bin/env bash
# The cleanliness gate: fmt, lint, doc, vet, deny, deps --verify, generated sources.
#
# CLAUDE.md's work loop runs these at steps 2 and 6, but until 2026-07-31 CI ran
# none of them — only the symbol check, build, and test. The drift that caused
# was not hypothetical: `cyrius doc --check` had accumulated **31 undocumented
# public symbols** across five modules, and `cyrius lint` four untracked
# deferrals, none of which any pipeline would ever have reported.
#
# `cyrius fmt`, `cyrius lint` and `cyrius doc` all take a FILE. Written bare they
# print usage and exit 1 — which a gate that only checks the exit code reads as
# a failure, and a gate that ignores it reads as a pass over zero files. Both
# are wrong, so this loops explicitly.
set -uo pipefail

fail=0
note() { printf '  %s\n' "$1"; }

# --- fmt: src/ AND tests/ ------------------------------------------------
# Test files are covered deliberately. CLAUDE.md calls this out because a
# `src/`-only sweep is the easy mistake, and `.tcyr` files are two-fifths of the
# tree by count.
#
# `benches/*.bcyr` are covered too, added 2026-08-10. They were in neither this
# loop nor CI, and three of the six had rotted into hard compile errors against a
# src/ that moved under them — 50 of 79 benchmarks silently not running. fmt and
# lint below would not have caught that (only compiling does, which is now a CI
# step), but leaving benches/ out of the sweep entirely is what let it go unseen.
n=0
for f in $(find src -name "*.cyr" | sort) $(find tests -name "*.tcyr" | sort) \
         $(find benches -name "*.bcyr" | sort) \
         $(find examples -name "*.cyr" 2>/dev/null | sort); do
    [ -e "$f" ] || continue
    n=$((n + 1))
    if ! cyrius fmt "$f" --check >/dev/null 2>&1; then
        note "fmt: $f"
        fail=1
    fi
done
echo "fmt: $n files"

# --- lint: warnings and untracked deferrals ------------------------------
# A deferral comment ("deferred", "not yet", "TODO") must cross-reference a
# CHANGELOG, issue, or roadmap entry on the SAME line, or carry `#skip-lint`.
# The rule is what keeps a deferral from quietly becoming permanent.
#
# `tests/` too, since 2.2.2 (roadmap B31). Until then fmt covered the suites and lint did
# not, so a test line over 120 characters or an untracked deferral passed the gate: 68
# findings across 19 suites at 2.2.1. A literal that cannot be wrapped without changing
# its bytes (a hex vector, an embedded program, a request) carries `#skip-lint`.
n=0
for f in $(find src -name "*.cyr" | sort) $(find tests -name "*.tcyr" | sort) \
         $(find benches -name "*.bcyr" | sort) $(find examples -name "*.cyr" 2>/dev/null | sort); do
    [ -e "$f" ] || continue
    n=$((n + 1))
    out=$(cyrius lint "$f" 2>&1)
    d=$(printf '%s' "$out" | grep -oE '^[0-9]+ untracked' | grep -oE '^[0-9]+' || echo 0)
    w=$(printf '%s' "$out" | grep -oE '^[0-9]+ warnings' | grep -oE '^[0-9]+' || echo 0)
    if [ "${d:-0}" != "0" ] || [ "${w:-0}" != "0" ]; then
        note "lint: $f — ${d:-0} untracked deferral(s), ${w:-0} warning(s)"
        printf '%s\n' "$out" | grep -E 'deferral line|warning' | sed 's/^/      /'
        fail=1
    fi
done
echo "lint: $n files"

# --- doc: every public symbol documented ---------------------------------
# examples/ too — an example whose functions are undocumented is a worse example
# than one that does not exist, since it is read more than it is run.
n=0
for f in $(find src -name "*.cyr" | sort) \
         $(find examples -name "*.cyr" 2>/dev/null | sort); do
    [ -e "$f" ] || continue
    n=$((n + 1))
    if ! out=$(cyrius doc --check "$f" 2>&1); then
        note "doc: $f"
        printf '%s\n' "$out" | grep 'undocumented:' | sed 's/^/      /'
        fail=1
    fi
done
echo "doc: $n files"

# --- doctest: the `# >>>` blocks actually run ----------------------------
# Added 2026-08-10. `cyrius doctest` EXISTS — an earlier claim in this tree that
# "Cyrius has no doctest runner" was wrong, and nothing was running the one
# doctest the port has. It takes a single FILE and has no sweep, so this loops.
#
# Only files that contain a `# >>>` block are worth invoking it on: on a file
# with none it reports "0 passed, 0 failed" and exits 0, so a blanket sweep is
# just slow rather than wrong.
n=0
for f in $(grep -rl '^# >>>' src examples 2>/dev/null | sort); do
    n=$((n + 1))
    if ! out=$(cyrius doctest "$f" 2>&1) || ! printf '%s' "$out" | grep -q ', 0 failed'; then
        note "doctest: $f"
        printf '%s\n' "$out" | tail -3 | sed 's/^/      /'
        fail=1
    fi
done
echo "doctest: $n files"

# --- vet + deny: the dependency gates ------------------------------------
if ! cyrius vet src/main.cyr >/dev/null 2>&1; then
    note "vet: src/main.cyr"
    fail=1
fi
if ! cyrius deny src/main.cyr >/dev/null 2>&1; then
    note "deny: src/main.cyr"
    fail=1
fi
echo "vet + deny: ok"

# --- deps --verify: cyrius.lock describes the lib/ actually on disk ------
# Added 2026-08-03 after finding lib/kavach.cyr was 3.11.0 while cyrius.lock
# recorded 3.9.3's sha256 and cyrius.cyml pinned `tag = "3.9.3"`. Nothing
# reported it: every other gate reads src/, and the build happily compiles
# whatever bytes lib/ holds.
#
# The mechanism is that each [deps.NAME] carries `path = "../NAME"` alongside
# `git`/`tag`, and the local path WINS. So a developer whose sibling checkout
# has moved ahead builds against a version the manifest does not name, while CI
# — which has no sibling checkouts — resolves the tag and builds something
# else. Here that was kavach 3.11.0 locally against 3.9.3 in CI.
#
# Mutation-verified: restoring the stale 3.9.3 hash makes this print
# `FAIL: lib/kavach.cyr (hash mismatch)` and exit 1.
if ! out=$(cyrius deps --verify 2>&1); then
    note "deps --verify: cyrius.lock does not match lib/"
    printf '%s\n' "$out" | grep -E 'FAIL|failed' | sed 's/^/      /'
    fail=1
fi
echo "deps --verify: $(printf '%s' "$out" | grep -oE '^[0-9]+ verified' || echo 'ok')"

# --- lib/ actually matches the pinned toolchain snapshot -----------------
# Added 2026-08-03. This is NOT redundant with `deps --verify` above, and the
# difference is the whole reason it exists:
#
#   * `deps --verify` compares cyrius.lock against lib/ on disk. The lock is
#     WRITTEN FROM disk, so it can only catch a lock that has gone stale — never
#     a lib/ that has.
#   * This compares lib/ against ~/.cyrius/versions/<pin>/lib, i.e. against what
#     the pin actually says the stdlib is.
#
# Proven necessary the day it was added: after `cyrius lib sync --full` +
# `cyrius deps` for the 6.5.6 bump, `lib/vani.cyr` was still 1.1.2 against the
# snapshot's 1.1.3 — and `deps --verify` reported "105 verified, 0 failed",
# because the lock had been regenerated from the stale file.
#
# Root cause, confirmed by controlled mutation: **`cyrius lib sync` skips on
# file SIZE, not content.** A same-size edit survives `--full` (a one-character
# swap is not restored); a size-changing edit is synced. A version-comment bump
# like `1.1.2` -> `1.1.3` is exactly size-neutral, so a patch release whose only
# change is the stamp never lands. Filed upstream.
# **Recursive**, and that is not cosmetic. `cyrius lib sync` copies only the
# top level, so the snapshot's `unicode/` subdirectory never lands — and since
# `src/sandbox/oci.cyr` began calling `unicode_category` for oracle-exact
# `is_alphanumeric`, those files are load-bearing and vendored BY HAND. Nothing
# upstream will keep them current, so this gate is the only thing that notices
# when they go stale.
_snap="$HOME/.cyrius/versions/$(grep '^cyrius = ' cyrius.cyml | sed 's/.*"\(.*\)"/\1/')/lib"
if [ -d "$_snap" ]; then
    # **No file is allowed to differ.** An allowance for `sakshi.cyr` lived here
    # from 2026-08-05 to 2026-08-07 and is gone: the tree built 2.4.7 while the
    # pin shipped 2.4.8, silently reverting the `i64::MIN` decimal fix.
    #
    # The cause was **not** the siblings' vendored `lib/`, which is what the old
    # comment here claimed. sigil and bote declare `[deps.sakshi]` in their own
    # manifests at an older tag, and `cyrius deps` overlays that transitive
    # resolution on top of the `lib sync --full` snapshot — on every `cyrius
    # build`, since build performs an implicit resolve. Bumping those tags fixed
    # it; agnosai now also pins `[deps.sakshi]` itself so a lagging sibling
    # cannot reintroduce it. See the comment on that pin in `cyrius.cyml`.
    #
    # ⚠ This gate is the **only** thing that catches the class. `deps --verify`
    # cannot: the lock is written *from disk*, so a downgraded file just gets its
    # downgraded hash recorded and the check reports success.
    n=0
    for f in $(cd "$_snap" && find . -name '*.cyr' | sed 's|^\./||' | sort); do
        [ -e "lib/$f" ] || { note "lib: $f missing from lib/"; fail=1; continue; }
        if ! cmp -s "lib/$f" "$_snap/$f"; then
            note "lib: $f differs from the $(basename "$(dirname "$_snap")") snapshot"
            fail=1
        fi
        n=$((n + 1))
    done
    echo "lib snapshot: $n files"
else
    note "lib snapshot: $_snap not found — cannot verify lib/ against the pin"
    fail=1
fi

# --- a library is cited by function, not by line ------------------------
# `lib/` is re-vendored at every dependency move, so a line number in a comment is wrong from the
# next one on: at 2.7.4, four of 102 still pointed at what they named. Name the function.
_cites=$(grep -rnE 'lib/[A-Za-z0-9_/.-]+\.cyr:[0-9]' src tests benches fuzz scripts/*.py .github cyrius.cyml 2>/dev/null || true)
if [ -n "$_cites" ]; then
    note "citations: lib/<file>:<line> drifts with every fold — name the function instead:"
    printf '%s\n' "$_cites" >&2
    fail=1
else
    echo "citations: no lib/ line numbers"
fi

# --- every preset document is embedded -----------------------------------
# `[embed]` takes one file an entry and no directory, so a preset added under
# `src/presets/` and not to `cyrius.cyml` would be in the tree and in no binary.
n=0
for _p in src/presets/*.json; do
    n=$((n + 1))
    grep -q "= \"$_p\"" cyrius.cyml && continue
    note "presets: $_p is not in cyrius.cyml's [embed]"
    fail=1
done
echo "presets: $n documents"

# --- log literals: the declared length is the literal's (2.1.7, roadmap B28) ---
# sakshi takes (pointer, length); a miscount truncates the message or hands sakshi its NUL,
# and neither fails a build or a suite. 17 had shipped before this gate.
if out=$(python3 scripts/check-log-lengths.py 2>&1); then
    echo "$out"
else
    note "log lengths: a declared length does not match its literal"
    printf '%s\n' "$out" | grep -E '^    ' | sed 's/^/  /'
    fail=1
fi

# --- dist/ is what src/ builds (2.1.7, roadmap B24) ------------------------------
# Consumers link `dist/agnosai.cyr`, not `src/`. A `src/` change committed without
# `cyrius distlib --all` would ship a stale bundle to every consumer while CI stayed green;
# until 2.1.7 only a hand run at each cut caught it.
if cyrius distlib --all --check >/dev/null 2>&1; then
    echo "distlib: dist/ matches src/"
else
    note "distlib: dist/ is stale — run cyrius distlib --all"
    fail=1
fi

if [ "$fail" -ne 0 ]; then
    echo "cleanliness check FAILED"
    exit 1
fi
echo "cleanliness check OK — fmt, lint, doc, vet, deny, deps --verify, lib snapshot, generated sources, log lengths, dist all clean"
