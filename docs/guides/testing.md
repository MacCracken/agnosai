# Testing

> How agnosai is tested, how to run it, and how to write a test that fails only for a bug. How many suites and
> assertions there are, and what the last release's gate read, is in [`state.md`](../development/state.md). What has cost
> real hours is in [`traps.md`](../development/traps.md).

## Running the tests

```sh
cyrius test tests                        # every suite, as CI runs them
cyrius test tests/orch_caps.tcyr         # one
scripts/suites.py                        # every suite, compiled side by side: the same verdict, sooner
scripts/suites.py sandbox orch_caps      # those whose name has one of these in it
```

Before a release, or a change you want to be sure of:

```sh
scripts/gate.py                          # everything CI runs, here
scripts/gate.py --container              # the same, in a bare ubuntu:26.04 with nothing installed or resolved
scripts/gate.py fuzz clean               # only the steps with one of these in their name
```

`gate.py` reads its steps from [`ci.yml`](../../.github/workflows/ci.yml), so it and CI cannot drift apart. The container
finds what only works on your machine: a tool you have installed, a cached dependency, a file not added to git. It needs
Docker, and it reads fewer assertions than your machine does, as some suites skip what a container forbids.

The tools need Python 3.11 and PyYAML, and build with the toolchain `cyrius.cyml` pins, whichever one you installed last. ⚠ Putting
`~/.cyrius/versions/<pin>/bin` first on `PATH` does not do that: its `cyrius` runs the compiler in `~/.cyrius/bin`. The `cyrius` in
`~/.cyrius/bin` does, and `cyrius build -v` names the compiler it ran.

⚠ Some suites skip when a program is missing, and say so in their output: the WASM ones without `wasmtime` in
`/usr/local/bin`, `/usr/bin` or `~/.cargo/bin`. CI installs it.

## What kinds of test there are

