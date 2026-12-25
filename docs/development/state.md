# AgnosAI — Current State

> What is true of the last release: versions, sizes, counts and what was run. This page is rewritten at each one and stays a page.
> What changed is in [`CHANGELOG.md`](../../CHANGELOG.md), what is open in [`roadmap.md`](roadmap.md), and what has cost hours in
> [`traps.md`](traps.md). Earlier releases are in git: `git show 2.8.7:docs/development/state.md` has every one since 2.0.

## 2.9.0 (2026-12-24)

The gateway is hoosh 3.0.1 or newer ([ADR 047](../adr/047-the-gateway-is-hoosh-3-and-says-what-went-wrong.md)), and what a task does
after it read outside text can be asked about ([ADR 048](../adr/048-ask-before-a-tool-changes-something-once-outside-text-was-read.md)).

| | |
|---|---|
| **cyrius pin** | 6.7.24, unchanged |
| **dependencies** | sigil 3.14.9, bote 3.8.15, majra 2.13.0, kavach 3.14.9, ai-hwaccel 2.5.6, bhava 3.1.3, tyche 1.2.2: unchanged. By the pin: sandhi 1.14.10, bayan 1.11.7, sankoch 2.10.2, sakshi 2.7.1, patra 1.17.3. `cyrius.lock`: 131 files, 9 commit pins |
| **gateway** | hoosh 3.0.1, the oldest supported and the newest there is. Run against it with stub providers on 2026-12-24, through `POST /api/v1/crews`: 18 of 18 probes |
| **tests** | **135 suites, 17,018 assertions, 0 failed** (2.8.7: 132, 16,257). New: `hoosh_error`, `orch_outside_text`, `channel_ends`, `tls_burst`. Gone: `tls_permit` |
| **mutants** | 454 in 16 lists, every one killed (`tests/mutants/`). All were run, for the first time since cyrius 6.7.24 came in |
| **coverage** | 100%: 2,309/2,309 functions named by a test |
| **gates** | `scripts/gate.py`: every step passed here in 9 minutes. `scripts/gate.py --container` (ubuntu:26.04, wasmtime, a new user, all 9 pins from GitHub): every `ci.yml` step passed in 14, 135 suites, 16,864 assertions, fuzz 4/4, 22 benchmark files. A container forbids some of what a suite checks, so it counts fewer |
| **x86_64 Linux** | `build/agnosai` **1,463,896 B** (2.8.7: 1,445,944) |
| **aarch64 Linux** | builds, 5,899,816 B |
| **idle** | 44 MB resident, 102 threads, where huge pages are `always`. The target is under 100 |
| **dist** | `dist/agnosai.cyr` 58,904 lines, which needs cyrius 6.7.23, and `dist/agnosai-guard.cyr` 1,717, one number apart from 2.8.7's, which a consumer of it alone builds with 6.7.18 |
| **benchmarks** | Against 2.8.7, eight rounds of every file in turn on a quiet machine: +0.0% at the median of 312 rows. A crew with a log costs 11% to 16% less. Four tool calls at once cost 10% more, about 11 µs a turn, which is the arena pool keeping 8 MB where it kept 198 (CHANGELOG). `bench-history.csv` has 318 rows for 2.9.0, −3.1% at the median on 2.8.7's, which is a quieter machine and not the code |

## What it holds to

| | |
|---|---|
| A request | 10 MiB, `AGNOSAI_MAX_BODY_BYTES` |
| A crew | 100 agents, 1,000 tasks, 64 tasks at once |
| Crews at once | 10 run and the rest wait in order |
| A gateway's answer | 2 MiB, waited for 660 s |
| A JWT's RSA key | 2048 to 8192 bits, and to 4096 in a certificate |
| Requests a second, a client | 100, and 200 at once, `AGNOSAI_RATE_LIMIT` |

## Known gaps

- Asking a reviewer once outside text was read is off until it is turned on, and what the mark cannot see is in ADR 048.
- A crew's deadline is read between calls and does not cut one short, and a connection to the gateway that fails is not tried again
  ([roadmap](roadmap.md#start-here)).
- The SSRF guard does not resolve names, so an A2A `callback_url` whose name is a private address's is let through
  ([the threat model](threat-model.md), and a decision on the [roadmap](roadmap.md#decisions-for-the-user)).
- What the output filter does not look for is in [ADR 046](../adr/046-the-output-filter-replaces-tokens-not-words.md).
- The aarch64 server has been built and never started on hardware.
- Two reports, for hoosh and sandhi, are written and not filed: [`issues/to-file/`](issues/to-file/). bote's of 2026-11-07 is not committed there.

## Consumers

| | Takes | Checked with this release |
|---|---|---|
| agnostic | `dist/agnosai.cyr`, pinned at 2.8.7 | Calls nothing that 2.9.0 removed. Not built against it |
| thoth | `dist/agnosai-guard.cyr` | One number in it changed, the length of a log message that was cut short |
| joshua, kiran | Planned | |
