# Performance Testing & Benchmarks

> How agnosai's benchmarks run and where their history lives. The numbers themselves
> are in `bench-history.csv` and the CHANGELOG.

This page used to describe the Rust tree's Criterion benchmarks (`cargo bench`). That
tree, v1.1.0, was deleted at 2.7.1 and is in git history (`rust-old/`, through tag 2.7.0); its numbers are
**not comparable** with the Cyrius line — the allocator, harness and statistics all
differ — so the Cyrius benchmarks start their own baseline.

## Running benchmarks

```sh
cyrius bench                                 # every benches/*.bcyr
cyrius bench benches/orch.bcyr               # one file
scripts/bench.py compare 2.8.0 rest_crews    # did this get slower than 2.8.0
scripts/bench.py record                      # this version's rows, into bench-history.csv
```

`record` runs a file at a time, starts each only while the CPUs are under 22% busy, and keeps it only if its rows are, at the
median, no more than 8% slower than the last release's: every row of a file that slow says the machine was busy, not that the code
was. It stamps the rows with the date and `VERSION`, normalises each to nanoseconds, and writes them all at once at the end. It
saves after every file, so the same command goes on from where it stopped. `./scripts/bench-history.sh` is the same thing under its old
name.

CI compiles and runs the benchmarks, so a harness that stops compiling is caught, but its timings are too noisy to gate on.

⚠ From cyrius 6.6.6, `lib/bench.cyr` takes min/max only from timing windows at least
100× the clock's worst-case error and accounts in picoseconds, so averages move by up
to ~1 ns and min/max mean something different from earlier rows. Compare rows across
that boundary by their averages.

## The suites

| file | covers |
|---|---|
| `benches/core.bcyr` | core types, JSON round trips, resources |
| `benches/definitions.bcyr` | definition loading, assembly, packaging |
| `benches/fleet.bcyr` | registry, placement, GPU scheduling, relay |
| `benches/learning.bcyr` | capability, strategy, replay, profiles |
| `benches/llm.bcyr` | router, retry, inference queue |
| `benches/orch.bcyr` | events, scheduler, scoring, durable state, audit, IPC, relay |
| `benches/crew_runner.bcyr` | what a crew costs to run, in each mode, traced and watched |
| `benches/tool_loop.bcyr` | what a task's tool calls cost beside the tools |
| `benches/rest_crews.bcyr`, `traced.bcyr`, `protocols.bcyr` | crews, tracing, and MCP and A2A through the routes |
| `benches/handoff.bcyr`, `manager.bcyr`, `crew_log.bcyr` | a hand-off, a hierarchical crew, the crew log |
| `benches/sandbox.bcyr`, `load_test.bcyr` | a spawned tool, the load tester |
| `benches/text_scan.bcyr` | injection and prompt-leak checks over a whole text, matching a role |
| `benches/order.bcyr` | sorting and selection |
| `benches/server.bcyr` | route handlers, rate limiting, request allocation |
| `benches/telemetry.bcyr` | GenAI spans, OTLP encoding |
| `benches/tools.bcyr` | tool registry and builtins |
| `benches/harness.bcyr` | the harness's own overhead |

## The level a row is measured at

What a row reads depends on the process it runs in as well as on the code. Three things were found to move rows here
(2.7.3), each measured with the row in a process of its own, five to seven rounds, interleaved:

| What | Moves | By |
|---|---|---|
| A thread's stack landing on a huge page, until cyrius 6.7.23 | any row that starts threads | about 50 µs a thread. A crew of ten tasks, four at a time, read 773 µs, or 505 with an idle thread in the process, or 742 with that and 256 MB of heap |
| A thread ever having existed | any row that allocates | `alloc` takes its lock from then on. A ten-task sequential crew, 413 → 448 µs |
| Work in the timed loop that is not what the row names | `lt_aggregate_*` | the 500-worker row was 34 ms of building its workers to 18 of aggregating them |

The first was cyrius's: it mapped a 2 MiB stack without `MAP_STACK`, and where huge pages are `always` the kernel lined it up
with one when it could. It asks for small pages there since 6.7.23, so the bench files no longer turn them off for
themselves (2.9.0). It had passed for a regression at 2.5.2, when `run_crew_10_tasks_parallel_4` went
from 476 to 699 µs, and for an improvement at 2.4.0, when four tool calls went from 243 to 151.

So:

- **A file whose rows start threads calls `_b_level` before the first** (`benches/helpers.cyr`): a thread that
  has been and gone, as in any server. Its rows then read the same first or last in the file, within 3%.
- **Build a fixture off the clock.**
- **A row whose measurement changes gets a new name.** The old series ends, and nobody sets the two side by side. At 2.7.3:

| Until 2.7.2 | From 2.7.3 |
|---|---|
| `run_crew_1_task_sequential`, `run_crew_10_tasks_*` | `crew_1_task_sequential`, `crew_10_tasks_*` |
| `run_crew_at_registry_cap`, `run_crew_then_forget`, `_then_release` | `crew_at_registry_cap`, `crew_then_forget`, `_then_release` |
| `crew_runner_10_tasks_parallel_4_*` | `runner_10_tasks_parallel_4_*` |
| `task_one_tool_call`, `task_four_tool_calls_at_once`, and their `_kept` | `tool_loop_one_call`, `tool_loop_four_calls_at_once`, and theirs |
| `lt_aggregate_100k_10workers`, `_500workers`, `_200codes` | `lt_aggregate_10x10000`, `_500x200`, `_10x10000_200codes` |
| `rest_post_crew_2_tasks`, and its `_chain_on` | `rest_create_crew_2_tasks`, and its |
| `route_crew_2_tasks_untraced`, `_traced` | `route_create_crew_2_tasks_untraced`, `_traced` |
| `run_crew_4_task_dag_chain` | `crew_4_tasks_dag_chain` |

**Where the code lands moves a row too**, and nothing fixes that (2.8.6). Scoring an agent read 2% to 5% slower in `orch` over 24 rounds,
best and median agreeing, with no instruction of the scorer's changed. To tell that from a real cost, build both versions with a function of
a few steps ahead of the code in question, in several sizes, and time only its rows. There the size alone moved a row by up to 8%, and the two
versions' ranges overlapped on four rows of five. A row that is slower at every size is slower: the fifth, a bare task, is, by 4 ns in 162.

## Comparing two builds

`scripts/bench.py compare <tag>` builds that tag and this tree, runs them in turn, and prints the best reading of each side by side,
then the medians. Believe a row once the two agree. Three rounds are too few: at 2.8.0, three read a crew +5% to +12%, and 24 rounds of
the same two programs read it +1% to +2%.

Time nothing while anything else of yours runs, and look at what else is. At 2.7.3 the same two binaries read up to 231% apart at a load
of 20, and within 3% when each sample waited for the machine to be under 12% busy, which is why the tool waits.

## Reading a regression

Bound a change against a band of earlier rows, never a single row — one outlier low
reads as a regression that is not there. When a number moves, attribute it before
claiming anything: same source on two toolchains (a `CYRIUS_HOME` of its own for each, as
`scripts/gate_common.py` makes) separates compiler effects from code effects.
