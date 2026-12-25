# AgnosAI — Claude Code Instructions

> **Core rule**: this file is **preferences, process, and procedures** — durable
> rules that change rarely. Volatile state (current version, pins, test counts,
> sizes) lives in
> [`docs/development/state.md`](docs/development/state.md). Do not inline state here.

## Project Identity

**AgnosAI** (AGNOS + AI) — Provider-agnostic AI orchestration — crews, tasks, tools, agent delegation

- **Type**: Port (Rust → Cyrius). Module tree **mirrors the Rust line's** — binary
- **License**: GPL-3.0-only
- **Language**: Cyrius (toolchain pinned in `cyrius.cyml [package].cyrius`)
- **Version**: `VERSION` at the project root is the source of truth — do not inline the number here
- **Rust reference**: the 27,683-line Rust tree (v1.1.0) was `rust-old/` until 2.7.1 deleted it, its port done. It is history, **not a spec**. Read any of it with `git show 2.7.0:rust-old/<path>`, 2.7.0 being the last tag that carries it

## Consumers

agnostic (vendors `dist/agnosai.cyr`), thoth (vendors the `[lib.guard]` output-guard profile, `dist/agnosai-guard.cyr`), joshua (NPC AI) and kiran (game AI). daimon was listed here until 2.2.2 but has no agnosai dependency (roadmap B23)

## The port

Scaffolded with `cyrius port` on 2026-07-28 from the Rust tree, kept as `rust-old/` until 2.7.1. **A `rust-old/` path in a
comment, an ADR or a doc is a path in git history**: `git show 2.7.0:rust-old/<path>`. Those citations stay as they are.
The plan of record is
[`docs/development/cyrius-port-plan.md`](docs/development/cyrius-port-plan.md) —
read it before starting any bite. Its blocker table is a **reasoning archive** —
all eight are closed and nothing gates work — but it carries the corrections and
the analysis behind several still-live designs, which must not be re-derived.

### Layout — `src/` mirrors the Rust line's `src/`

`rust-old/src/server/routes/crews.rs` → `src/server/routes/crews.cyr`. A group's
hub is `mod.cyr`, matching `rust-old/`'s `mod.rs`. Directories use `rust-old/`'s
spelling (`orchestrator/`, not `orch/`).

Cyrius `include` is textual and takes a path — the cyrius compiler's own tree does
this (`src/backend/x86/emit.cyr`). There was never a flat-layout constraint; the
tree mirrors `rust-old/` only so a module's origin is easy to find.

Two things this does **not** change:

- **Symbol prefixes.** Cyrius has ONE flat namespace regardless of directory.
  `agnosai_*` on every public symbol is unaffected by where the file sits.
- **Include order.** Resolution is single-pass, callees before callers. Moving a
  file never reorders `src/main.cyr` — the same files in the same order preprocess
  to the same source, which is why the reorg was verifiable by a byte-identical
  binary.

Port-local modules with no `rust-old/` counterpart (`units`, `order`, `id`,
`guarded_fetch`, `chan_lossy`, `arena_pool`, `mapped_arena`, `crew_arena`, `done_word`, `log_fields`, `semaphore`, `handoff`, `crew_log`, `hoosh_error`, `http_headers`, `jcs`, `a2a_v1`, `shutdown`, `log`, `personality`, `refusal`, `task_hint`) stay at `src/` root — the directory tree means
"this mirrors rust-old", and inventing a home for them would dilute that.

Anything walking `src/` must recurse: `find src -name '*.cyr'`, not `src/*.cyr`,
which now matches **nothing** and fails open. `cyrius coverage` and `cyrius test`
already recurse.

```sh
cyrius deps                                 # resolve dependencies into lib/
cyrius build src/main.cyr build/agnosai     # compile
cyrius test tests                           # run every .tcyr (recursive; `cyrius tests` is gone since 6.7.12)
cyrius coverage --min 80                    # the 80% gate — its own CI step
```

## Development Process

### P(-1): Scaffold Hardening (before any new features)

0. Read roadmap, CHANGELOG, and open issues — know what was intended before auditing what was built
1. Test + benchmark sweep of existing code
2. Cleanliness check: `cyrius fmt <file> --check`, `cyrius lint <file>`, `cyrius vet src/main.cyr`, `cyrius deny src/main.cyr`, `cyrius doc --check`
   — **`cyrius lint` takes a file**; bare, it prints usage and exits 1, so a gate written without one never lints anything
3. Get baseline benchmarks (`./scripts/bench-history.sh`)
4. Internal deep review — gaps, optimizations, security, logging/errors, docs
5. External research — domain completeness, missing capabilities, best practices, world-class accuracy
6. Cleanliness check — must be clean after review
7. Additional tests/benchmarks from findings
8. Post-review benchmarks — prove the wins
9. Repeat if heavy