| Where | What |
|---|---|
| `tests/*.tcyr` | The suites: unit tests, and whole crews, routes and servers with a stub in place of the model |
| `fuzz/*.fcyr` | Parsers and decoders, given broken input (`cyrius fuzz`) |
| `benches/*.bcyr` | What things cost (`cyrius bench`, and [below](#benchmarks)) |
| `tests/mutants/*.toml` | Changes that break the code on purpose, to test the tests ([below](#testing-the-tests)) |
| `examples/*.cyr` | Compiled by CI, so an example cannot rot |

`cyrius coverage --min 80` is a gate of its own. It asks whether a test names each public function, and no more than that: it
is a floor, not proof.

## Writing a suite

- **End it with exactly this**, so a failure is seen:

  ```
  var f = main();
  if (f > 0) { f = 1; }
  sys_exit_group(f);
  ```

  An exit code is masked to eight bits, so 256 failures would exit 0. And `syscall(60, f)` ends only the calling thread:
  with another still running, a failing suite exits 0.
- **Do not include a standard library module.** It is there already, and including it again fails to compile. Include the
  `src/` files under test, callees before callers.
- **Assert the value you expect**: `assert_eq(got, want, "what it means")`, not that something is merely not 0.
- **Name every public function your change adds** in a test that runs it.
- **Count what is left when something ends.** After `fl_poison_enable()`, `fl_live_count()` is how many freelist blocks are live
  and `fl_poison_violations()` how many were written to after their free, or freed twice. `alloc_used()` is the global heap,
  which frees nothing. `tests/channel_ends.tcyr` uses all three, with threads on both sides of each thing that ends.
- Helpers are in `tests/*.cyr`: `test_helpers`, `test_log` (what was logged), `test_tmp` (temporary paths),
  `span_helpers` and `tls_vectors` (a certificate for `127.0.0.1` and the authority to trust for it). Their names start with
  `_t`, as a test's own functions do, so they cannot replace one of `src/`'s.

## A test must not fail because the machine is busy

A test that measures time fails for two reasons, the bug and the machine, and only one of them is worth your afternoon. Until
2.8.1 several did: a wait held to 700 ms, a spawn held to 4. Take the first of these that fits:

1. **Check the order of things, not how long they took.** To show that a call did not wait for another, hold the other one
   open and see the call return. `tests/llm_model_catalog.tcyr` keeps a read out with a flag, asks, and then checks that the
   read is still out.
2. **Check what happened, where the code says.** A run killed at its deadline has an exit code of its own, and a retry is
   logged. Neither needs a clock.
3. **Make the bug expensive.** When only time can tell, choose the numbers so that the bug costs minutes, and hold the test
   to half of that. A passing test never waits that long, so it costs nothing. The spawner stalls for one second when a wake is
   missed, so `tests/sandbox_spawn.tcyr` sets that second to 60 and allows 30.
4. **If the bug's cost is small and fixed, time something like it beside it, and judge only the quick moments.** A 5 ms sleep in a
   spawn is paid by every spawn, so one that takes under 4 ms proves there is none. `tests/sandbox_spawn.tcyr` tries until it sees
   one, each time beside a bare fork and exec, which says whether the machine was quick just then. 200 quick moments without a quick
   spawn is the bug. If they never come, it says that it could not tell. Two simpler ways do not work: under enough load not one
   spawn in 30 seconds was under 4 ms, and a limit of "4 ms more than the bare one" let the sleep through.

And when waiting for something to happen on another thread:

- **Poll for it, and give up late.** The wait ends as soon as the thing happens, so a limit of 30 or 60 seconds costs nothing
  unless the test fails. A limit of two seconds is a failure waiting for a busy day.
- **Never sleep and then assume.** Sleeping to give a bug time to show is fine, as a slow machine then only makes the test
  weaker. Sleeping to give the code time to finish is not.
- **Two threads that were started in order do not arrive in order.** Wait to see the first arrive before starting the second.
- **To show that a wait lasted as long as another thread took, read the clock before you start that thread.** Read after it, the
  clock can already be late, and a wait that was right looks too short.

What a run allocates depends on its threads too. A buffer on the global heap grows where it is when nothing was allocated after it,
so a run with more than one thread does not take the same number of bytes each time, and not always the same in the least of twenty
runs either. That is how one of these tests failed on GitHub and never here. **To compare what two such runs cost, build the crew in a crew
arena** (`src/crew_arena.cyr`), which moves a block to grow it whoever allocated last, and read `agnosai_crew_arena_used`.
`_t_wave_cost` in `tests/orch_crew_runner.tcyr` does this. With one thread, `alloc_used` is exact as it is.

**Try it on a busy machine without having one:**

```sh
scripts/suites.py --busy --repeat 5 orch_caps
```

The suite shares two CPUs with 32 spinning processes, and the rest of the machine is left alone. Run any test that has a clock
or a second thread in it this way before you trust it, and several times: a race shows in one run out of five, or fewer.

## Testing the tests

A test that passes shows little until you have seen it fail. Break the code in the way the test is there to catch, and see
that it notices. For a few changes do it by hand. For a feature, write them down:

```toml
[[mutant]]
name = "route: refusal ignored"
file = "src/server/routes/crews.cyr"
suites = ["server_task_hints"]
old = '''    if (_agnosai_task_req_hints_a(a, t, v) == 0) { return 0; }'''
new = '''    _agnosai_task_req_hints_a(a, t, v);'''
```

```sh
scripts/mutants.py tests/mutants/task_hints.toml
```

Each is made in a copy of the tree, so your checkout is not touched. One that no suite notices is printed as SURVIVED. It is a
test to write, or code that does nothing. Good ones to try: a check removed, a limit off by one, a branch that always goes one
way, a copy that is borrowed instead, an allocation moved to the heap that is never freed.

Lists are kept in `tests/mutants/` by topic. `old` has to be in its file exactly once, so a list whose code has moved on says
so. Bring it up to date when you change that code, or delete what no longer applies.

**A test that a path leaves nothing on the heap** compares `alloc_used()` before and after. Four things have made one look
stronger than it was:

- An empty fixture allocates next to nothing whether or not the code is right. Fill it.
- A route's refusals allocate apart from its answers. Measure both.
- A round number as the limit lets a small leak through. Measure what the path should cost in the same run, and compare with
  that, or with 0.
- A ratio says nothing once the smaller side is near 0.

**A path behind a network, or behind a program that may not be installed, is reached through a stub**: a client's chat or
transport is a function pointer (`agnosai_hoosh_client_with_chat`, `agnosai_agnos_client_new`), and `run_item_with` and
`agnosai_wasm_tool_output_of` take what the network would have given. With only the failing path reachable, a mutant that lost
the answer once passed every test.

## Benchmarks

```sh
scripts/bench.py compare 2.8.0 rest_crews --rounds 24    # did this get slower than 2.8.0
scripts/bench.py record                                  # this version's rows, into bench-history.csv
```

Both wait for the machine to be quiet. Time nothing while you run anything else. How to read the numbers, and what moves them
when the code did not, is in [`performance.md`](../development/performance.md).
