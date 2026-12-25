# AgnosAI — Current State

> What is true of the last release: versions, sizes, counts and what was run. This page is rewritten at each one and stays a page.
> What changed is in [`CHANGELOG.md`](../../CHANGELOG.md), what is open in [`roadmap.md`](roadmap.md), and what has cost hours in
> [`traps.md`](traps.md). Earlier releases are in git: `git show 2.8.7:docs/development/state.md` has every one since 2.0.

## 2.9.1 (2026-12-24)

majra 2.13.1, without the double free that cyrius 6.7.21 and newer made of 2.13.0, and the stdlib in place of three things agnosai did for
itself. Everything 2.9.0 said of the server holds.

| | |
|---|---|
| **cyrius pin** | 6.7.24, unchanged |
| **dependencies** | sigil 3.14.10, bote 3.8.15, majra 2.13.1, kavach 3.14.9, ai-hwaccel 2.5.7, bhava 3.1.3, tyche 1.2.3. ai-hwaccel is not the newest, which has a function of patra's name ([roadmap](roadmap.md#reports-still-open)). By the pin: sigil 3.14.9, whatever the tag says ([trap 3](traps.md)), sandhi 1.14.10, bayan 1.11.7, sankoch 2.10.2, sakshi 2.7.1, patra 1.17.3. `cyrius.lock`: 131 files, 9 commit pins |
| **gateway** | hoosh 3.0.1, the oldest supported. Run against it on 2026-12-24 with 2.9.0, not again, and not against 3.0.2 of 2026-12-25 |
| **tests** | **135 suites, 17,025 assertions, 0 failed** (one run of four counted 17,027; 2.9.0, on the same machine and day: 135, 17,020). The five more are in `telemetry_otlp` and `telemetry_spans` |
| **mutants** | 462 in 17 lists (`tests/mutants/`). Run with this release, and killed: `otlp_names` (8, new), `exchanges` (31) and `tls_burst` (6). The other 14 lists were last run at 2.9.0, and every text they change is still there once |
| **coverage** | 100%: 2,309/2,309 functions named by a test |
| **gates** | Every step of `ci.yml` passed here, the suites run one by one, and in `scripts/gate.py --container` (ubuntu:26.04, wasmtime, a new user, all 9 pins from GitHub): 135 suites, 16,871 assertions, fuzz 4/4, 22 benchmark files. A container forbids some of what a suite checks, so it counts fewer |
| **x86_64 Linux** | `build/agnosai` **1,463,904 B** (2.9.0: 1,463,896) |
| **aarch64 Linux** | builds, 5,899,824 B |
| **idle** | 44 MB resident, 102 threads, where huge pages are `always`, measured at 2.9.0. The target is under 100 |
| **dist** | `dist/agnosai.cyr` 58,745 lines, which needs cyrius 6.7.23, and `dist/agnosai-guard.cyr` 1,717, 2.9.0's but for the version, which a consumer of it alone builds with 6.7.18 |
| **benchmarks** | Against 2.9.0, the two in turn on a busy machine: ten rounds of `telemetry`, twenty of `core`, `fleet`, `orch`, `rest_crews` and `tool_loop`, and six of each of the other sixteen files. A span encodes in 26% to 44% less time (CHANGELOG), and the other 302 rows are +0.0% at the median. `output_redact_clean` reads 35% slower (423 ns → 572) and the two clean prompt scans about 10%. Their code did not change and only moved: the same source, moved by one to eleven added instructions, reads the first anywhere from 423 to 554 ns. **`bench-history.csv` has no rows for 2.9.1**: the machine was too busy for `scripts/bench.py record` |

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
- Of the four reports agnosai had open, bote's of 2026-11-07 waits on a decision and is not committed there. hoosh's two are repaired in its 3.0.2,
  and sandhi's in 1.14.13, which no cyrius held on 2026-12-25 ([roadmap](roadmap.md#reports-still-open)).

## Consumers

| | Takes | Checked with this release |
|---|---|---|
| agnostic | `dist/agnosai.cyr`, pinned at 2.8.7 | Calls nothing that 2.9.0 removed. Not built against it. ⚠ It needs majra 2.13.1 with this one, as every program on cyrius 6.7.21 or newer does |
| thoth | `dist/agnosai-guard.cyr` | The same code as 2.9.0's |
| joshua, kiran | Planned | |