### Work Loop / Working Loop (continuous)

1. Work phase — new features, roadmap items, bug fixes
2. Cleanliness check (as above) — **including `cyrius fmt --check` on `tests/*.tcyr`, not just `src/`**
3. Test + benchmark additions for new code
4. Run benchmarks (`./scripts/bench-history.sh`)
5. Internal review — performance, memory, security, throughput, correctness
6. Cleanliness check — must be clean after audit
7. Deeper tests/benchmarks from audit observations
8. Run benchmarks again — prove the wins
9. If audit heavy → return to step 5
10. Documentation — update CHANGELOG, roadmap, state.md, docs
11. Version check — `VERSION` is the source of truth; `cyrius.cyml` interpolates it
    (`version = "${file:VERSION}"`) so it cannot drift; confirm the CHANGELOG's top
    released heading matches. **`sh scripts/version-bump.sh <X.Y.Z>` is the tool** —
    it writes `VERSION`, verifies the manifest still interpolates rather than
    hardcodes, and cuts `[Unreleased]` over to a dated heading, checking everything
    before writing anything so a failure leaves the repo untouched.
    ⚠ This step used to read *"do not use it as-is — it is the Rust-era script and
    still edits a root `Cargo.toml`"*. **That is no longer true**: the script was
    rewritten for the Cyrius line and its only remaining `Cargo` mention is a
    comment recording what it dropped. The stale warning was worse than useless —
    it steered a release away from the one tool that performs it correctly
12. Return to step 1

### Task Sizing

- **Low/Medium effort**: Batch freely — multiple items per work loop cycle
- **Large effort**: Small bites only — break into sub-tasks, verify each before moving to the next. Never batch large items together
- **If unsure**: Treat it as large. Smaller bites are always safer than overcommitting

### Refactoring

- Refactor when the code tells you to — duplication, unclear boundaries, performance bottlenecks
- Never refactor speculatively. Wait for the third instance before extracting an abstraction
- Refactoring is part of the work loop, not a separate phase. If a review (step 5) reveals structural issues, refactor before moving to step 6
- Every refactor must pass the same cleanliness + benchmark gates as new code

### Key Principles

- **NEVER regress code for Rust parity.** The Rust line is history, not a spec. When the Cyrius code or a dependency does it better — safer, faster, more correct — keep the better code. Never copy a Rust flaw forward, and never propose "restore parity" as an option.
- **Correctness over cleverness** — a behavior change nobody noticed is the worst outcome
- **Never skip benchmarks.** Numbers don't lie. The CSV history is the proof.
- **Tests + benchmarks are the way.** Minimum 80%+ coverage target.
- **Own the stack.** If an AGNOS crate wraps an external lib, depend on the AGNOS crate.
- **No magic.** Every operation is measurable, auditable, traceable.
- ONE change at a time — never bundle unrelated changes
- **`str_builder_*` over string concatenation** — avoid temporary allocations (the Cyrius form of "`write!` over `format!`")
- **Borrow pointers over copies** — allocate only when you must (the Cyrius form of "Cow over clone")
- **Vec arena over HashMap** — when indices are known, direct access beats hashing
- **Thread the `_a` allocator variants** — a per-request arena with one `reset_via` exit path. Bare `sandhi_server_*` / `_send_*` wrappers allocate on the no-free global bump; the design is in the port plan under its closed blocker #3
- **sakshi on all operations** — structured logging for audit trail
- **Prefix every public symbol `agnosai_*`.** Cyrius has ONE flat namespace and last-definition-wins. Short names (`add`, `run`) also get falsely credited by coverage's substring matching. `_`-prefix genuine internals so they leave the coverage denominator
- `var buf[N]` = N **bytes**, not N entries

### `cyrius.lock` — CI resolves it; do not hand-maintain it

**Commit whatever `cyrius.lock` your tree produces. It does not need commit
pins, and there is no pre-commit dance.**

CI runs `cyrius deps` on a runner with none of the sibling checkouts
`path = "../NAME"` points at, so it resolves every dep from `git` + `tag` and
builds from *that* resolution. Since cyrius 6.7.6 a `path` beside `git` + `tag`
applies only in local mode (`--local` / `CYRIUS_LOCAL`), and agnosai's `path`
lines are commented out anyway. So a plain local `cyrius deps` / `cyrius build` /
`cyrius test` resolves the tags too, and writes the same commit-pinned lock CI
does. Only in local mode does the `path` win: the lock then describes the sibling
checkout, which is correct for that build and simply not what CI uses.

CI used to `diff` the two and fail on any difference. That asked a developer to
hand-produce a byte-equal lock while every local build destroyed it — the lock
landed wrong **five** times, and a `lock-refresh.sh` script plus a pre-commit
hook grew to paper over it. All three are gone. What actually protects the build
is unchanged: `cyrius deps` fails on a tag that will not resolve,
`deps --verify` confirms the lock matches `lib/` on disk, and the lib-snapshot
diff in `check-clean.sh` catches a dep silently downgrading a folded module.

## DO NOT

- **Do not commit or push** — the user handles all git operations (commit, push, tag)
- **NEVER use `gh` CLI** — use `curl` to GitHub API only
- **Do not bring `rust-old/` back** — 2.7.1 deleted it, and git history has it
- Do not modify `lib/` — `cyrius deps` owns it
- Do not add unnecessary dependencies — keep it lean
- Do not skip benchmarks before claiming performance improvements
- Do not hardcode toolchain versions in CI YAML — `cyrius = "X.Y.Z"` in `cyrius.cyml` is the source of truth
- Do not use the stock `proj-tcyr` epilogue — the exit code is masked `& 0xFF`, so exactly 256/512/768 failures score PASS. Every `.tcyr` ends `var f = main(); if (f > 0) { f = 1; } sys_exit_group(f);`
  — **not `syscall(60, f)`**, which ends the calling thread only: with any other thread still running, the process exits with the *last* thread's status, a worker's 0, so a failing suite passes CI. Measured at 2.3.2, every time, with one sleeping thread
- Do not put `.bcyr` files in subdirectories — `cyrius bench` no-arg discovery is **not** recursive
- Do not `include "lib/syscalls.cyr"` (or any stdlib module) in a `.tcyr`/`.bcyr` — the stdlib is auto-prepended, so an explicit include lands *after* it and single-passes into an undefined-symbol error

## Documentation Structure

```
Root files (required):
  README.md          — quick start, features, dependency stack, consumers, license
  CHANGELOG.md       — per-version changes (Added/Changed/Fixed/Removed)
  CLAUDE.md          — this file (durable process, principles, DO NOTs)
  CONTRIBUTING.md    — fork, branch, check, PR workflow
  SECURITY.md        — supported versions, scope, reporting
  CODE_OF_CONDUCT.md — Contributor Covenant
  LICENSE            — GPL-3.0
  VERSION            — source of truth for the version number

docs/ (required):
  architecture/
    overview.md      — module map, data flow, consumers, dependency stack
    math.md          — (if applicable) mathematical reference for algorithms/formulas
  development/
    state.md         — VOLATILE state: version, pins, test counts, sizes (one page, rewritten every release)
    traps.md         — what has cost hours and could again, numbered: comments cite the numbers
    roadmap.md       — open and planned work by release; forward-facing only
    cyrius-port-plan.md — the port's plan of record: phases, blockers, corrections

docs/ (when earned — not scaffolded empty):
  adr/
    NNN-title.md     — architectural decision records (when non-obvious choices are made)
  audit/
    NAME-audit-YYYY-MM-DD.md — a dated audit: the findings, each marked in place as it closes
  development/
    threat-model.md  — attack surface, mitigations (when security-relevant)
    dependency-watch.md — deps to monitor for updates/CVEs
  guides/
    usage.md         — patterns, philosophy, code examples
    testing.md       — test count, coverage, testing patterns

ADR format:
  # NNN — Title
  ## Status: Accepted/Superseded
  ## Context: Why this decision was needed
  ## Decision: What we chose
  ## Consequences: Trade-offs, what changes
```

## CHANGELOG Format

Follow [Keep a Changelog](https://keepachangelog.com/):

```markdown
# Changelog

## [Unreleased]
### Added — new features
### Changed — changes to existing features
### Fixed — bug fixes
### Removed — removed features
### Security — vulnerability fixes
### Performance — benchmark-proven improvements (include numbers)

## [X.Y.Z] - YYYY-MM-DD
### Added
- **module_name** — what was added and why
### Changed
- item: old behavior → new behavior
### Fixed
- issue description (root cause → fix)
### Performance
- benchmark_name: before → after (−XX%)
```

Rules:
- Every PR/commit that changes behavior gets a CHANGELOG entry
- Performance claims MUST include benchmark numbers
- Breaking changes get a **Breaking** section with migration guide
- Group by module when multiple changes in one release
- Link to ADR if a change was driven by an architectural decision
- **Do not compare Cyrius benchmarks to the frozen Rust `rust-old/bench-history.csv`.** The tokio-era numbers are not comparable across the port; the Cyrius line starts its own baseline

## Rust-era principles (apply when reading the Rust line in git history)

These governed the Rust tree and have no Cyrius equivalent, but explain what you
will find there: `#[non_exhaustive]` on all public enums, `#[must_use]` on all
pure functions, `#[inline]` on hot-path functions, feature-gated optional deps.
