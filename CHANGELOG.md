# Changelog

All notable changes to AgnosAI will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.9.1] — 2026-12-25

majra 2.13.1, whose lists are no longer freed twice on this cyrius, and a sandboxed tool that says it was refused where it could wait out its
deadline. Nothing public is added or taken away, and no other answer changes.

### Fixed

- **Fourteen of majra's calls freed a block twice** in a program built with cyrius 6.7.21 or newer, as agnosai 2.8.7 and 2.9.0 are. A list or
  a map that grows frees its old block itself since then, and majra 2.13.0 freed it again. Two later allocations then get the same memory.
  Each call does it once its list passes 16 entries, or its map 12:
  - heartbeats: `hb_update_statuses`, `hb_online`, `hb_list_by_status`, `chb_update_statuses`, `chb_online` and `chb_list_by_status`;
  - barriers: `barrier_create`, `barrier_arrive`, `cbarrier_create`, `cbarrier_arrive` and `cbarrier_arrive_and_wait`;
  - workflows: `workflow_execute`, `context_set_step_result` and `storage_list_defs`.

  **agnosai calls none of these**, and neither does another library it is built with, so its server and its own functions were not
  affected. **A consumer is, if it calls one itself** in a program built with `dist/agnosai.cyr`, as it gets the majra that agnosai names
  unless it names another. With 40 entries, each of the fourteen left one to four blocks that were then handed out twice, and with 2.13.1
  none. majra's Redis and PostgreSQL clients, which are in a bundle agnosai does not name, had the same fault.
- **A tool whose confinement is refused could reach its deadline instead of saying so**, when another thread allocated as it was started.
  `fork` copies one thread, so the allocator's lock, held by another at that moment, stayed held in the child. A child whose confinement a
  step refuses allocates the error there, before it runs the tool, and waited for that lock until it was killed.
  - agnosai's own spawner did it, for a process and a Python tool, and holds the allocator's locks across the fork now (cyrius's `fork_safe`).
    kavach's did it, for a WASM tool, and 3.14.10 holds them.
  - Two threads started tools whose confinement was refused, beside two that allocated, with a deadline of 2 s. **Of 600 process runs 53
    reached the deadline with 2.9.0, and of 600 WASM runs 19. With 2.9.1 none did.** They were refused for a landlock path that was gone,
    and for the 16 landlock domains the kernel stacks.
  - A child whose confinement holds asks for no memory. 600 runs of each kind beside the same two threads all finished, with 2.9.0 too.
  - The `agnosai` server was not affected: its own four tools run inside it, and it starts no sandboxed one. A program that registers Python
    or WASM tools, or calls the sandbox itself from several threads, was.

### Changed

- **Dependencies**: majra 2.13.0 → 2.13.1, bote 3.8.15 → 3.9.0, kavach 3.14.9 → 3.14.10, ai-hwaccel 2.5.6 → 2.5.7, tyche 1.2.2 → 1.2.3,
  sigil 3.14.9 → 3.14.10. cyrius stays at 6.7.24.
  - kavach 3.14.10 has the fork above. What its changelog lists as changed behaviour is attestation, its audit chain and `kavach_lock_cell`,
    and agnosai uses none of them.
  - **agnosai calls no function of bote's, or of libro's**, which comes with it (2.11.3 → 2.15.0). A consumer that does gets both from here
    unless it names its own, and their changelogs say what they answer differently: libro's fixed retention periods, for one, are a day or two
    longer. bote 3.9.0 needs cyrius 6.7.21, and `dist/agnosai.cyr` needs 6.7.23 anyway.
  - **ai-hwaccel 2.5.7 lets a sleeping GPU sleep.** Looking for hardware could power up a laptop's second GPU, each time. Such a GPU is
    still found, with its name and its memory. An empty `AI_HWACCEL_DATA_DIR` counts as unset.
  - ⚠ **Not ai-hwaccel 2.6.0.** A function in it has the name of one in patra, and does the opposite: in a program with both, patra's JSON writer
    puts the byte 0xFF where a control character's digits belong. The [roadmap](docs/development/roadmap.md#reports-still-open) has what it waits on.
  - sigil 3.14.10 repairs Windows only, and tyche 1.2.3 is a move to this cyrius. What is compiled is the sigil that cyrius 6.7.24 carries, 3.14.9,
    whatever the tag says: `cyrius deps` keeps the standard library's file.
- **A span is written by the standard library's own JSON writer.** `src/telemetry/otlp.cyr` had one of its own, as cyrius had none that took an
  allocator until 6.7.21, and wrote a byte at a time. The same bytes go out. Against 2.9.0, the best of ten runs of each in turn on a busy
  machine: a model call's span is encoded in 6.6 µs where it took 9.0, a request's in 5.9 where it took 10.7, and a string alone in 59% to
  69% less time.
- **Three things that went round old gaps in cyrius are gone**: eleven calls to `bayan_json_v_parse_buf`, from when `bayan_json_v_parse` answered 0
  for good JSON; a sentence joined at run time; and 26 lines of `include` in the example that `cyrius doctest` runs. Comments that described
  a fault of cyrius since repaired now say what is so, among them CI's, [the traps](docs/development/traps.md) and the naming rule in
  [the tool guide](docs/guides/adding-tools.md#naming-rules).
- **CI, the release and the container image download cyrius's installer first, with up to five more tries, and then run it.** Piped into a
  shell, a download that fails is an empty script, which passes. CI and the release stopped there already, and the `Dockerfile` went on to a
  later step that found no `cyrius`.

### Docs

- The README's numbers are this release's: the modules in the bundle and the library files it needs, the lines of `include` in the example, the
  tests and the coverage. It, CONTRIBUTING and comments in CI and the `Dockerfile` said that `cyrius deps` fails against an empty `lib/`. It
  does not: it copies what the dependencies need and no more.
- The reports for hoosh and sandhi that stood in `docs/development/issues/to-file/` have moved to those projects' own issue folders, and
  [the roadmap](docs/development/roadmap.md#reports-still-open) names each one, and which release repairs it.

### Tests

- Every control character in a tool's name, U+0000 to U+001F, on the wire as RFC 8259 writes it, in the span's name and in its attribute. A
  plain span with an empty subject, and one that is written in an arena and keeps nothing outside it. `tests/mutants/otlp_names.toml`: eight
  changes that break one of these on purpose, each noticed by a test.
- A child whose confinement is refused, forked while another thread holds the allocator's lock, answers at once with the step that refused it
  (`tests/sandbox_confine.tcyr`). `tests/mutants/waits.toml` has the plain `fork` as a change this has to notice, and it does.
- **`orch_crew_runner` could fail by chance, and did on GitHub.** It compares what a crew allocates on an event bus nobody listens to with
  what it allocates on none, which must be the same, and counted the global heap, by the least of twenty runs. What a run with more than one
  thread takes there depends on how the threads fell, as a buffer grows where it is when nothing was allocated after it (cyrius 6.7.21), and
  twenty runs did not always hold one that took the least. The crews are now in a crew arena, where every run takes the same: 72,000 parallel
  runs and as many of a DAG, on one CPU, two, four and sixteen, gave one number for each. The suite passed 300 times in a row on x86_64, and
  100 under an aarch64 emulator.
  `tests/mutants/unwatched_bus.toml`: a worker that is handed the bus with nobody listening, and a `task_started` and a `task_completed` built
  for nobody. The test failed on each in 100 runs of 100.
- **Fifteen more suites could fail on a machine that stood still at the wrong moment**, and have what they need not to:
  - Read after a second thread was started, a clock can already be late, and a wait that was right looks too short: `semaphore`, `shutdown` and
    `server_hot_config` read it first.
  - Slept, and then took it that another thread was done: `telemetry_otlp` and `server_serve` wait to see it.
  - Gave up after 2 to 5 seconds: `server_routes_sse`, `llm_inference_queue`, `server_live`, `server_routes_approval` and `orch_resume` give up
    after a minute, and so do two waits in `server_serve` and one in `orch_crew_runner`, where a deadline of 2 s is now 4.
  - Left too little time before a deadline: `orch_lifecycle` and `sandbox_spawn` try again with more, `fleet_registry` puts a node's last heartbeat
    back instead of waiting, and `sandbox_wasm` looks for the run it wants to interrupt instead of guessing at it, and gives the one that has to
    finish two minutes and not 300 ms, which it failed in one run of 25 on two busy CPUs.
  - `server_live` shows that a stop waits for a request by holding the model's answer back, and `tools_builtin_delegate` that a delegation does
    not wait for its crew by holding the crew back. Both compared times, or hoped to look soon enough.
  - `tests/mutants/waits.toml` has eight more changes that these suites have to notice, and they do.
- [The guide to testing](docs/guides/testing.md#a-test-must-not-fail-because-the-machine-is-busy) says how to compare what two runs with more than
  one thread cost, and when to read the clock.

## [2.9.0] — 2026-12-24

The gateway is hoosh 3.0.1 or newer, and agnosai reads what it says when something goes wrong
([ADR 047](docs/adr/047-the-gateway-is-hoosh-3-and-says-what-went-wrong.md)). A task that has read text from outside is marked, and a
reviewer can be asked before a tool changes something after that
([ADR 048](docs/adr/048-ask-before-a-tool-changes-something-once-outside-text-was-read.md)). What agnosai makes for
a while goes when it ends: a stream, a queued reply, an approval and an HTTP exchange each leave nothing behind.

### Breaking

- **A gateway older than hoosh 3.0.1 is not supported.** Upgrade hoosh first. What agnosai did for older ones is gone:
  - `/v1/models` is no longer read when `/v1/models/catalog` is not there: a crew that names no model fails and says so;
  - `agnosai_model_catalog_set_reread_ms` and `agnosai_model_catalog_owner` are gone. A list is read again when it is needed, and a
    result's `provider` is the one hoosh names;
  - hoosh 3.0 does not start on an address other machines can reach without a token, or `tokens = []` to say that it is open on purpose. Give
    agnosai the same token in `HOOSH_TOKEN`.
- **The text of a gateway's error has its code**: `hoosh returned HTTP 429 (rate_limit_exceeded, upstream, retry after 20 s): …`, where
  it was `hoosh returned HTTP 429: …`. A consumer that compares the whole text must look for the status, or the code.
- **An answer with no text, from a model that ran out of tokens or was stopped by a content filter, fails its task.** It completed with an
  empty `output`. An empty answer a model meant to give still completes.
- **An `approval_requested` event may be about calls and not about an answer.** It has `tool_calls` then, and is decided by its
  `approval_id`, and so is its `approval_decided`: `rejected` there is a call that did not run, not a task that failed. Only with the new
  option on.
- **An id with `%2f`, `%2e` or `%5c` in it, in either case, is refused** by the mneme and delta tools (`src/tools/agnos.cyr`), as a plain `/`
  or `..` is. Such an id went out as it was, and a service that decodes a path before it routes it served another one. One encoded dot is
  enough: write `agnosai.cyr`, not `agnosai%2ecyr`.
- **Outbound https is not held to 64 exchanges at once.** The cap was for sigil's 64 verify lanes, and sigil has none since 3.14.0
  ([ADR 033's addendum](docs/adr/033-budgets-caps-and-crew-concurrency-are-enforced.md)). `src/tls_permit.cyr` is gone, with
  `agnosai_tls_permit_take`, `_take_str` and `_give`, `agnosai_tls_permits_free`, `_taken` and `_went_without`, `AGNOSAI_TLS_MAX_IN_FLIGHT`
  and `AGNOSAI_TLS_PERMIT_WAIT_MS`. A caller that wants a cap puts an `agnosai_semaphore` round its calls. ⚠ With a sigil older than 3.14.0
  the 65th handshake at once fails as a bad certificate.
- **The URL of a redirect lasts as long as the callback that is asked about it does**: `url_fp` of `agnosai_tool_gate_new`, and a `hop_fp`
  given to `agnosai_guarded_fetch_hops`. It was on the heap that never frees, so a callback could keep the pointer. Kept now, it points at
  memory used for something else: copy it with `str_clone`.
- **The approval gate's log lines name `approval_id` where they named `task`** (`agnosai::orchestrator::approval`), with the new option off
  too. For a task's answer its value is still the task's id. A log search or an alert that filters these lines on `task` finds nothing until
  it is changed.
- **`agnosai_approval_wait_for_decision` and `agnosai_approval_wait_until` free the channel they are given.** Wait on one once, and do not wait
  on it again, close it or `chan_free` it afterwards: a caller that freed it itself must stop.
- **`agnosai_chan_reopen` is gone.** A closed channel is freed, with cyrius's `chan_free`, and not opened again.

### Added

- **`HOOSH_TOKEN`**, the bearer token for a hoosh that asks for one (`src/main.cyr`). Never logged. White space around it goes, and one that
  cannot be sent is an error at start-up (`agnosai_hoosh_token_from`).
- **A tool says what it reads and changes** (`src/tools/native.cyr`): `agnosai_tool_with_outside_text(tool, 0)`, that nothing it returns was
  written elsewhere, and `agnosai_tool_with_changes(tool, 0)`, that it only reads. One that says neither is taken to do both.
  [The guide](docs/guides/adding-tools.md) says which to say when.
- **A task that has read outside text is marked**, `metadata.outside_text`, and so is every task handed its answer, a crew it delegates to,
  and all of them after a restart. A call that changes something after that is logged, and has `after_outside_text: true` in the task's record
  and in the audit chain. A gate or a tool can ask: `agnosai_tool_call_outside_text`, `agnosai_tool_input_outside_text`. An author marks a
  task whose own text holds a page with `agnosai_task_with_outside_text`.
- **`AGNOSAI_ASK_AFTER_OUTSIDE_TEXT`**, off when unset, has a reviewer asked before such a call runs. Refused, unanswered for five minutes, or
  with nobody to ask, the call does not run, the model is told why, and the task goes on. A crew that ended meanwhile starts nothing. A
  library caller has `agnosai_orchestrator_with_outside_text_approval`.
- **`POST /api/v1/approvals` takes an `approval_id`** in place of a `task_id`. Every approval event, the audit chain and a crew's snapshot name
  it. For a task's answer it is the task's id, as before.
- **A result says why its model stopped, and whether the answer was cached**: `metadata.finish_reason`, and `metadata.cache`, `"hit"` or
  `"semantic"`.
- **RS256 JWTs are verified against RSA keys of up to 8192 bits**, where 4096 were the most (`src/server/auth.cyr`). A key in a certificate is
  still held to 4096, as sigil's certificate parser refuses a longer one: give such a key as a `PUBLIC KEY` PEM. A token costs one
  verification, refused or not: 0.6 ms at 2048 bits, 2.2 at 4096, 5.0 at 6144 and 8.9 at 8192 on an idle core, and about twice that on a busy
  machine. ⚠ With a key over 4096 bits lower `AGNOSAI_RATE_LIMIT`, behind a proxy that overwrites `X-Forwarded-For` ([ADR 021's
  addendum](docs/adr/021-rate-limit-mounted-by-default.md)).
- **A library caller can give back what it subscribed to or asked for**: `agnosai_pubsub_release`, `agnosai_relay_unsubscribe` and
  `agnosai_inference_queue_release`. A channel never given back stays, as every one did. `agnosai_event_bus_subscribe_if` subscribes to a
  crew only while the bus has it, and `agnosai_event_bus_unsubscribe` leaves one.
- `agnosai_jwt_config_refusal` says why a JWT public key was refused, and `AGNOSAI_JWT_MAX_TOKEN` is the longest token that can be accepted.

### Security

- **A tool no longer gets the server's secrets.** A process or Python tool was started with the server's whole environment but for four
  loader variables, so a script could print `AGNOSAI_AUTH_SECRET`, the server's bearer secret, and what a tool prints can reach a model.
  `AGNOSAI_AUTH_SECRET`, `HOOSH_TOKEN` and `OTEL_EXPORTER_OTLP_HEADERS` are taken out now (`agnosai_sanitized_envp`). ⚠ Every other variable
  still reaches a tool: start the server with no secret of another program's.
- ⚠ **The server now POSTs to a delegation's `callback_url`**, which it never managed to do before. Its sender chooses the host, the port and
  the path. An address in the server's own network is refused when it is written in the URL, and **not when a name resolves to it**. Turn
  authentication on for `POST /api/v1/a2a/receive`, and limit what the server can reach outside agnosai ([the threat
  model](docs/development/threat-model.md)).
- **With JWTs, an `Authorization` header longer than any token that could be accepted is a 401 before it is read.** One as long as a request may
  be, 10 MiB, was scanned and hashed first.

### Changed

- **A crew's log lines are written by bayan** (`src/crew_log.cyr`), byte for byte what they were, so a log of 2.8.7 replays. The log had a
  writer of its own as bayan's was ten times slower; since bayan 1.11.2 it is the faster one. Where answers are code or markdown, each of the
  log's arenas can keep more than it did, up to twice as much, and it grows with the crew: 0.5 MB more after 16 answers of 11 KB, 1 MB after
  40. With nothing but prose it keeps no more. A line that cannot be written as JSON is an error.
- **An arena pool hands out the arena it was given back last** (`src/arena_pool.cyr`), where it was the first. Calls made one after
  another went round every arena and each grew to the largest: 40 answers of 2 MB, one at a time, kept 198 MB, and now 8.
  `agnosai_arena_pool_fallbacks` counts the arenas made past the pool's slots, and not each time one of those was used again.
- **What a refusal's code says decides whether hoosh is asked again**, and never the provider's words (`src/hoosh_error.cyr`,
  `src/llm/retry.cyr`):
  - a `408`, a `502` or a provider's `429` once, not three times: hoosh has asked its provider four times by then, so one task could make 16
    calls and wait 20 s;
  - hoosh's own `429`, a route's `rate_limit`, up to three times, as before;
  - whatever has a `Retry-After`, seconds or a date, after that long, up to 30 s in all for one call, or not at all when that is longer or the
    crew's deadline comes first. A cancel ends the wait;
  - a used-up quota, a spent budget, a key the provider refuses, and an answer that did not come in time: never. The last was asked for up to
    three times more, each a prompt paid for again.
- **agnosai waits 660 s for the gateway, for the first byte as for the last**, from 300 and 600. hoosh sends nothing until it has the whole
  answer, so 300 s without a byte ended calls it was still working on, and it is hoosh, whose own limit is 600, that should say a provider was
  silent. As before, a crew's deadline is read between calls and does not cut one short.
- **An answer may be 2 MiB.** 256 KiB held a model's thinking too, and 300,000 bytes of it was `hoosh transport error:
  PROTOCOL`.
- **An answer from hoosh's cache costs no money** against a crew's, a task's or a tenant's budget. Its first cost was charged each time. Its
  tokens still count towards a budget of tokens.
- **A model's thinking goes back to it with its tool calls**, which DeepSeek and others refuse a turn without. It counts towards the bytes a
  task's transcript may hold.
- **A tool loop's transcript can be set to 3 MiB**, from 400 KiB, and has no ceiling on its messages: hoosh 3.0.1 has none. The defaults are
  what they were.
- **On an OpenAI route, an agent of high complexity with tools now gets `gpt-6-astra`**, at $10/$50 per million tokens, as hoosh says it takes
  tools since 2.14.1. `AGNOSAI_MODEL_PREMIUM` holds it to another.
- **A guarded fetch, a load test and the AGNOS tools set one limit on an exchange**, its total, where they set the same one on each read and
  write too. sandhi's total did not end a read already blocked until its 1.14.0. A caller of `agnosai_guarded_fetch_hops` that puts its own
  read limit in `opts` keeps it.
- **A JWT key that cannot be used is named with its reason at start-up**: `JWT public key refused — every JWT request will be rejected`, and
  in `reason` what is wrong: no PEM that can be read, no RSA key that can be used, too narrow, or a certificate's fault. It said `failed to
  decode` for all of them. Each request's `auth misconfigured` line has it too.

### Fixed

- **No A2A callback ever arrived.** The method was given to sandhi as a `Str` and not as a C string, so there was no `POST` in the request,
  and all that was left of it was an `A2A callback failed` line. A delegation's response now reaches its `callback_url`
  (`src/server/serve.cyr`), and a test reads it off the wire. A stop waits for one as it does for a request, and one its receiver does not
  answer with a 2xx is logged with the status.
- **Every request with a token left a copy of it on the heap that never frees**, and with JWTs the two parts of the token parsed as well
  (`src/server/auth.cyr`). The check works in the request's arena now. A library caller has `agnosai_auth_check_a`.
- **A stream, a queued reply, an approval and a relay's subscriber each left their channel for good**, and each streamed event its JSON. They
  are freed as they end. An event of more than about 16 KB left up to four times its size as well, for each client that read it.
- **A stream could lose its crew's last event**, when the crew ended between two looks at it, and a client that asked for a crew that had just
  ended could be given a stream that nothing would close. A client that left just as its crew ended could crash the server, in a window of a
  few instructions, found by reading.
- **An approval that arrived as its time ran out was dropped**, after its reviewer had been told it was taken. It counts now. And a wait that was
  cancelled could withdraw a newer question about the same task.
- **A followed redirect left its URL on the heap that never frees**, and an exchange leaves nothing now (sandhi left up to 928 bytes before
  1.14.0).
- **A load test hid an answer that was cut short**: it asked again, and counted the second. It is an error now. A connection the target had
  closed before it answered is still tried once more, by sandhi.
- **`agnosai_with_retry` with a negative `max_retries` made no call and said that all went well.** It makes the one.
- **A built-in tool called without an argument it needs says that it did nothing** (`effect: none`). It said that it might have run, so a
  resumed crew asked a reviewer about a call that never left the process.
- **A runner with no tool registry reads its cancel and its deadline between two attempts at an answer**, as one with a registry does.
- **Five log messages were cut short by a letter or two**, a prompt injection's and a refused callback's among them.
  `scripts/check-log-lengths.py` did not read the calls that go through a module's own helper, and now does.
- **CI took a toolchain it could not download for one it had installed**, and every step after that failed for no reason it named
  (`.github/workflows/ci.yml`, `release.yml`). The install step fails now.
- **The threat model said tokens and cost were not limited.** They are since 2.4.1. It leaves out no path a Python tool may read now, and says
  that a client which changes its `X-Forwarded-For` is never rate-limited.

### Performance

Against 2.8.7, eight rounds of every file in turn on a quiet machine, the best reading of each: 312 rows, +0.0% at the median, 282 of them
within 5%.

- **A crew with a log costs less**: four tasks with a store that keeps nothing 154.0 → 129.2 µs (−16%), and with the file store
  229.3 → 203.4 (−11%). A line of 4 KB is written in 5.5 µs when it is prose and 15.9 when it is code (`crew_log_line_4k_*`, new).
- `approval_request_cancel_512_pending` 6.75 → 3.08 µs, `handoff_render_3_answers_4k` 81.9 → 73.4, and refusing or taking a shared secret 5% to
  7% less. A load test's user takes 0.67 µs of memory work where it took 15.7, as its buffers are 16 KiB and not 16 MiB.
- **Slower: tool calls made at once**, 110.6 → 121.2 µs for a turn of four (+10%), and ten tasks four at a time 344 → 364 (+6%). One call at a
  time costs what it did. The cause is the arena pool, where the threads now meet at one lock: with 2.8.7's pool put back in this version, the
  four read 112.2. That is the price of the pool keeping 8 MB where it kept 198, and a turn's two model calls take many times as long.
- Slower by what they now do: an id checked for `%2f`, `%2e` and `%5c` 51 → 174 ns, a request queued 0.75 → 0.90 µs, as its reply is freed, and
  the list of approvals 1.62 → 1.90 µs, as it copies each id while it has the gate.
- `score_agent_no_context` reads 111 → 121 ns with no change to the scorer.
- New rows: a JWT checked with a 4096-bit key 2.0 ms and with an 8192-bit one 7.9, and a stream that comes and goes 0.33 µs.

### Documentation

- `docs/development/state.md` is one page. What it had gathered since 2.0 is in git, `git show 2.8.7:docs/development/state.md`, and the
  traps that still catch are in [`traps.md`](docs/development/traps.md).

## [2.8.7] — 2026-12-20

The output filter takes out the secret and leaves the text. thoth runs it over every file its model reads, and it took `task-list` for a
key ([ADR 046](docs/adr/046-the-output-filter-replaces-tokens-not-words.md)). And agnosai is built with cyrius 6.7.24, the last of 6.7.

### Fixed

- **`agnosai_output_redact` replaced ordinary text** (`src/server/output_filter.cyr`). A key was a prefix anywhere, to the next white
  space, and an address was anything with an `@` and a dot after it. Now:
  - a key starts where a word does and has enough of its vendor's token after it: `task-list active`, `flask-cors==4.0.0` and
    `sk-learn-compatible-estimator-api` are left, and `const k = "AKIA…";` keeps its quote and its semicolon;
  - an address has a domain that could be one: `lodash@4.17.21`, `logo@2x.png`, `git@github.com:org/repo` and
    `deploy@host.com:/srv` are left, and `bob@example.com.` keeps its full stop.
- **`Bearer ` went and its token stayed.** `Authorization: Bearer eyJ…` is `Authorization: Bearer [REDACTED]`.
- **A GitHub App user's token, `ghu_`, was not known.** An installation's is taken whole in both its forms, `ghs_` and 36 characters or,
  since October 2026, `ghs_<app id>_<JWT>`.
- **A password in a URL goes, and the URL stays**: `https://user:[REDACTED]@host.com/x`. An SSN with a digit against it is not one.
- **It is linear.** 16 KB of one letter took 0.8 s, and four times that for twice as much. Each replacement copied the whole text on a
  heap that never frees: now one copy is made, of the answer, and none when there is nothing to replace.
- **A tool's text is filtered before it is cut.** The filter had 256 bytes past the cut to read, so a row of keys could end in half of
  one. `agnosai_output_redact_upto_a` answers the first bytes of a redacted text whatever is in it.

### Changed

- **With nothing to replace, `agnosai_output_redact`, `_a`, `agnosai_redact_ssn` and `agnosai_redact_email` answer the text they were
  given, not a copy.** A caller that keeps the answer longer than the text clones it, as a tool call's record does now.
- **`agnosai_output_scan` finds a key, an address or an SSN exactly when `agnosai_output_redact` replaces it.** It has two findings more,
  `GitHub App user token` and `password in a URL`, and `AGNOSAI_API_KEY_PATTERNS` is 12. A phone number and a leaked prompt are found
  and not replaced, as they were.
- **cyrius 6.7.18 → 6.7.24**, and with it sigil 3.13.15 → 3.14.9, sandhi 1.13.7 → 1.14.10, bayan 1.11.1 → 1.11.7, sankoch 2.8.9 → 2.10.2,
  sakshi 2.5.10 → 2.7.1 and patra 1.16.6 → 1.17.3. The other dependencies were at their newest. **A consumer of `dist/agnosai.cyr` needs
  cyrius 6.7.23 or newer.** `dist/agnosai-guard.cyr` builds with 6.7.18 still. What the move changes for a client or an operator:
  - a request body with bytes that are not UTF-8 is a 400, `malformed JSON body`, as JSON has it;
  - a chunked request body is read, where it was a 501.
- What had to change here for it:
  - a time's offset was taken off twice, as the standard library's parser applies one now (`src/core/message.cyr`);
  - a crew's log and its saved state are read back whatever bytes a tool answered with, a `?` for each that is not UTF-8, where the JSON
    reader refuses the line, and a resume would have run a finished task again (`src/core/json.cyr`);
  - a host with a leading zero is still checked as the decimal address it could be read as, though sandhi takes it for a name now
    (`src/server/ssrf.cyr`);
  - two names cut short inside different characters are not equal, which the new decoder made them (`src/strcase.cyr`);
  - a `.cyx` of format 2 is taken, as `cycc_cx` writes it (`src/sandbox/cx.cyr`);
  - a whole number of 2^63 or more is a kind of its own in the JSON tree, and is copied, typed and read as a number.
- A load test's arenas leave up to 2 MiB with the process, in all: the allocator under them keeps that much for the next that asks.

### Performance

- Redacting 4 KB of prose 337 → 15 µs, and a short answer 5.4 → 0.2 µs. Scanning the same 73.5 → 53.7 µs and 1.7 → 1.1 µs, most of what
  is left being the search for the prompt. A megabyte of `x` is 14 ms, of `a@` 25 ms, and of addresses, the dearest found, 60 ms.
- **The new compiler and libraries take a third off everything**: 109 rows against 2.8.6 over 6 rounds in turn, −33% at the median.
  `rest_create_crew_2_tasks` 169.2 → 132.1 µs, `crew_10_tasks_sequential_traced` 750 → 416 µs, `auth_jwt_verify_ok` 1,204 → 532 µs.
  One row is slower, `pubsub_subscribe_new_pattern`, 0.9 → 2.4 µs: a channel is mapped on its own.

## [2.8.6] — 2026-12-20

What only a library caller meets. The server had its queue in order a request at a time, and checked a hint before it kept one. The
library did neither.

### Added

- **`agnosai_task_hint_check(key, value, why)`**: whether a value is one a hint can have, by the check the route makes, and what is wrong
  with it when it is not (`src/task_hint.cyr`). `agnosai_task_with_hint` keeps whatever it is given, and the scorer reads a misspelt name,
  or a trait there is not, as nothing asked.
- **A `Crew` manifest holds what a crew can** (`src/definitions/k8s_crd.cyr`), each part left out when it is not set, so a manifest
  without them has the bytes it had:
  - of the crew, `budget` (`maxTokens`, `maxCostUsd`), `manager` and `maxConcurrency`;
  - of a task, `budget`, and what it asks of its agent: `requiredTools`, `complexity`, `domain`, `gpuRequired`, `personalityTrait` and
    `personalityGroup`;
  - of an agent, `backstory`, `llmModel`, `gpuRequired`, `gpuPreferred`, `gpuMemoryMinMb`, `hardware` and `personality`.

  One that is not what it has to be refuses the manifest, where the readers of most of them would take it for nothing set.
- `agnosai_crew_crd_from_value_why` says why a manifest was refused, as it spells it:
  `spec.tasks[1].budget.maxTokens is not a whole number of 0 or more`.
- `agnosai_hw_requirement_check`, the agents route's check of a `hardware`, for a library caller. Its reader takes an accelerator it does
  not know for a CPU.
- `agnosai_semaphore_join`, `agnosai_semaphore_await` and `agnosai_semaphore_leave`: a place in the queue taken apart from the wait in it.

### Changed

- The scorer's warning says which task, and whether a hint or its context held it. `task has malformed required_tools context` is
  `task has malformed required_tools`, with `task_id` and `from=hint` or `from=context`.

### Fixed

- **Crews submitted one after another get their turns in that order.** `agnosai_orchestrator_submit_crew` started a thread and the
  thread joined the queue, so of two crews the second could be first: about 4 times in 10 on a busy machine. The place is taken before
  `submit` returns. A crew resumed from its log takes its own the same way.

### Performance

- Running a crew costs what it did: the 12 rows of `crew_runner` are between 1.9% less and 0.8% more than 2.8.5's, the best of 10 rounds in
  turn. `rest_create_crew_2_tasks` 170.6 → 174.4 µs by the best round, and level by the median one.
- Taking and giving back a free turn is two steps now: `semaphore_acquire_release` 103 → 126 ns, once a crew.
- Scoring an agent reads 1% to 5% more in the full benchmark file over 24 rounds, with the scorer as it was. Timed by itself it does not: a task
  with a full context 885 → 862 ns, a bare one 162 → 166. Where its code lands moves a row by up to 8%.

## [2.8.5] — 2026-12-20

A crew's answer says which agent had each task. Since 2.8.0 a request could say what a task needs of an agent, and nothing in the answer
said who got it.

### Added

- **`agent` on each result of `POST /api/v1/crews`**: the `agent_key` of the agent that had the task, beside `assigned_by`, and the
  manager's on its own answer. It is who `task_started` named. **It is there however the task ended**: answered, refused by the gateway,
  stopped by its tools, rejected by a reviewer, over its budget, cancelled, or with no gateway. Who had a task matters most when it
  failed. A task no agent had has none.
- **`agent` on each task of `GET /api/v1/crews/{id}/snapshot`** once the task has started, so a client that lost its stream can tell.
- `agnosai_task_run_by` and `agnosai_task_with_run_by`, which is where a run keeps it. It is not part of the task, and its JSON never
  carries it.

### Changed

- **Every result's `metadata` has `agent`** in `GET /api/v1/crews/{id}`, in a crew's log and in the library, where only one the model
  answered did. A crew resumed from its log keeps it. A result from a log written before this reads as it was.
- `GET /api/v1/dashboard/agents` lists every agent that had a task, as it goes by that key. It listed those a model had answered for.
- `scripts/gate.py --container` stops its container when it is stopped.

### Performance

- Running a crew costs at most 1.6% more, the best of 10 rounds in turn with 2.8.4: `crew_10_tasks_parallel_4` 430.6 → 437.5 µs,
  `rest_create_crew_2_tasks` 166.3 → 167.2. Reading back a crew whose results named nobody costs 12% more, as each is a member longer:
  `rest_get_crew_2_tasks` 5.48 → 6.12 µs.

## [2.8.4] — 2026-12-20

A crew request is run as it reads, or refused. Until now a misspelt mode ran the crew in another one, and the answer was a 200
([ADR 045](docs/adr/045-a-crew-request-is-run-as-it-reads-or-refused.md)).

### Breaking

- **`POST /api/v1/crews` refuses what it misread.** What to change is what the `error` says:

  | Sent | It was | It is |
  |---|---|---|
  | `"process": "paralel"`, `"DAG"` or `""` | run as `sequential` | 422, `process is not sequential, parallel, dag or hierarchical` |
  | `"max_concurrency": 0`, or 1000 | run as 1, or 64 | 422, `max_concurrency is not a whole number from 1 to 64` |
  | a `max_concurrency` on a crew that is not `parallel` | nothing | 400, `max_concurrency is only for a parallel crew` |
  | a dependency on a later task, in a `sequential` crew or a `hierarchical` one | run first, without its answer | 400, `task 0: dependency 2 runs after it in a sequential crew: list it first, or use dag` |
  | a dependency in a `parallel` crew | not kept | 400, `task 2: a parallel crew keeps no dependencies: use dag` |
  | an empty `description` | run | 422, `task 1: description is empty` |
  | an `expected_output` of more than 10,000 bytes | cut at 50,000 characters | 400, `task 1: expected_output is longer than 10000 bytes` |

  **The one to look for is a dependency in a crew that names no `process`**, which is a `sequential` one: if it depends on a later task,
  name `dag`. A crew with no `process` and no such dependency runs as it did.
- `agnosai_validate_crew_request` makes the 400s of these for a request built in the library. A crew built with
  `agnosai_crew_with_process` is not a request, and runs as it did.

### Changed

- The 400 for a long description says the limit, as an agent's does: `task 1: description is longer than 10000 bytes`, where it was
  `task 1: description exceeds max length`.

### Performance

- Posting a crew costs what it did: `rest_create_crew_2_tasks` 168.0 → 167.1 µs (−0.5%), the best of 12 rounds in turn with 2.8.3.

## [2.8.3] — 2026-12-20

An agent in a request is checked, as a task in one is. Until now what was wrong in it was dropped, and the crew ran without it: an
agent whose `tools` was a string had no tools, and the answer was a 200.

### Breaking

- **`POST /api/v1/crews` and `POST /api/v1/agents/definitions` refuse an agent they would not read whole**, where they answered 200
  or 201. What to change is what the `error` says:

  | Sent in an agent | It was | It is |
  |---|---|---|
  | a member of the wrong type: `"tools": "echo"`, `"gpu_required": "true"` | left out | 422, `tools is not an array` |
  | a member there is not: `"tool": ["echo"]` | left out | 422, `unknown member "tool"` |
  | a level there is not: `"complexity": "extreme"` | read as `medium` | 422, `complexity is not low, medium or high` |
  | an accelerator or a family there is not, in `hardware` | read as `cpu` | 422, naming those there are |
  | an empty `agent_key`, `name`, `role`, `domain`, `llm_model` or tool | kept | 422, `llm_model is empty` |
  | a string of more than 10,000 bytes, more than 64 tools, or a tool's name of more than 256 | kept | 400, `goal is longer than 10000 bytes` |
  | two agents of one crew with one `agent_key` | both kept | 400, `agent 2: agent_key is the same as agent 0's` |

  **What works is as it was**: null for any member that may be left out, a definition posted back as it was answered, every preset's
  agents, a level in any case, `simple` and `complex`, and an empty `goal` or `backstory`.
- `agnosai_validate_crew_request` makes the last two of those checks for a crew built in the library too. An over-long key or role is
  told by its name, where it was `field exceeds max length`.

### Added

- **`agnosai_route_agent_check` and `agnosai_route_agent_limits`**, the checks, for a consumer with routes of its own. Definition files,
  and the logs crews are resumed from, are read as they were.

### Fixed

- **An agent whose `complexity` is `simple` or `complex` is scored as `low` or `high`.** The model router read both words and the scorer
  took them for `medium`, so such an agent was given the model of one level and the tasks of another.
- **A definition that is refused keeps nothing for good.** It is read into the request's memory first.

### Performance

- Checking an agent adds about 3 µs to posting its crew: `rest_create_crew_2_tasks` 165.7 → 168.9 µs (+1.9%), the best of 12 rounds in
  turn with 2.8.2.
- Scoring an agent is a little faster, as a level is told by its length: `score_agent_no_context` 180 → 171 ns (−5%),
  `score_agent_rich_context` 943 → 910 (−3%), the best of 27.

## [2.8.2] — 2026-12-20

A refused crew request says which value was wrong. It was told `body is not a valid crew run request`, whatever it was, in a body
that can hold 1,000 tasks.

### Changed

- **The `error` of a 422 from `POST /api/v1/crews` says where and what**: `task 3: personality_trait is not a trait`,
  `task 3: required_tools holds more than 64 names`, `task 0: unknown member "require_tools"`,
  `agent 0: personality has no trait "Warmht"`, `manager is not a string`. For a short list it says what is allowed:
  `task 3: risk is not low, medium or high`. It is the first thing wrong as the body is read, noted by the check that refused it.
  ⚠ **Only the text is new**: what is refused, when, and the status are as they were.
- **`POST /api/v1/agents/definitions` says it too**, as it reads an agent the same way: `goal is missing`, where it was told
  `body is not a valid agent definition`.
- **A value is never repeated.** A member or a trait that does not exist is quoted, cut to 64 bytes by whole characters, with a `?`
  for a byte that is no character.

### Added

- **Both refusals are logged**, at `warn` with the reason, as a crew's 400 was.
- **The readers say why to a caller that asks**, through a small record of the caller's (`src/refusal.cyr`):
  `agnosai_crew_req_from_value_why_a`, `agnosai_task_req_from_value_why_a`, `agnosai_agent_from_value_why_a`,
  `agnosai_personality_read_why` and `agnosai_spend_limits_from_value_why`. The forms without `why` are as they were.

### Fixed

- **A refused crew with a long name was logged without its reason**: the name filled the line. It is cut to 64 bytes there.

### Performance

- A request that is taken costs what it did: `rest_create_crew_2_tasks` 165.4 → 165.6 µs (+0.1%), the best of 10 rounds in turn with
  2.8.1, and all 26 rows of `core` and `rest_crews` within 1.6%.

## [2.8.1] — 2026-12-19

The release gate is in the repo, and a test no longer fails because the machine is busy. Nothing in the library or the server
changed but the version they say.

### Added

- **`scripts/gate.py` runs everything CI runs, before CI does.** It reads its steps from `ci.yml`, so a step added there is in
  the gate, `cyrius fuzz` among them, which no local script ran. `--container` runs the same steps in a bare ubuntu:26.04, as a
  new user with nothing installed, to find what only works on one machine.
- **`scripts/suites.py`** compiles the suites side by side and runs them one at a time, and names the one that failed.
  `--busy` runs each on two CPUs shared with 32 spinning processes. That fails all four tests known to have failed for load before.
- **`scripts/mutants.py`** breaks the code from a list, one change at a time in a copy of the tree, and says which changes no
  test noticed. Two lists come with it: 2.8.0's task hints (`tests/mutants/task_hints.toml`, 47) and the waits, wakes and
  deadlines (`tests/mutants/waits.toml`, 29).
- **`scripts/bench.py`** waits for the machine to be quiet. `compare <tag>` runs two versions in turn, and `record` writes a
  version's rows to `bench-history.csv`, reading again any file that was read while the machine was busy.
- **A [guide to testing](docs/guides/testing.md)**: running the tests, writing one that fails only for a bug, and testing the tests.

### Changed

- **`scripts/bench-history.sh` is `bench.py record`.** It ran the benchmarks once and kept whatever it read.

### Fixed

- **23 suites held something to a time that a busy machine could miss**: a spawn to 4 ms, a wake to 700, a cancel to 500, a thread
  to two seconds. `sandbox_spawn` and `sandbox_wasm` had been seen to fail for it, and `--busy` found `orch_lifecycle` does too. Each
  now checks the order of things or what was logged, or gives the bug it is there for a cost of a minute and allows half of that.
  Putting back 29 of those bugs, one at a time, fails a test every time.

## [2.8.0] — 2026-12-19

A task in a crew request says what it needs of an agent. Before, only a crew built through the library could, and one posted
over HTTP went by its agents alone.

### Added

- **Six hints on a task in `POST /api/v1/crews`**, each optional: `required_tools`, `complexity`, `domain`, `gpu_required`,
  `personality_trait` and `personality_group`. They are what the scorer weighs each agent by, in every process mode, a
  manager's pick of its workers included. ⚠ **They rank the agents and refuse none**: a task whose `required_tools` no agent
  holds still runs, on the one that fits best otherwise. A value that is not one refuses the request, 422, before anything
  runs: a wrong type, an unknown level, trait or group, an empty string, more than 64 tools, a tool name past 256 bytes or a
  domain past 10,000. See [ADR 044](docs/adr/044-a-tasks-hints-rank-its-agents-and-the-model-is-not-shown-them.md).
- **The model is not shown a hint.** The request a task sends is the one it sends with none, byte for byte, so it costs no
  tokens and hoosh's cached answers still match.
- **`agnosai_task_with_hint(t, key, value)`** does the same in the library, with `agnosai_task_with_hint_a` for a task in an
  allocator, `agnosai_task_with_hints` and `agnosai_task_hints`. The same names in a task's context are scored as they were,
  and still go into its prompt. When a task has both, the hint is scored.
- **A task's JSON has a `hints` object when it has some**, and no new member otherwise. A crew's log is made of it, so a crew
  that resumes picks the agents it would have.

### Performance

Against 2.7.4, the two run in turn on a quiet machine:

- **A task that asks for nothing is scored faster**, as its empty context is no longer looked in: `score_agent_no_context`,
  289 → 165 ns (−43%). That is every task posted over HTTP without hints.
- A task that asks through its context costs a little more to score, as its hints are looked for first:
  `score_agent_rich_context` 860 → 897 ns (+4%), `score_agent_gpu_required` 328 → 358 (+9%),
  `score_agent_personality_group` 638 → 689 (+8%). Ranking 100 to 1,000 agents is within 2%. Asking through hints costs what
  a context does: `score_agent_rich_hints`, 884 ns.
- **Posting a crew costs what it did, and all six hints on both of its tasks add 21 µs**: `rest_create_crew_2_tasks`
  170.0 → 171.3 µs (+0.7%, the best of 24 rounds in turn), and `rest_create_crew_2_tasks_hints`, new, 192.5.

## [2.7.4] — 2026-12-19

What the 2.7.x line had left over: memory a load test kept, two checks that read a text many times over, and names that
matched in English alone.

### Added

- **`agnosai_pubsub_unsubscribe(ps, pattern, ch)`** detaches one subscriber and closes its channel. Before, one could only
  leave with every other of its pattern, so a subscriber that had stopped reading was published to for good.
- **`src/mapped_arena.cyr`**, an arena that grows like any other and whose memory goes back to the system when it is freed.
- **`agnosai_str_fold_a`**, a copy of a text with its case folded, for searching.

### Changed

- **Names match in any script.** The crew assembler matches a member's role, name and tools with an agent's by Unicode case
  folding, so `ÉDITEUR` finds `éditeur` and `ИНЖЕНЕР` finds `инженер`. Through 2.7.3 only `A-Z` folded, and any other name
  matched by its exact spelling. `agnosai_str_eq_ci` and `agnosai_str_contains_ci` are the two functions; the form that takes a
  literal, `agnosai_str_contains_ci_cstr`, still folds ASCII alone.
- **The presets are embedded by the toolchain** (`cyrius.cyml`'s `[embed]`). `scripts/gen-presets.sh` and the source file it
  wrote are gone. `agnosai_preset_json` answers the same three documents in the same order, now with the indentation they are
  written with. See the note in [ADR 027](docs/adr/027-the-built-in-presets-are-an-example-library.md).
- **The guard bundle** (`dist/agnosai-guard.cyr`) also needs `unicode/casefold` from the standard library. Its sidecar names it,
  and a consumer with `unicode` in its `stdlib` list has it.

### Fixed

- **A load test kept its memory for good.** One run at the cap of 500 users, against a real target, took a process from 68 MB to
  4,503 MB where huge pages are always on, and it stayed there: each user has three arenas, sandhi takes a 16 MiB buffer in two
  of them, and the pools they came from keep what they are given. A user's arenas are now mapped for the run and given back
  after it. The same run now leaves it at 49 MB, from 21, and never above 172 in three. What stays is sandhi's own, 568 B a
  request. A server starts at 243 MB where it took 290, as it no longer sets 48 arenas aside.
- **A system prompt leaked in capitals was missed in any script but Latin.** The output filter folds case as above, so a Russian
  prompt that a model is asked to shout back is found.
- **Looking for a crew that has no saved state** costs one call to the kernel again. A check for a directory, added in 2026-08
  after a crash, came before the file was opened, and is now made only once something is there.

### Performance

Against 2.7.3, the two versions run in turn, the best of 15 to 23 runs of each:

- **The injection scan reads a text once**, where it read it once a pattern, 31 times. It answers as it did, held to the old
  scan on 30,000 generated texts. `prompt_scan_clean_4k`: 356 → 9.4 µs (−97%). `handoff_render_3_answers_4k`: 1,565 → 187 µs
  (−88%).
- **The prompt-leak check looks at every 43rd place in an answer**, where it tried each window of the prompt at every place. It
  runs on every answer a model gives. `leak_check_4k`, a 300-byte prompt and a 4 KiB answer: 6.07 ms → 69 µs (−99%).
- `assembler_match_score`: 277 → 172 ns (−38%). `assemble_team_5m_20a`: 19.7 → 23.0 µs (+16%), as names that do not match are
  now checked for letters past ASCII.
- `durable_load_miss`: 4.70 → 2.85 µs (−39%). `durable_load_hit` is unchanged at 5.7 µs. It read 4.2 µs in 2026-08, and the
  difference is the directory check that fixed a crash, which stays.
- A load test's user costs 39 µs to set up and clear away, from 2.9, for memory that is given back
  (`load_test_user_memory`): 20 ms for a run of 500.

### Internal

- **Library code is cited by function and not by line.** 102 comments named a line of `lib/`, and four still pointed at what they
  meant. `scripts/check-clean.sh` refuses new ones.
- `durable_state` makes its directories with the standard library's `xmkdir`.
- A test of 2.7.2's could fail on a busy machine: `orch_lifecycle` wanted events from a crew cancelled before its turn came, which
  has none.

## [2.7.3] — 2026-12-19

Benchmarks that measure the code and not the process they run in. **The binary is 2.7.2's but for the version it answers**, byte
for byte.

### Changed

- **Rows that start threads are measured at one level**, in files that set it before the first (`_b_level`,
  `benches/helpers.cyr`). The same crew read 505 µs or 773 by what ran before it. The cause is where a thread's stack lands: on
  a huge page, it costs 50 µs more. Filed against cyrius, which can end it with one flag.
- **`benches/crew_runner.bcyr`** and **`benches/tool_loop.bcyr`** (new) take those rows from `benches/orch.bcyr`.
  `benches/rest_crews.bcyr`, `traced.bcyr` and `handoff.bcyr` set the level too.
- **`lt_aggregate_*` builds its workers off the clock.** The "~3.6x regression" open since 2.0.6 was the fixture's, and the
  aggregation has taken 18 ms throughout.
- **Every row whose measurement changed has a new name**, 24 of them, so no old number is set beside a new one. The table is in
  [`docs/development/performance.md`](docs/development/performance.md), with what moves a row and how to compare two builds on
  a busy machine.

### Performance

No code changed, so these are levels and not gains. First or last in their file, the 16 crew and tool-loop rows read within
2.8% of themselves, each sample taken with the machine under 12% busy. The 91 rows that stayed in `benches/orch.bcyr` are at
2.7.2's level, median +1.6%.

From `bench-history.csv`, where a figure is an average: `crew_10_tasks_sequential` 391 µs, `crew_10_tasks_parallel_4` 468 µs,
`tool_loop_four_calls_at_once` 177 µs, `rest_create_crew_2_tasks` 186 µs, `lt_aggregate_10x10000` 18.2 ms and
`lt_aggregate_500x200` 17.9 ms, which are the same work and now read so.

## [2.7.2] — 2026-12-19

Tests and benchmarks for what nothing covered, and the bug they found.

### Fixed

- **A cancel could be answered and then undone.** A finished state does not change, and between two points it did:
  - **After a crew's last event and before its state was stored**, which an audit record and, with `AGNOSAI_STATE_DIR` set, a
    sync to disk come between. The cancel was answered 200 and audited as `crew_cancelled`, and the crew then read
    `completed`. It is refused now, 409, as any cancel of a finished crew is.
  - **After a parallel or DAG crew saw its deadline, while it waited for calls in flight.** The cancel was answered 200, and
    the crew then read `failed` for `timeout`. It reads `cancelled` now.

  A run and a cancel settle which came first on one word (`agnosai_crew_flag_cancel`), by compare-and-swap. See the 2.7.2
  notes in [ADR 032](docs/adr/032-the-crew-lifecycle-is-one-state-machine.md) and
  [ADR 022](docs/adr/022-crew-events-and-status-say-what-happened.md).

### Changed

- **`agnosai_crew_runner_is_cancelled`** answers 0 for a run that ended without being cancelled, whatever is asked of it
  after. A consumer that raises the flag from `agnosai_crew_runner_cancel_flag` itself should call
  `agnosai_crew_flag_cancel`, which says whether the cancel was taken. Storing 1 still stops a run.

### Added

- **Tests**, each for behaviour nothing asserted:
  - orchestrator: 18 crews at a time cancelled from two threads, in which the answer, the events, the state, the registry
    and the audit trail must agree; a DAG cancelled mid-run; the cancel's audit entry and each task's level; `task_ms` in
    every mode; a crew and a DAG of one task; 200 KB over IPC, there and back.
  - core: `"cpu"` on the wire, and several devices of one type among others.
  - sandbox: a guest that runs out of fuel reads -2, a guest that reads an empty stdin ends, and the Python bridge's
    `"error": null`.
  - tools: the type of every parameter of the AGNOS tools, and the echo tool's.
  - server: the name of every kind of finding the output filter makes, a body's `Content-Type` against a bad token, and the
    arena forms of the rate limiter.
- **Seven benchmarks.** `process_execute_argv_echo`, `process_execute_argv_cat_stdin`, `process_execute_shell_echo` and
  `wasm_execute_hello`, at the end of `benches/sandbox.bcyr`; `audit_recent_10_of_1000`, `_100_` and `_1000_`, at the end of
  `benches/orch.bcyr`.

### Performance

The cancel fix costs a crew nothing that can be measured. Against 2.7.1, interleaved, eight rounds at a load of about 4, nine
crew rows read −5.5% to +0.8%: `run_crew_1_task_sequential` 75.6 → 73.8 µs, `run_crew_10_tasks_parallel_4` 677 → 673 µs.

The new rows, from `bench-history.csv`. A sandboxed call is confined, with no network, as it comes:
`process_execute_argv_echo` 1.18 ms, `process_execute_argv_cat_stdin` 1.21 ms, `process_execute_shell_echo` 1.93 ms,
`wasm_execute_hello` 6.50 ms. Reading the trail is linear, about 0.57 µs an entry: `audit_recent_10_of_1000` 5.66 µs,
`_100_` 56.5 µs, `_1000_` 572 µs.

## [2.7.1] — 2026-12-19

`rust-old/` is gone. 2.7.0 ported the last of it, and the user's call was that it goes then. **The binary is the 2.7.0 one but
for the version it answers**, byte for byte.

### Removed

- **`rust-old/`**, the Rust v1.1.0 tree: 161 files, and about 13 GB of ignored cargo output beside them. Nothing built,
  tested or read it. Every tag through 2.7.0 carries it, so a `rust-old/` path cited in a comment, an ADR or a document is
  read with `git show 2.7.0:rust-old/<path>`. Those citations stay.
- **`.gitignore`**: `/target`, `**/*.rs.bk`, `criterion/`, `tarpaulin-report.*`, `.cargo/` and a note on `agnosai-server`.
  `**/target/` stays, for the two Rust crates that do: `sdk/agnosai-tool-sdk` and `examples/wasm-tools/hello-tool`.

### Changed

- `CLAUDE.md`, `README.md`, `CONTRIBUTING.md`, the architecture overview, the port plan, the performance page, the roadmap and two
  script headers describe the Rust tree as history to be read from a tag, where they said it was in the tree and due to go.

## [2.7.0] — 2026-12-19

An agent's personality, on [bhava](https://github.com/MacCracken/bhava) 3.1.3
([ADR 043](docs/adr/043-an-agents-personality-is-bhavas-copied-and-capped.md)). It was the one part of the Rust line still to
come, so the port is done.

### ⚠ Behaviour changes

- **An agent's `personality` is read, and one that is not a profile refuses the agent**: 422 from `POST /api/v1/crews` and
  `POST /api/v1/agents/definitions`. Through 2.6.2 any value was accepted and ignored. A body that has been sending one
  will now find it heard or refused. `null`, or no such member, is as it was.
- **A crew spec read from JSON with an agent or a task it cannot read is refused** (`agnosai_crew_from_json`,
  `agnosai_crew_from_value`). It was kept without them, and ran, and said nothing.
- **The scorer's `unmeasured` is `[]`**, where it listed `personality`. A perfect match can score 1.0, where 0.925 was the
  most.

### Added

- **`personality`** on an agent: `name`, `description` and `traits`, a map of trait to level such as
  `{"Precision": "Highest"}`. In requests, definitions, presets, YAML, packages, crew specs and the crew log, so a crew that
  resumes keeps it.
- **agent**: `agnosai_agent_with_personality`, its `_a` form, and `agnosai_agent_personality`. The profile is copied into the
  agent's allocator, so the caller's own stays the caller's to drop.
- **`src/personality.cyr`** (new, port-local): `agnosai_personality_read`, `agnosai_personality_copy_a` and
  `agnosai_personality_to_value_a`. Reading allocates nothing, so a refused one costs nothing.
- **crew_runner**: a `## Personality` section in the system prompt, and in MCP's `prompts/get`, which renders the same one.
  Only bhava's fixed sentences are in it, never the profile's name or description. The temperature moves from 0.7 with the
  agent's traits, between 0.15 and 1.0.
- **scoring**: `agnosai_personality_score` measures an agent's profile against the `personality_trait` or
  `personality_group` in a task's context. It stays 0.5 for an agent with no profile and a task that asks for neither.
- **`[deps.bhava]`** at 3.1.3. A consumer's `cyrius deps` resolves it from agnosai's manifest, as it does majra and kavach.
- **`tests/personality.tcyr`** (new), and five benchmark rows, at the ends of `benches/core.bcyr` and `benches/orch.bcyr`.

### Fixed

- **`fuzz/crew_request.fcyr` had never fuzzed a task.** The task in its seed had no `id`, so the reader left it out and kept
  the spec. The reader refuses such a spec now, which failed the harness and showed it. The seed is whole, the harness
  checks that it is, and the agents in both seeds have a personality.

### Performance

Against 2.6.2, interleaved, the best of each side's eight rounds, in a probe of the rows this could touch, with other
projects' work on the machine.

- **An agent with no personality costs what it did**: median +0.8% across 13 rows, all within 5%. `score_agent_no_context`
  331 → 335 ns, `crew_build_system_prompt` 1.41 → 1.39 µs, `agent_from_json` 12.9 → 13.1 µs,
  `run_crew_10_tasks_sequential` 351 → 342 µs.
- New rows: `score_agent_personality_trait` 1.11 µs, `score_agent_personality_group` 803 ns,
  `crew_build_system_prompt_personality` 3.18 µs, `agent_from_json_personality` 7.22 µs, `agent_to_json_personality`
  21.6 µs, as it writes all fifteen traits.

## [2.6.2] — 2026-12-18

The tracing export, finished: every request a guarded route answers is a span, with its crew, the pick of each agent,
each tool and each sandbox run under it; a log line names its module and its span; and the operator says what a caller's
trace is worth ([ADR 042](docs/adr/042-every-request-is-a-span-and-a-log-line-names-it.md)). With it, the spans the Rust
line had are all here, and `personality` is the last of the port.

### ⚠ Behaviour changes

- **stderr stays JSON with a collector configured.** Through 2.6.1 setting `OTEL_EXPORTER_OTLP_ENDPOINT` turned the log
  to plain text, as the Rust line's did, which broke whatever parsed it.
- **A log line's `target` is its module's path**, `agnosai::server::serve`, where every line said `agnosai`. A filter on
  `target == "agnosai"` now matches only the binary's own lines and a dependency's.
- **A crew from a request is the child of the request's span**, not of the caller's, so a query for root
  `invoke_workflow` spans finds only crews no request started. A task is three spans where it was two.
- **With no collector configured, a caller's `traceparent` goes on to the gateway**, as the W3C recommendation has a
  service that records nothing do. Through 2.6.1 it was dropped.
- **The exporter's ring holds 1,024 spans**, from 256.

### Added

- **`AGNOSAI_OTEL_INBOUND=honour|restart|record`** (`agnosai_telemetry_set_inbound`): whether a request joins its
  caller's trace, starts its own and links to it, or joins it whatever the caller says of sampling. Any other value is
  read as `restart`, with a warning.
- **router**: a SERVER span for each request a guarded route answers, named by the route's pattern
  (`agnosai_route_pattern`), begun by `agnosai_route_span_open_a` and ended by `agnosai_route_span_close`, or with its
  stream. A probe, the Agent Card, a 404, a 401 and a 429 get none, as anyone can send those.
- **The steps**, each a span under the one it happens in: `select_agent`; `sandbox process`, `python`, `oci` and `wasm`;
  `cancel_crew`; and for a consumer that calls them, `delegate_tasks` and `estimate_crew_cost`. Each comes of an `_in`
  form that takes the span context it runs under.
- **telemetry**: `src/telemetry/opspan.cyr`, a span that is a name, a kind and up to eight attributes
  (`agnosai_span_new_a`, `agnosai_span_set_str`, `_int`, `_f64`), and an open one (`agnosai_span_open_a`,
  `agnosai_span_open_internal_a`, `agnosai_span_close`, `agnosai_span_close_error`). `_a` forms of the four GenAI
  constructors and of `agnosai_telemetry_span_ctx`.
- **`chat`** carries `gen_ai.request.max_tokens`, `gen_ai.request.temperature` and `gen_ai.response.finish_reasons`;
  **`invoke_agent`** the tokens of every call its task made; **`invoke_workflow`** `agnosai.crew.process`; an `/mcp`
  request `mcp.method.name`, and an `/a2a` one `rpc.method`.
- **`tracestate`** is carried onto every span of its trace and on to the gateway, and **`Span.flags`** says whether a
  span's parent is in another process. `agnosai_crew_with_span_context` runs a crew under a context its caller holds.
- **`src/log.cyr`** (new, port-local): `agnosai_log` and `agnosai_log_kv`, which every log line goes out through, with
  its module's `target` and its span. The JSON line carries `trace_id`, `span_id` and `trace_flags` for one in a span.
  A consumer with a sakshi hook of its own sees what it saw.
- **`scripts/check-log-lengths.py`** also fails a log call that names another module, or that goes round `src/log.cyr`.
- **`agnosai_http_header_joined_a`**: every line of a list header as one value.
- **`tests/telemetry_spans.tcyr`** and **`tests/telemetry_steps.tcyr`** (new), and `tests/span_helpers.cyr`, which reads an
  exported batch. **`benches/traced.bcyr`** (new), and five rows at the end of `benches/telemetry.bcyr`.

### Changed

- The HTTP server span left the GenAI record, as ADR 024 said a third kind of span would have it do. Its constructor and
  accessors are unchanged.
- 129 log calls in 56 modules go through `src/log.cyr`. The `[lib.guard]` profile gains it, as both its modules log.

### Fixed

- **A SIGTERM killed the server where it stood when a collector was configured**, with nothing drained and the spans still
  in the ring lost. The exporter's thread was made before the signals were blocked, so it took the signal, whose default
  is to end the process. A crew that `AGNOSAI_STATE_DIR` resumed at start-up ran on such a thread too. The binary blocks
  both signals before it makes any thread (`agnosai_serve_block_signals`), and the exporter's own thread blocks every one,
  for a program that embeds it.
- **A traced request keeps nothing on the global heap**, where each span left its record and its context there for good.
  Both are in the arena of the work they describe now.
- **A full exporter ring leaked each time it filled**, when its spans were over about 700 bytes: its arenas were fixed,
  and spilled to the heap that is never freed. They grow now, and keep what they grew to.
- **`tests/orch_lifecycle.tcyr` failed now and then on a busy machine.** It took two tasks to be at once by timing, and
  the slow one's thread could start after the three instant ones had ended. The test makes them meet.

### Performance

Against 2.6.1, interleaved, the best of each side's rounds. The machine's clock is `hpet`, about 1.7 µs a read, and a span
reads it as it begins and as it ends, so a span costs less where the clock does.

- **With telemetry off a crew costs what it did**: `run_crew_1_task_sequential` 76.4 → 76.4 µs,
  `run_crew_10_tasks_sequential` 334.5 → 334.7 µs, `run_crew_10_tasks_parallel_4` 425.0 → 425.8 µs.
- **A request that sends a `traceparent` pays for its parse on every guarded route**, where only a crew's did:
  `route_get_crew_untraced` 1.23 → 1.56 µs. One that sends none does not.
- **A span that is recorded costs about 19 µs, its encoding in it**: `route_get_crew_traced`, which had no span and has one,
  1.3 → 20.5 µs; `route_crew_2_tasks_traced`, six spans where it was three, 394 → 450 µs (+14%);
  `run_crew_10_tasks_sequential_traced`, with ten more, 610 → 798 µs (+31%).
- `tool_execute_no_gate` 27 → 32 ns: a tool's call now holds its caller's span context with telemetry off too.
- New rows: `span_step_off` 48 ns, `span_step_on` 12.7 µs, `log_line_json` 931 ns, `log_line_json_in_a_span` 1.39 µs,
  `otlp_encode_server_span` 9.56 µs.

## [2.6.1] — 2026-11-13

Server edges: a stream ends when its client leaves or the server stops, and a stop drains what is in flight
([ADR 041](docs/adr/041-a-stream-ends-when-its-client-or-the-server-does.md)); path parameters are decoded; `/mcp`
checks `Origin` and its `tools/call` costs the global heap nothing (ADR 039's 2.6.1 addendum); `hot_config` wakes
a reader on a reload; a JWT key can come in a certificate.

### ⚠ Behaviour changes

- **A stop waits for the requests in flight**, for `AGNOSAI_SHUTDOWN_GRACE_SECS` at most (25 by default), and ends
  every open stream whole within 50 ms. Through 2.6.0 a SIGTERM cut every request in flight short. A second SIGTERM
  or SIGINT stops the wait. `AGNOSAI_SHUTDOWN_GRACE_SECS=0` is the stop as it was.
- **`/mcp` answers 403 to a browser request from an origin it does not let in**, in both MCP revisions: one that is
  not loopback, not in `AGNOSAI_MCP_ALLOWED_ORIGINS` and not `AGNOSAI_PUBLIC_URL`'s own. A request with no `Origin`,
  which is every client but a browser, is served as before. `*` in the list turns the check off.
- **A path parameter is percent-decoded**: `DELETE /api/v1/tools/my%20tool` removes the tool named `my tool`, where
  it looked for one named `my%20tool`. One that decodes to invalid UTF-8 is 400, after auth.
- **A crew stream ends when its client hangs up**, within one poll, and the crew goes on. Through 2.6.0 it held its
  pool worker until the crew ended, whoever was reading.
- **The route match is 40 bytes**, from 32: it says whether its parameter decoded to UTF-8.

### Added

- **shutdown** (`src/shutdown.cyr`, new, port-local): `agnosai_stream_wait`, a stream's wait on its connection that
  answers when the client hangs up (`POLLRDHUP`, a reset or an error) or the server stops, and otherwise sleeps the
  interval the streams slept; `agnosai_serve_drain(grace_ms)` and the count of requests in flight it waits on
  (`agnosai_serve_inflight`) and what it left (`agnosai_serve_drain_left`); `agnosai_serve_force_requested`;
  `agnosai_shutdown_grace_from` and `_env`. The stop flag
  moved here from `src/server/serve.cyr`.
- **router**: `agnosai_route_param_decode_a`, `agnosai_utf8_valid` (RFC 3629, as Rust's `str::from_utf8` reads it:
  no overlong form, no surrogate, nothing above U+10FFFF) and `agnosai_route_match_bad_param`.
- **MCP**: `agnosai_mcp_origin_ok_a`, `agnosai_mcp_origins_from`, `agnosai_url_origin`, and
  `agnosai_app_state_with_mcp_origins` / `agnosai_app_state_mcp_origins` (the app state is 80 bytes, from 72).
- **tools**: `agnosai_tool_input_new_a(a)`, an input whose map and whose tool's answer are `a`'s, and
  `agnosai_tool_input_set_a`.
- **hot_config**: the rest of `watch`. `agnosai_config_holder_generation`, `agnosai_config_holder_changed` and
  `agnosai_config_holder_wait(h, seen, timeout_ms)`, which parks on a futex until an update is published past `seen`;
  `agnosai_config_holder_update` bumps the generation and wakes every waiter.
- **auth**: a certificate PEM (`-----BEGIN CERTIFICATE-----`) is a JWT key, its RSA key read through sigil's X.509
  parser, as the Rust line's `DecodingKey::from_rsa_pem` took one. Its dates and issuer are not checked, as they were
  not there. A key's PEM in the same text is read first, as through 2.6.0.
- **`tests/server_live.tcyr`** (new): the server on a loopback port with pooled workers and their arenas, real
  sockets, a gateway on another: a crew joins the inbound `traceparent` through a worker's arena, which no suite
  reached before; a request in flight at a stop is answered whole and the loop returns after it; a stream open at the
  stop ends whole within a poll. **`tests/shutdown.tcyr`** (new): each answer of the wait, each way out of the drain,
  and the grace's parse.
- **ADR 041**; ADR 039's 2.6.1 addendum; pointers in ADRs 013 and 014.
- Bench rows, at the end of their files: `route_resolve_param_uuid`, `route_resolve_param_escaped`
  (`benches/server.bcyr`) and `mcp_tools_list_2026_07_28_origin` (`benches/protocols.bcyr`).

### Changed

- **The crew stream reads every write's result** (`src/server/routes/sse.cyr`), where it discarded all six: a failed
  write ends the stream, and nothing more is written to the connection. Its poll waits on the connection instead of
  sleeping, and so does the A2A streams' backoff. Both read the stop on every pass as well as in the wait, so a
  stream whose events never let it wait still ends at one. A departure is logged at INFO.
- **The serve handler counts each request in flight**, around the whole of it, and `agnosai_serve` drains once the
  loop stops for a stop, logging how many finished, or how many were left when the grace ran out.
- **The signal thread reads a second signal**, which ends the drain's wait, where it read one and returned.
- `main` logs `server shut down gracefully` only when the drain left nothing in flight, and `server shut down` when a
  second signal or the grace cut requests short (`agnosai_serve_drain_left`).
- **The serve handler's stream check resolves the route in the request arena**, as do its 400, 422 and 401: through
  2.6.0 the global heap kept 48 bytes of every GET's match. The resolver's parameter slot is on the stack.
- `main` reads `AGNOSAI_SHUTDOWN_GRACE_SECS` and `AGNOSAI_MCP_ALLOWED_ORIGINS`, logging each origin it lets in, and
  `*` at WARN.

### Fixed

- **A crew stream held its worker after its client left** (every write's result discarded, a sleep between polls →
  each write read and a wait on the connection). With `AGNOSAI_SERVE_WORKERS` streams whose clients had gone, the
  server answered nothing more until their crews ended.
- **A stop cut every request in flight short** (sandhi's stop returns at once, and `main` exited → the drain).
- **A path parameter was the segment as it arrived** (no decoding → the `percent-encoding` crate's decode under
  axum's `Path`, then a UTF-8 check).
- **`/mcp` read no `Origin`**, which both MCP revisions require of a server against DNS rebinding, and with auth off,
  its default, any page a browser opened could call its tools.
- **An MCP `tools/call` kept 601 bytes a call on the global heap**, in either revision (its input, its map, its keys
  and its tool's output built there → the request arena). `tests/server_routes_mcp_2026.tcyr` asserts 0.
- **A certificate-format JWT key was refused**, where the Rust line took one.

### Performance

- **Against 2.6.0**, three interleaved rounds of `server`, `protocols`, `core`, `rest_crews` and `orch` on the same
  `lib/`, at a load of about 5: median **−0.3%** across 170 rows, 139 within 5%.
- `route_resolve_probe` 142 → 127 ns (**−10.6%**), `route_resolve` 341 → 330 ns (−3.2%): the resolver's parameter slot
  is on the stack, where every resolve allocated it.
- **The `Origin` check costs `/mcp` one header pass**, about 0.1 to 0.4 µs a request. `benches/protocols.bcyr` alone,
  six interleaved pairs: `mcp_tools_list_2025_03_26` 3.46 → 3.56 µs (+3.0%), `mcp_tools_list_2026_07_28` 8.27 → 8.55 µs
  (+3.5%), `mcp_tools_call_2025_03_26` +1.6%, `mcp_tools_call_2026_07_28` +1.9%, `mcp_server_discover` +4.7%; every A2A
  row within 2.2% but `jcs_agent_card`, +3.6%, which nothing here touched. A loopback `Origin` that is present and let
  in reads 9.26 µs (`mcp_tools_list_2026_07_28_origin`, new). The full five-file run read these rows +6% to +11%, which
  the pairs, run alone, put down to run order.
- **An MCP `tools/call` keeps 0 bytes on the global heap**, from 601, in either revision.
- New: `route_resolve_param_uuid` 496 ns and `route_resolve_param_escaped` 485 ns, a parameter checked as UTF-8 and,
  with an escape, decoded.

## [2.6.0] — 2026-11-13

Protocol currency: `/mcp` serves MCP 2026-07-28 beside the revision it spoke
([ADR 039](docs/adr/039-mcp-serves-both-eras-on-one-endpoint.md)), and agnosai speaks A2A 1.0: an Agent Card the
operator can sign, and a JSON-RPC endpoint whose tasks are crews
([ADR 040](docs/adr/040-a2a-v1-tasks-are-crews.md)).

### ⚠ Behaviour changes

- **A `/mcp` request that names MCP 2026-07-28 is served under it**, in its `MCP-Protocol-Version` header or its
  `_meta`: checked against its `Mcp-Method` and `Mcp-Name` headers, answered with `resultType` and, on the lists and
  `resources/read`, `ttlMs` and `cacheScope`, and refused with 400, 404 or 202 where that revision says. A request with
  no version header, or one naming 2025-03-26, is answered as through 2.5.x, byte for byte. One whose body names
  2026-07-28 and whose header is missing, or names a revision this endpoint does not speak, is now refused, where it was
  served as 2025-03-26.
- **`GET /.well-known/agent-card.json` answers without auth**, as discovery must: the card says how to authenticate to
  the endpoint it names. `POST /a2a` takes the same auth as `/api/v1`.
- **A route response is 40 bytes**, from 32: it can carry a stream for the serve layer to run.

### Added

- **MCP 2026-07-28 on `/mcp`**: `server/discover`; `_meta`'s protocol version and client capabilities required; the
  `MCP-Protocol-Version`, `Mcp-Method` and `Mcp-Name` headers checked against the body, a Base64 `Mcp-Name` sentinel
  decoded, a header on two lines refused (`-32020`); an unsupported revision `-32022`, naming the two this endpoint
  speaks; `initialize` and an unknown method 404; a notification 202; a batch refused; an unknown tool `-32602`; a
  missing resource's error naming its `uri`; a cursor never issued `-32602`.
- **A2A 1.0** (`src/a2a_v1.cyr`): the Agent Card, with its endpoint under `AGNOSAI_PUBLIC_URL` or the request's host,
  its bearer scheme when auth is on, `streaming` and no push or extended card; and `POST /a2a`: `SendMessage`
  (blocking, or `returnImmediately`), `GetTask`, `ListTasks` (by context and state, paged), `CancelTask`,
  `SendStreamingMessage` and `SubscribeToTask` over SSE, the push-configuration methods and `GetExtendedAgentCard`
  answered as not supported, `A2A-Version` 1.0 required, every A2A error carrying a `google.rpc.ErrorInfo`, and a
  failed task's status message naming its crew's reason and its failed result's error.
- **A signed Agent Card**: `AGNOSAI_A2A_SIGNING_KEY` (a PEM private key, P-256 or RSA, read once), `_SIGNING_KID` and
  `_JKU`; the card signed once at start-up, ES256 or RS256, a JWS over its canonical form, and
  `agnosai_a2a_card_verify_es256_a` / `_rs256_a` to check one. Verified against openssl over Python's canonical form.
- `src/jcs.cyr`, the JSON Canonicalization Scheme (RFC 8785) over a bayan value, names sorted by UTF-16 code units;
  it refuses a float and a name twice rather than write them wrong.
- `src/http_headers.cyr`, a view of a request a route reads its own headers from, and
  `agnosai_route_dispatch_h_a`, which hands it on; `agnosai_route_stream_a`, a route answer the serve layer runs on the
  connection; `AGNOSAI_HTTP_ACCEPTED`; `agnosai_app_state_with_a2a`.

### Changed

- The serve layer dispatches through `agnosai_route_dispatch_h_a`, with the request, and runs a stream answer in place
  of sending a body.

### Performance

- **What the protocols cost** (`benches/protocols.bcyr`, new, a file of its own), each request in a request arena:
  MCP `tools/list` 3.4 µs under 2025-03-26 and 8.2 µs under 2026-07-28, `tools/call` 8.4 and 13.5 µs,
  `server/discover` 7.9 µs. Of the newer revision's difference, 2.4 µs is parsing its larger body, its `_meta`.
  A2A: the card 22.9 µs built per request and 26.3 µs sealed and signed (serializing its signature is the
  difference), its canonical form 16.3 µs, an ES256 signature 3.15 ms (once, at start-up), `SendMessage` of a one-task
  crew 50.8 µs, `GetTask` 7.6 µs, and a streamed one-task crew 1.28 ms.
- **The first cut**: a 2026-07-28 `tools/list` 10.0 µs and `tools/call` 16.6 µs, as each header lookup and each line
  count looked for the end of the headers again; the request's view finds it once, and one pass reads a header's
  value and how many lines name it. A stream polled its task every 50 ms from the start, so a task that ended in
  microseconds streamed for 50.5 ms; it polls from 1 ms, doubling to 50, and streams in 1.28.
- **Nothing else moved**, interleaved against a 2.5.2 build on the same `lib/`, three rounds of `orch`, `server`,
  `core` and `rest_crews` at a mean load of 4.72: median +0.4% across 158 rows, 141 within 5%. The route rows read
  −3.7% to +2.1%, but for the earlier revision's `initialize`, +4.6% and +5.3%, about 0.5 µs, its result built through
  the helpers both revisions share; a client sends one a session. Both kept-bytes lines read 0.

## [2.5.2] — 2026-11-13

The audit chain gives back what it lets go: each entry lives in a slot of its ring, which the chain reuses when the
entry leaves it ([ADR 038](docs/adr/038-an-audit-entry-lives-in-its-ring-slot.md)).

### ⚠ Behaviour changes

- **`agnosai_audit_chain_recent` hands back copies** of the entries, taken under the chain's lock, where it handed out
  the chain's own. An entry now lives in a ring slot that the next record past the cap resets, from whatever thread
  records it. A copy reads the same; an edit to one cannot reach the chain, as it could not through the vec before.
- **The entry `agnosai_audit_record` returns is valid until the ring takes its slot again**, `max_entries` records
  later. Through 2.5.1 it was valid for good, as nothing was given back. No caller in the tree keeps one.
- **An entry keeps a copy of its metadata**, where it kept the caller's tree, so a caller builds it wherever it likes
  and an edit to the caller's tree after recording no longer reaches the entry. `agnosai_audit_entry_metadata` reads
  the copy.

### Added

- `agnosai_audit_chain_recent_a(a, c, n)`, the copies in `a`.
- `agnosai_audit_scratch_acquire` and `agnosai_audit_scratch_release`: a scratch from the chain module's pool, to build
  an entry's metadata in and record it through.

### Changed

- **The chain is a ring of slot arenas** (`AGNOSAI_AUDIT_SLOT_BYTES`, 1,024 B): an entry, its id, strings, link,
  signature and metadata copy are built in its slot, and past the cap a record resets the oldest's slot and moves the
  head, where it removed the vec's first element and shifted the rest. The hash and the signature are built in a
  scratch: the caller's for `agnosai_audit_record_a`, a pooled one for `agnosai_audit_record` and
  `agnosai_audit_verify`. The hash chain, the signature and what `verify` checks are unchanged.
- The orchestrator, the crew runner and the tool loop build an entry's metadata in a pooled scratch and give it back,
  where they built it on the global heap, owning its strings. The crew runner's per-run audit scratch is gone, so a
  parallel or DAG crew no longer hashes on the global heap.
- `agnosai_audit_chain_with_key` keeps 1 entry for a `max_entries` below 1.

### Fixed

- **The server's audit chain kept 6,360 B a crew for good**: each entry the ring let go kept its memory, with the
  metadata its caller built and, for the orchestrator's own records, the hashing. With the server's chain on, the REST
  loop in `tests/orch_crew_arena.tcyr` reads 0 B a crew, and so does an A2A delegation.
- **A verify left a hash tree and a signature on the global heap for every entry it read**; it reads through a pooled
  scratch, reset per entry.
- **A reviewer's decision kept 16 B for good in each of its event and its audit entry**:
  `agnosai_approval_decision_to_wire` minted its spelling on the global heap per call. The two spellings are made once,
  and shared.
- The crew log's arena pool is built at module scope, as `src/arena_pool.cyr` requires, where it was built on first
  use: a wave's first two workers could each build one, and the loser's four arenas stayed for good.

### Performance

- **What the server keeps for a crew with its chain on**: `benches/rest_crews.bcyr`'s new `_chain_on` rows post the
  two-task crew with the orchestrator's own 10,000-entry chain, after enough posts to fill the ring and wrap it once:
  **2.5.1 kept 9,480 B a crew for good, 2.5.2 keeps 0**. 2.5.1's 6,360, the roadmap's number, was measured before
  its ring filled; past it, each record also re-hashed the entry it let go on the global heap. A full chain holds
  11,888,696 B, 1,188 B a slot.
- **What that costs, in time**, interleaved against a 2.5.1 build on the same `lib/`, three rounds of `orch`, `server`,
  `rest_crews`, `manager` and `handoff` at a mean load of 2.45: `audit_record` 26.9 → 16.7 µs (−38%), as eviction
  moves the head where it shifted 10,000 pointers; `audit_verify_256` 2.52 → 2.29 ms (−9%);
  `rest_post_crew_2_tasks_chain_on` 400 → 334 µs (−17%); the orchestrator's crews, whose chain is on,
  `run_crew_1_task_sequential` 98.3 → 85.8 µs (−13%), `run_crew_then_release` −13%, `run_crew_then_forget` −12%,
  `run_crew_at_registry_cap` −10%, `run_crew_10_tasks_sequential` −8%. Median +0.4% across 145 rows, 122 within 5%.
- ⚠ **Two parallel rows read +53% and +63% in that A/B**, `run_crew_10_tasks_parallel_4` and
  `crew_runner_10_tasks_parallel_4_watched`, and are not this release's: the second runs no chain at all. Run alone,
  interleaved three times, they read the same on both trees (727–757 µs against 721–755, and 684–748 against 683–724):
  in the full file 2.5.1 read them at 440 and 397 µs, where they sat for it, which is the row-position effect roadmap
  2.7.1 is for.

## [2.5.1] — 2026-11-13

The server's own crews live in arenas its orchestrator gives back, and every route that reads one holds it
([ADR 037](docs/adr/037-the-servers-crews-are-the-orchestrators-to-give-back.md)).

### ⚠ Behaviour changes

- **A crew the server built is given back once its registry lets it go and no route is reading it**: a crew from
  `POST /api/v1/crews`, an A2A delegation, or the `delegate` tool. Through 2.5.0 each stayed on the global heap for
  good, 13,144 B for a two-task crew posted, read, snapshotted and listed, which is now 0. Nothing on the wire changes:
  an evicted crew already answered 404.
- **`agnosai_orchestrator_crew_ids_a` hands out copies** of the registry's ids, in the allocator it is given, where it
  handed out the registry's keys, which for an arena crew are in the crew's arena.

### Added

- **Crews the orchestrator owns**: `agnosai_orchestrator_crew_arena`, an arena from the orchestrator's own pool;
  `agnosai_orchestrator_own_crew`, which gives it a crew built there and returns a hold for the builder; and
  `agnosai_orchestrator_crew_arenas_minted`. A crew is given back through `agnosai_orchestrator_release_crew` once its
  holds are 0 and its registry no longer has it, evicted, forgotten or never registered.
- **Holds**: `agnosai_orchestrator_hold_crew(o, id, &hold)` reads a registered crew and holds it if the orchestrator
  owns it, and `agnosai_orchestrator_let_go(o, hold)` lets go. A crew a consumer built is read with no hold, and
  eviction leaves it to its consumer (ADR 028).
- `agnosai_json_copy_a`, a copy of a JSON value that owns every string and key; `agnosai_validate_crew_request_a` and
  `agnosai_crew_has_dependency_cycle_a`; `agnosai_event_bus_sender_if`, a crew's sender without minting one.
- On the spec, `AGN_CREW_OWNER`, `AGN_CREW_HOLDS` and `AGN_CREW_PLACED`, under the owner's registry lock.

### Changed

- **The routes that read a crew hold it and copy what they render**: `POST` and `GET /api/v1/crews`, the snapshot, the
  dashboard's two routes and A2A, which serialize after the route returns, copy their answer before letting go; the
  SSE stream holds its crew for the whole stream; the `delegate` tool until it has copied the crew's id.
- `POST /api/v1/crews` reads its request into the crew's arena, as the spec takes its strings and agents as they are,
  and gives the arena back at once for a request it refuses. A2A reads its request into the request arena and copies
  what the crew keeps.

### Fixed

- **The SSE stream gave nothing back**: each stream minted a subscription, about 2.4 KiB, and its crew's id, on the
  global heap. It takes the bus's idle subscriptions and gives its own back, and keeps the id on its stack. It also
  subscribed to a crew that did not exist, which minted a sender and removed the channel of a crew that registered in
  between: it no longer does.
- **A valid crew request cost 152 B for good**: the cycle check's marks were a vec on the global heap. Validation and
  its messages are the request arena's now, and so is A2A's list of allowed fields, which cost 264 B a delegation. A
  refused request's warning is composed on the stack, where it was a line on the global heap.
- **With a state store, every registration allocated the list of logs eviction drops on the global heap** (2.5.0); it
  is the new crew's own now.

### Performance

- **What the server keeps for a crew**: `benches/rest_crews.bcyr` (new, a file of its own as roadmap 2.7.1 asks of
  crew rows, using only route functions 2.5.0 had, so it runs on both trees) posts a two-task crew with the registry's
  cap at 8: **2.5.0 kept 13,144 B a crew for good, 2.5.1 keeps 0**. With the server's audit chain on, its entries still
  keep 6,360 B a crew (roadmap 2.5.2).
- **What that costs, in time**, interleaved against a 2.5.0 build on the same `lib/`, medians of three at a load of
  2.08: posting a crew `route_create_crew_*` 92.6 → 109.8 µs (+19%), the arena it takes, scrubbed when it goes back,
  and the answer's copy; reading one `route_get_crew_*` 17.1 → 21.7 µs (+27%), the copy of what it renders; the
  dashboard's two routes +10–13%, a hold and a copy a crew; `rest_get_crew_2_tasks` 2.0 → 6.1 µs and
  `rest_post_crew_2_tasks` 271 → 288 µs. Microseconds a request, against memory that grew with every crew served.
- **The first cut walked the ended queue for every crew given back**, an arena check an entry, which cost a post at a
  full registry 40 µs (`route_create_crew_*` 144 µs). A crew eviction gives back skips the walk, as eviction took its
  one entry off the queue's head (ADR 037).
- The wider A/B against 2.5.0, four rounds of `orch`, `server`, `core`, `tools`, `crew_log` and `rest_crews` before the
  walk was skipped, at a mean load of 2.42: median +0.0% across 183 rows, 168 within 5%. The crew runner's rows did
  not move (`run_crew_*` −2% to +2%).

## [2.5.0] — 2026-11-13

Durable execution: a crew keeps a log and resumes from it, and a reader that fell behind its events resyncs from a
snapshot ([ADR 036](docs/adr/036-a-crew-keeps-a-log-and-resumes-from-it.md)).

### ⚠ Behaviour changes

- **A crew with a log builds and numbers every event**, whether or not anyone subscribed, as its log receives each
  one: a subscriber's first `seq` is then wherever the crew had reached, not 1 for the first event it was sent.
  Without a log nothing changes.
- **A wave's task reads `running` from its dispatch**, with its `task_started`, where through 2.4.3 it stayed
  `queued` until it ended. Nothing read it until the snapshot.
- **A hierarchical worker's `assigned_by` and `withheld_tools`, and the manager's `role`, are on its result when its
  `task_completed` goes out**, where they were added after.
- **With `AGNOSAI_STATE_DIR` set, the server resumes, before it listens, every crew a stopped process left mid-run**,
  and refuses to start on a directory another server holds. Unset, nothing changes.

### Added

- **The crew log** (`src/crew_log.cyr`, port-local): one JSON line a record, the spec first, then every event the crew
  sends, numbered, a finished task's whole result beside its `task_completed` and beside `approval_requested`, the
  crew's state beside `crew_completed`, and each tool call's intent, synced, before the call runs, ahead of any
  consumer's journal. `agnosai_crew_log_open_a`, `agnosai_crew_runner_with_log`, `agnosai_crew_log_journal_a`,
  `agnosai_crew_log_close`, `agnosai_crew_log_spec_value_a` and `agnosai_crew_log_spec_from_value`. A crew with a log
  and no bus gets a sender of its own.
- **Resuming**: `agnosai_crew_log_read` folds a log into a replay, and `agnosai_crew_runner_with_replay` runs from it.
  A task its log finished keeps its result and does not run again, in every process mode; an answer that waited on a
  reviewer is asked about again and not paid for again; **a task whose earlier attempt made a call whose effect may
  stand waits for a reviewer before it runs again** (`approval_requested` with `resume: true`, its calls in `output`):
  approved it runs, and its result's `uncertain_calls` names them; rejected, timed out or with no gate it fails as
  `not resumed: re-running it was rejected (<reason>)`, and the call does not repeat. Its events go on from the log's
  last `seq`, `crew_started` says `resumed: true`, and what its finished tasks spent counts against its budget.
- **The orchestrator keeps logs**: `agnosai_orchestrator_with_state_store`, `agnosai_orchestrator_resume_crew_err`, and
  `agnosai_orchestrator_recover`, which puts back each crew whose log ended as it ended and resumes each whose log did
  not. A log goes when its crew leaves the registry, forgotten, evicted or released; a crew cancelled while it waited
  for its turn, or with no thread to run on, ends its log so it is not resumed.
- **The snapshot**: `agnosai_orchestrator_crew_snapshot_a`, `agnosai_crew_runner_snapshot_a`, and
  `GET /api/v1/crews/{id}/snapshot`: the crew's status, each task's, and the `seq` of its last event, read in one step
  under the bus lock that every status move now goes through with its event, so a reader takes each task as it says
  and goes on from the first event after `seq`.
- **`StateStore` is a backend table** (`agnosai_state_store_backend`), the file store its first backend: the oracle's
  `save` and `load`, and `append`, `read_log`, `list` and `remove` for the log. Every verb refuses an unsafe crew id
  (ADR 008). The file backend writes `{dir}/{crew_id}.log`, `0600`, `O_CLOEXEC`.
- **The server**: `AGNOSAI_STATE_DIR` gives every crew a log there and recovers them at start-up, after claiming the
  directory with a lock on `<dir>/.owner`, held for the process's life, so a second server on it refuses to start.
- On the sender: `agnosai_event_sender_send_set`, `agnosai_event_sender_with_tap`, `agnosai_event_sender_with_seq`,
  `agnosai_event_sender_wanted` and `agnosai_event_sender_new_a`; on the event, `agnosai_crew_event_with_extra`.

### Changed

- `_agnosai_crew_emit_review_a` and `_emit_decided_a` became the payload builders `_agnosai_crew_review_data_a` and
  `_decided_data_a`, as the move that sends them is `_agnosai_crew_move_task`.
- A log line is rendered by the log's own JSON writer, byte-identical to `bayan_json_v_build`, which copies each run of
  plain bytes whole where bayan appends one byte a call: 4 KiB of prose 148 → 14 µs. Filed with bayan, and listed under
  *Waiting on another project*.

### Performance

- **The interleaved A/B against a 2.4.3 build on the same `lib/`:** four rounds of `orch`, `server`, `core`, `tools`,
  `manager` and `handoff` at a mean load of 3.78, median +0.1% across 181 rows, 145 of them within 5%. No crew without
  a log is slower: every `run_crew_*` row reads 2–6% faster, which is not claimed, as the 2.4.3 side's rounds carried
  the load's spikes (its slowest round of `run_crew_10_tasks_sequential` 699 µs against a median of 415).
- **What a log costs** (`benches/crew_log.bcyr`, new, a file of its own as roadmap 2.7.1 asks of crew rows), a four-task
  crew on the stub model, medians of three at a load near 5: **unlogged 199 µs; with a log whose store keeps nothing
  380 µs**, what the log costs the crew, every event built, numbered and rendered, about 6.5 KB of JSON; **with the file
  store 490 µs**, that and its writes and fsyncs, on a tmpfs, where an fsync is nearly free. On ext4 the six fsyncs a
  crew of four makes are most of it. A real crew's model calls take seconds.
- **`crew_snapshot_4_tasks` 1.4 µs**; **`crew_log_read_4_tasks` 277 µs**, a four-task crew's log read back and folded,
  once a resume.
- **The log's JSON writer**: 4 KiB of prose 148 µs through `bayan_json_v_build_a`, 14 µs through the log's own, which
  tests eight bytes at a time and copies each plain run whole. A crew's 2 KiB spec, short strings, built and rendered,
  gains less, 74.6 → 44.4 µs, as its cost is per value.
- Not claimed: `pubsub_subscribe_at_cap` +52.8% (108 → 165 ns), `tool_registry_has_50_*` ±13–22% and `message_to_json`
  +12.9%, code nothing here touched, in the same files and rounds.

## [2.4.3] — 2026-11-12

Hierarchical crews: a manager assigns its workers and writes the crew's answer, and authority only narrows
([ADR 035](docs/adr/035-a-manager-assigns-its-workers-and-writes-the-crews-answer.md)).

### ⚠ Behaviour changes

- **A hierarchical crew is managed**, where through 2.4.2 it warned and ran sequentially, as the Rust line did. Its
  manager assigns each task to its best worker, the workers run in order, and the manager writes the crew's answer
  in one more call, reported as one more result with `role: "manager"`. `crew_started`'s `task_count` counts it.
- **`POST /api/v1/crews` with `"process": "hierarchical"` must name its `manager`**, an `agent_key` of its agents,
  or it is a 400, where it was accepted with a random UUID as its manager. A `manager` on any other crew is a 400 too.
  **To migrate:** add `"manager": "<agent_key>"`.
- **A hierarchical crew whose manager names no agent of its own fails `invalid_manager`**, a new reason, where it ran.
  A crew built through 2.4.2 carries a UUID manager, which names none.
- **A worker holds at most its manager's tools**, and an agent the `delegate` tool starts at most its caller's, with
  at most the budget its caller's task has left. A tool withheld is recorded, not granted.

### Added

- **The manager by its key**: `agnosai_process_hierarchical(agent_key)`, and a crew's JSON carries the key.
  `agnosai_find_manager`, `agnosai_hierarchical_workers_a`, the roster a run ranks each task against and so the one
  `agnosai_explain_selection_a` explains a hierarchical run over.
- **The narrowing**: `agnosai_worker_within_a`, a worker on a copy holding only what its manager holds too, and
  `agnosai_tools_withheld_a`, `agnosai_log_withheld`. Each worker's result records `assigned_by` and the
  `withheld_tools` it lost; the manager's answer is handed every worker's (ADR 034) and offered no tool.
  `AGNOSAI_CREW_REASON_INVALID_MANAGER` and `agnosai_crew_unrunnable_reason`.
- **A tool call's caller**: `agnosai_tool_input_with_caller`, `agnosai_tool_input_agent` and
  `agnosai_tool_input_budget`, which the tool loop sets on every call, so a tool that hands work on can bound it.
  `agnosai_budget_tracker_tokens_left` and `agnosai_budget_tracker_cost_left_micro_usd`, the least any tracker of a
  chain has left.
- **On the wire**: the request's `manager`, and `assigned_by`, `withheld_tools` and `role` on each result of the
  response, when a result has them.

### Changed

- **The `delegate` tool bounds the crew it starts**: its agent holds only the tools its caller holds, its crew at most
  the tokens and cost its caller's task has left, and a task with nothing left is refused. Its answer names the tools
  withheld. ⚠ The budget is a ceiling taken when it delegates: the delegated crew outlives the call, so what it spends
  is not recorded against its caller.
- `_agnosai_crew_run_sequential`'s body is shared with the hierarchical run, one task at a time
  (`_agnosai_crew_run_one_a`), and a crew that could not run takes its reason from its error, where the orchestrator
  said `invalid_dag` for every such crew.

### Fixed

- **2.4.2's hand-off benchmark measured crews that failed.** `benches/handoff.bcyr` set no model catalog, as
  `orch.bcyr` does, so every task of its DAG chain failed at once (`no model catalog`), its dependents never ran, and
  no hand-off was made: the 211 → 203 µs 2.4.2 reported was that failure. It sets one now, and every crew row of
  `benches/handoff.bcyr` and `benches/manager.bcyr` exits unless its crew completed, so a crew that fails cannot be
  measured again. **The real cost**, against 2.4.1, medians of three interleaved: a DAG chain of four 721 → 729 µs, and
  a sequential chain of four, where no thread hides it, 238 → 254 µs (+6.7%), about 5 µs a hand-off, which is the
  render (`handoff_render_1_answer_short` 5.5 µs). 2.4.2's conclusion holds and its number did not. Its
  `run_crew_4_task_dag_chain` row in `bench-history.csv` is the failure's.

### Performance

- **The interleaved A/B against a 2.4.2 build on the same `lib/`:** four rounds of `orch`, `server`, `core`, `tools`
  and the new `manager` at a mean load of 4.06, median +1.1% across 177 rows, 152 of them within 5%.
- **What a manager costs** (`benches/manager.bcyr`, new, a file of its own as roadmap 2.7.1 asks of crew rows), against
  2.4.2, medians of three interleaved: **`run_crew_4_task_hierarchical` 181.0 → 241.5 µs (+33%)**, where 2.4.2 ran the
  crew sequentially: its manager's answer is a fifth call, handed four answers. The same crew run sequentially
  182.8 → 181.3 µs. `hierarchical_workers_3_of_4`, the narrowing alone, 1.1 µs.
- Not claimed: `route_dashboard_crews_global` +15.4% and `_arena` +13.5%, and `pattern_match_*` +7–14%, which reads
  code nothing here touched, in the same files and rounds; `pubsub_subscribe_at_cap` −31.7%.

## [2.4.2] — 2026-11-12

A dependent task is handed its dependencies' answers, as data
([ADR 034](docs/adr/034-a-dependent-task-is-handed-its-dependencies-answers.md)).

### ⚠ Behaviour changes

- **A task that names a dependency is handed that dependency's answer**, in a DAG and in a sequential crew, where
  through 2.4.1 it was handed nothing: the DAG ordered tasks and read none of their results, as the Rust line's did.
  Its request gains a user turn holding each answer, up to 32 KiB each, and a reply, after the context preamble. So a
  dependent task's request is longer, spends more of its budget, and misses a gateway cache keyed on the old one. A
  DAG that names dependencies only to order its tasks pays for them too. **To migrate:** nothing, unless a dependency
  was named only for its order; a parallel crew hands nothing.

### Added

- **The hand-off** (`src/handoff.cyr`, port-local). Each dependency a task names, once, in the order it names them,
  with its result's output: the answer, never the calls and results of its tool loop. A dependency with no completed
  answer is said to have none, and a failure's text is not handed over. In a DAG a task is handed every dependency; in
  a sequential crew, those listed before it that completed. A parallel crew hands nothing, as its tasks do not wait for
  their dependencies. `agnosai_handoff_render_a`, `agnosai_handoff_render`, `agnosai_handoff_ack_a`,
  `AGNOSAI_HANDOFF_MAX_BYTES`; `agnosai_task_with_handoff` and `agnosai_task_handoff`, which a run sets as a task
  starts and takes back as it ends, and which a task's JSON never carries.

### Security

- **An answer reaches the next task as data**, handled as a tool result is (ADR 029, rule 2), since a task that read a
  page may repeat it: inside `<user_input field="dependency_result">` after a line saying each answer is data, with
  `user_input` and `system_instructions` rewritten inside it and inside the dependency's id, and a finding of the
  injection scan said outside the markers and logged as a WARN that does not name the answer. Each answer is cut at
  32 KiB on a character boundary, saying how much was cut.

### Performance

- **The interleaved A/B against a 2.4.1 build on the same `lib/`:** four rounds of `orch`, `server`, `core` and
  `tools` at a mean load of 4.36, median −1.7% across 175 rows, 145 of them within 5%. The sequential crews, which
  now keep their results by task id, read −2.7% to −3.8%, and `task_to_json` and `task_from_json` +3.2%, inside their
  spread.
- **What a hand-off costs** (`benches/handoff.bcyr`, new): `handoff_render_1_answer_short` 5.5 µs, and
  `handoff_render_3_answers_4k` 1.5 ms, two thirds of it the injection scan (`prompt_scan_clean_4k` reads 347 µs per
  4 KiB, which the tool loop pays on every result too; roadmap 2.7.2). **A four-task DAG chain on the stub model:
  211 → 203 µs**, medians of four interleaved, so a crew pays nothing that can be told from noise. ⚠ **Corrected in
  2.4.3**: these crews' tasks failed for want of a model catalog, so no hand-off ran; the conclusion held.
- ⚠ **The chain is a file of its own** because run last in `orch.bcyr` it read 550 → 800 µs, and still 817 µs with
  the render row taken out: it measured where the heap stood after the rows before it (roadmap 2.7.1).
- Not claimed: `task_four_tool_calls_at_once` +19.1% and `_kept` +11.2%, as the 2.4.1 build read 163–411 µs across
  its four rounds (the rows 2.7.1 names), and `tool_registry_has_50_miss` −31.3%, bimodal since 2.3.8.

## [2.4.1] — 2026-11-12

Budgets, caps and crew concurrency are enforced: the limits agnosai carried since the Rust line, and read only one of
([ADR 033](docs/adr/033-budgets-caps-and-crew-concurrency-are-enforced.md)).

### ⚠ Behaviour changes

- **At most `max_concurrent_tasks` crews run at once**: the orchestrator budget's, or 10 when it sets none, as the Rust
  line's semaphore allowed. The rest wait, `pending`, in the order they came, whether run inline or submitted, and a
  crew's deadline starts when it runs. Through 2.4.0 the field was stored and read by nothing, so every crew ran at
  once. A cancel ends a crew's wait: it ends `cancelled` with no events, and its channel closes. ⚠ A queued
  `POST /api/v1/crews` holds its pool worker while it waits. **To migrate:** set `max_concurrent_tasks` to what the
  process should run at once.
- **A parallel crew is a sliding window**, not batches: the next task starts as soon as one ends, and a task awaiting
  its reviewer gives its slot back first. So a `task_started` can come between two `task_completed`, and a fast task
  ends before a slow one started ahead of it. Results stay in dispatch order.
- **Outbound https is at most 64 exchanges at once**, process-wide (`src/tls_permit.cyr`): past that, an exchange waits
  up to 10 s for another to end, then goes ahead without a permit, warned and counted. A burst of 100 handshakes failed
  36 of them in sigil's lane pool.
- **A crew can fail `reason: budget_exceeded`**, and an orchestrator with a tenant registry or a task cap refuses a crew
  before it registers, where every crew ran.

### Added

- **Budgets that subdivide: tenant, crew, task.** A `BudgetTracker` may sit under another, a task's under its crew's
  and a crew's under its tenant's; what one records, each above it records, and a check fails on the nearest that is
  spent, naming it: `crew token budget exceeded: 4300 used, 4290 limit`. Every model call is checked first and what it
  cost recorded after. A crew that is spent stops at its next loop head, as it does for its deadline, and keeps the
  results it has. A task's own limit fails that task only. `agnosai_budget_tracker_limits_a`, `_new_a`,
  `_set_limits`, `_parent`, `_scope`, `_reset`, `_breach`, `agnosai_budget_exceeded_message_a`,
  `agnosai_budget_exceeded_to_value_a`.
- **The orchestrator budget's `max_tokens` and `max_cost_usd` are each crew's**, as the Rust line's `BudgetTracker`
  read them for one running crew; nothing read them before. **`agnosai_crew_with_budget`** and
  **`agnosai_task_with_budget`** only tighten them; a crew spec's and a task's JSON carry `budget` when one is set.
  `agnosai_crew_runner_with_budget`, `agnosai_crew_runner_budget`, `agnosai_crew_runner_budget_exceeded`, and
  `agnosai_execute_task_budgeted_a`.
- **Tenants.** `agnosai_orchestrator_with_tenants(o, registry)` and `agnosai_crew_with_tenant(spec, tenant)`: a crew is
  refused for a tenant the registry does not hold, one that has spent its tokens or its cost, or one with
  `max_concurrent_crews` admitted already. A tenant's spending is one tracker across its crews.
  `agnosai_orchestrator_tenant_spent`, `agnosai_orchestrator_tenant_active`, `agnosai_orchestrator_reset_tenant`.
- **A cap on tasks per crew**, `agnosai_orchestrator_with_max_tasks`, none by default.
- **`agnosai_orchestrator_submit_crew_err`**, which says why it returned 0. A refused crew never registers, and is
  logged and audited as `crew_refused`, the only trace it leaves.
- **`agnosai_orchestrator_max_concurrent_crews`** and **`agnosai_orchestrator_crews_queued`**.
- **Per-crew tool limits**: `agnosai_crew_with_tool_limits`, each only tightening what `agnosai_tool_loop_set_limits`
  set; `agnosai_tool_loop_tighten` and `agnosai_tool_loop_max_steps`, `_max_calls`, `_result_bytes`,
  `_transcript_bytes`.
- **`budget` on `POST /api/v1/crews`**, on the crew and on each task: `{"max_tokens": N, "max_cost_usd": X}`, either
  key optional. A budget that cannot be read refuses the request.
- **`src/semaphore.cyr`**, a first-come-first-served counting semaphore, as the stdlib has none: a release hands its
  permit to the oldest waiter, and a waiter can give up at a deadline or a cancel without losing one;
  `agnosai_semaphore_wake_waiters` has a waiter look at its cancel at once, which `cancel_crew` calls.
  **`src/tls_permit.cyr`**, the 64 outbound TLS permits: `agnosai_tls_permit_take`, `_take_str`, `_give`,
  `agnosai_tls_permits_free`, `_taken`, `_went_without`.
- **`budget_exceeded`**, a reason a crew gives and its span's `error.type`.
- **Suites:** `tests/semaphore.tcyr`, `tests/tls_permit.tcyr`, and `tests/orch_caps.tcyr` (turns, first come first
  served, inline waits, the deadline from the run, crew, task, orchestrator and tenant budgets, a refusal holding `429`
  that is not retried, the task cap). `tests/orch_lifecycle.tcyr` gains the sliding window and the budget's ending.

### Fixed

- **A budget record no longer loses a concurrent one**: `record_tokens` and `record_cost` were a plain load and store,
  so of two racing, one could vanish. They are `atomic_fetch_add`. Nothing called them until now.

### Changed

- **A crew cancelled before its turn returns its cancelled state** from `agnosai_orchestrator_run_crew_err`, as one
  cancelled before its run always did, and is queued as ended. A cyclic one returned 0 through 2.4.0, as it reached
  its cycle first; it now ends at the queue, never reaching it.
- **A cancel reaches a crew waiting for its turn at once**: `agnosai_orchestrator_cancel_crew` wakes the queue.
- **ADR 032's batches are a sliding window**, and ADR 029's process-wide tool limits may be tightened per crew; each
  says so in a note. ADR 004's semaphore and `JoinSet` rows say what the port does now.

### Performance

- **The interleaved A/B against a 2.4.0 build on the same `lib/`:** four rounds of `orch`, `server`, `core`, `tools`
  and `llm` at a mean load of 3.16, median −0.2% across 192 rows, 164 of them within 5%.
- **The sliding window: `run_crew_10_tasks_parallel_4_traced` 687.4 → 608.1 µs (−11.5%)**, faster in all four
  rounds. Ten tasks four at a time waited at two batch barriers. The other parallel rows read 4–8% faster by median,
  in three rounds of four (the fourth was slow for every row of its run), and the sequential rows did not move
  (+0.6% to +2.2%).
- ⚠ **Not free: `orchestrator_new` 4.3 → 5.4 µs (+24.3%)**, every round: each orchestrator mints its crews'
  semaphore and its tenant map.
- **What a model call pays its budget:** `budget_check_and_record_3_levels` 43 ns, a check through task, crew and
  tenant and a record into all three. A crew's turn when one is free: `semaphore_acquire_release` 111 ns.
- **An https exchange's permit: `tls_permit_take_give_https` 1,450 → 142 ns (−90%)**, by `bench-history.sh`. A
  free permit is taken before the clock is read, a syscall it now pays only when it has to wait. Plain http takes
  none: `tls_permit_take_give_http` 29 ns.
- `tool_registry_has_50_miss` −27.1% is not claimed: it was bimodal at 2.3.8, and nothing on its path changed.

## [2.4.0] — 2026-11-12

The crew lifecycle is one state machine, written down and checked as an invariant: every event is numbered, every
event is a legal move, and a high-risk task's answer waits for a reviewer
([ADR 032](docs/adr/032-the-crew-lifecycle-is-one-state-machine.md)).

### ⚠ Behaviour changes

- **A `high`-risk task waits for a reviewer.** After the model answers, the task reads `awaiting_approval` and its crew
  rolls up to `awaiting_approval`, until `POST /api/v1/approvals` decides, the gate's five minutes pass, or the crew is
  cancelled or out of time. Only a reviewer approves. Anything else rejects: the task fails, and its output is
  replaced with `output withheld: approval rejected (<reason>)`, so it reaches neither the crew's results nor a
  dependent task. Through 2.3.8 the gate existed and nothing waited on it, so a high-risk answer was used unreviewed.
  ⚠ A `POST /api/v1/crews` holding such a task holds its connection while it waits. **To migrate:** decide through
  `agnosai_orchestrator_approval_gate(o)`, give the orchestrator a gate of your own with a shorter timeout
  (`agnosai_orchestrator_with_approval_gate`), or mark the task `medium` or `low`. An orchestrator given no gate refuses
  such a task rather than run it unreviewed.
- **A crew that cannot run ends `failed`, `reason: invalid_dag`**, and sends `crew_completed`, where it went back to
  `pending` and stayed there, so a subscriber waited on it for good. A submitted crew whose thread would not start
  ends `failed`, `reason: not_started`, where it stayed `pending`. `agnosai_orchestrator_run_crew_err` still returns 0
  and the error for a crew that could not run.
- **`task_completed` arrives in completion order** within a parallel or DAG batch, as the Rust line's did, where it came
  in dispatch order since 2.1.5. A crew's `results` stay in dispatch order.
- **A subscriber that attaches mid-run is told about the tasks after it**, where it heard nothing until
  `crew_completed`. The runner asks per task and per batch.

### Added

- **`seq` on every crew event**, from 1, assigned under the bus lock as the event goes out, so every subscriber sees one
  order and a gap is a lost event. On the wire after `event_type`, and as the SSE frame's `id:`.
  `agnosai_crew_event_seq`, `agnosai_event_sender_seq`.
- **`reason`** on a crew's state and its `crew_completed`, when it did not complete: `task_failed`, `timeout`,
  `cancelled`, `invalid_dag` or `not_started`. In `GET /api/v1/crews/{id}`, `POST /api/v1/crews` and the audit trail's
  `crew_finished`. `agnosai_crew_state_reason`, `agnosai_crew_state_with_reason`, `agnosai_crew_reason_from_wire`.
- **`risk` on `POST /api/v1/crews`'s tasks**: `low` (the default), `medium` or `high`, refused when it is anything else.
  The Rust line's request had no such field, so no crew the server ran could need a reviewer.
- **The `awaiting_approval` status**, for a task and for a crew (`AGNOSAI_STATUS_AWAITING_APPROVAL`,
  `AGNOSAI_CREW_AWAITING_APPROVAL`; `AwaitingApproval` on the dashboard).
- **Events:** `approval_requested` (the answer, its risk and agent), `approval_decided` (the decision and why:
  `reviewer`, `timeout`, `cancelled`, `deadline`, `capacity`, `no_gate`), `tool_call_started` and `tool_call_completed`
  (`ok`, `error` or `refused`).
- **The orchestrator's gate:** `agnosai_orchestrator_approval_gate`, `agnosai_orchestrator_with_approval_gate`,
  `agnosai_orchestrator_with_medium_approval`. The runner's: `agnosai_crew_runner_with_approval`,
  `agnosai_crew_runner_approval_gate`, `agnosai_crew_runner_awaiting`. The gate's: `agnosai_approval_wait_until`, which
  also ends on a cancel or a deadline and says why, and `agnosai_approval_request_to_value_a`.
- **`approval` and `approval_reason`** in a reviewed task's result metadata, and **`approval_decided`** in the audit
  trail.
- **`tests/orch_lifecycle.tcyr`:** every crew it runs, in every mode and every way of ending, approvals and tool calls
  included, is replayed through ADR 032's state machine, and refused for a `seq` gap, an illegal move, or an event after
  `crew_completed`.
- `agnosai_done_word_set_value` and `agnosai_done_word_wait_value`; `agnosai_task_result_with_status` and
  `agnosai_task_result_with_output`.

### Changed

- **The server decides through the orchestrator's gate.** `src/main.cyr` minted a second gate for the app state, as the
  Rust line did, so `POST /api/v1/approvals` decided for a gate no crew waited on.
- **The sequential runner hands a task the sender only when someone is subscribed**, so an unwatched bus builds no
  token, as a wave's workers already did not.
- **ADR 022's decisions 1 and 6** are amended by ADR 032, which says so in a note on ADR 022.

### Performance

- **The interleaved A/B against a 2.3.8 build on the same `lib/`:** four rounds of `orch`, `server`, `core` and `tools`
  at a mean load of 1.55, median +0.0% across 170 rows, 164 of them within 5%.
- ⚠ **Not free: `orchestrator_new` 3.2 → 4.3 µs (+33.5%)**, every round. An orchestrator mints its own approval gate
  now: a map, a vec and a mutex, once per orchestrator.
- **`task_four_tool_calls_at_once` and `_kept` read −38%** (243.5 → 150.5 µs and 252.2 → 156.4 µs), and are not
  claimed. Run alone, in a process of their own, both builds read about 250 µs, three runs each. They run last in
  `benches/orch.bcyr`, so what moved is what the rows before them leave behind, the problem roadmap 2.7.1 is for.
  `route_approvals_global` +10.1% has no change on its path either.

## [2.3.8] — 2026-11-12

A process or Python tool whose policy denies the network loses it, and one request reads as one trace from a crew to the
provider, through hoosh.

### ⚠ Behaviour changes

- **A process or Python tool has no network unless its config allows it.** A TCP connect or bind reads EACCES, and so does
  a UDP, raw or other non-TCP socket: an HTTP client, a package install and a DNS lookup all fail. Unix sockets stay. Through
  2.3.7 these tiers kept the server's network whatever the policy said. The manager's process tier follows the tool's
  policy, and `SandboxPolicy::process()` needs no network. **To migrate:** `agnosai_process_config_set_network(c, 1)` or
  `agnosai_python_sandbox_with_network(s, 1)` on that tool's config, or a policy with `needs_network`, which runs the tool
  in a container. ⚠ **A kernel before landlock ABI 4 (Linux 6.7) leaves the tool the network**, and the server warns once
  (ADR 031's 2.3.8 addendum).
- **A chat call sends `traceparent`** to the gateway, naming its `chat` span, when telemetry is on. hoosh 2.10.3 and later
  put their span under it. A gateway before 2.10.3 takes the parent-id as its own span id, so its span repeats the chat
  span's (ADR 023's 2.3.8 addendum). Measured end to end against hoosh 2.12.3: a crew posted to the server gave its
  workflow, agent and chat spans and hoosh's `inference` span in one trace, hoosh's under the chat span, where 2.3.7's
  left hoosh's span a root of its own.

### Added

- **`agnosai_process_config_network`, `agnosai_process_config_set_network`, `agnosai_python_sandbox_network` and
  `agnosai_python_sandbox_with_network`**: whether a tier's confined child keeps the network. 0 by default.
- **`agnosai_spawn_capture_confined_net_a`**: the confined spawn with the flag. The forms without it keep the network, as
  before.
- **`agnosai_confinement_denies_network`**: 1 where the kernel has landlock's network rights, so a denied child loses the
  network.

### Changed

- **A confinement holds two kavach policies**, with the network and without it, over the same landlock rules, and a work
  directory's pair is built together and kept. kavach applies the denied one, since 3.14.8, through landlock's TCP rights
  and a seccomp filter for the rest.
- **The default confinement warns once** on a kernel whose landlock has no network rights.
- **Dependencies:** none moved. Every pin was already on its latest tag, and so were libro and patra, which come through
  them. hoosh, which agnosai talks to and does not pin, is at 2.12.3.

### Fixed

- **A full `cyrius test` left four files in `/tmp` again**, as it did not since 2.3.5. 2.3.7's log-field checks in
  `tests/sandbox_oci.tcyr` and `tests/sandbox_wasm.tcyr` ran after each suite's cleanup: a stand-in runtime, a module
  under the suite's removed directory, and two staged copies of modules never freed. They run before it now, and free
  what they load. Only the suites changed.

### Security

- **A tool's command or Python cannot reach the network from the process and Python tiers**, where the kernel has landlock
  ABI 4: not a cloud metadata address, not a service on the server's loopback, not an exfiltration endpoint. It was the
  threat model's largest open row for those tiers.

### Performance

- **The interleaved A/B against a 2.3.7 build on the same `lib/`:** four rounds of `sandbox`, `llm`, `tools` and `orch` at a
  mean load of 2.35, median −0.1% across 143 rows, 140 of them within 5%. `tool_registry_has_50_miss` read +60.7% (92 to
  147 ns), and is bimodal on both sides: 2.3.7's four rounds read 91, 91, 92 and 236 ns. Its code is unchanged, and it
  moved −38.6%, +1.1% and +15.6% in the last three releases with no change to it either, so it is not claimed.
- ⚠ **Not free: a denied network costs a spawn about 57 µs.** `spawn_true_confined_no_network`, new, reads 1.297 ms
  against `spawn_true_confined`'s 1.240 ms in the same binary (+4.6%): the network filter and landlock's network rights,
  loaded in the child. `spawn_true_confined`, which keeps the network, read 1.218 → 1.240 ms (+1.8%), inside its
  rounds' spread. A Python tool call does not show it: `python_tool_call_confined` 36.24 ms with the network on 2.3.7 and
  36.03 ms without it on 2.3.8, and `python_tool_call_confined_network`, new, 35.92 ms.

## [2.3.7] — 2026-11-08

The Rust line's types have their JSON forms, in both directions, and its log events have their fields. Every form is built in
the caller's allocator, with a bare form beside it.

### ⚠ Behaviour changes

- **A failed remote-registry download says why:** `download failed: timed out`, `: could not connect`, `: TLS handshake
  failed`, `: host did not resolve` or `: bad HTTP response`. It read `download failed` alone, where the Rust line had the
  transport's error. A caller matching the exact text should match the prefix. The transport a test injects into
  `agnosai_fetch_package_via` takes one more argument, `out_kind`.
- **A task's result metadata has `latency_ms`:** how long the model call that produced the answer took, measured here, as
  `tokens` are that call's.

### Added

- **`src/log_fields.cyr`:** several `key=value` fields on one log event, in the caller's stack buffer, with no allocation.
  A field that does not fit is left out whole, and control bytes read as `?`, so what came from a request cannot write a line
  of its own.
- **JSON writers**, each with an `_a` form: `agnosai_node_info_to_value`, `agnosai_cluster_info_to_value`,
  `agnosai_device_link_to_value`, `agnosai_node_topology_to_value`, `agnosai_relay_message_to_value`,
  `agnosai_retry_config_to_value`, `agnosai_tool_input_to_value`, `agnosai_wasm_pkg_to_value`,
  `agnosai_wasm_tool_manifest_to_value` and `agnosai_kavach_result_to_value`. An enum writes its variant name, a `Duration`
  writes `{"secs":N,"nanos":N}`, and a timestamp is RFC 3339.
- **JSON parsers:** `agnosai_task_profile_from_value`, `agnosai_budget_exceeded_from_value`, `agnosai_cached_plan_from_value`,
  `agnosai_tool_schema_from_value`, `agnosai_param_schema_from_value` and `agnosai_tool_output_from_value`, each refusing
  what the type could not have written: a missing required field, a task id that is not one, a negative count, a variant
  nothing spells. A manifest's parameters now go through the same parser.
- **`agnosai_inference_response_latency_ms`** and its setter.

### Changed

- **Log events carry the fields the Rust line's did.** The fleet: federation's nine, the relay's three, discovery's two, the crew
  cost estimate, and the cgroup limits. The WASM sandbox (created, loading, executing, finished, stopped at its deadline), a
  skipped WASM package's reason, the kavach bridge, the exit code of a process or container, MCP's `success` and
  `duration_ms`, and an A2A rejection's id prefix and `metadata_bytes`. A relay gap or duplicate is a log line as well as a
  counter now. Two of the Rust line's fleet events are not here: they belonged to `select_cheapest_model`, which ADR 030 gave
  to the gateway. `wasm_tool.rs` logged nothing, so there was nothing to bring.
- **RFC 3339 in an allocator:** `_agnosai_msg_fmt_rfc3339_a` writes a timestamp with no global allocation, where `iso8601` and
  `epoch_to_date` took two blocks, and `agnosai_message_to_value_a` uses it.

### Performance

- **The interleaved A/B against a 2.3.6 build on the same `lib/`:** four rounds of `tools`, `orch`, `server` and `fleet` at a mean
  load of 2.5, median +0.1% across 167 rows, 165 of them within 5%. `tool_registry_has_50_miss` read +15.6% (90 to 104 ns)
  and `is_safe_url_octal_host` −5.7%. The first moved by −38.6% and +1.1% in 2.3.6's two runs with no change to it, so that
  is where it sits in the binary, and neither is claimed.
- ⚠ **Not free:** `agnosai_relay_receive` takes 1.76 µs where it took 1.67 (+4.8%, four runs of 2 million receives, at the
  default log level). The sender's last sequence is read before the receive, which is what lets a gap be logged.

## [2.3.6] — 2026-11-08

A load test keeps one connection per simulated user, so a latency measures the target and not a handshake, and a target
that accepts and never answers no longer holds a call for good. A tool holds no capabilities, even under a root server,
with kavach 3.14.9. The URL check moved off the global heap, and the tool list and a task's keys come out in order.

### ⚠ Behaviour changes

- **A load test's numbers move.** Each simulated user now keeps one connection, so a latency no longer contains a TCP and
  TLS handshake per request. Compare a run on 2.3.6 with another on 2.3.6, not with an earlier one. A server that closes
  after each answer still gets a new connection per request.
- **A process or Python tool holds no capabilities under a root server**, and its bounding set is empty, so an exec cannot
  take one back (kavach 3.14.8, `AGNOSAI_SPAWN_CAPS_NONE`). Through 2.3.5 it kept root's.
- **A root server with `CAP_SETPCAP` dropped runs no process or Python tool**: `failed to confine <program>: cannot bound
  capabilities`. **To migrate:** keep `CAP_SETPCAP`, or run the server as a user. The image runs as uid 10001 and is
  unaffected, and so is any non-root server.
- **`GET /api/v1/tools`, MCP `tools/list`, and the keys of a task's `metadata` and `context`, a crew's `metadata` and a
  tool's parameters are in byte order.** They were in a random order per process, so nothing could have relied on it.
- **A WASM tool whose stdout is binary can be refused** with `kavach exec failed`. kavach 3.14.9 scans all of stdout, where
  it stopped at the first NUL, so bytes that read as a secret are quarantined. A tool's contract is JSON on stdout, so a
  tool keeping to it is unaffected.

### Added

- **`src/done_word.cyr`**: `agnosai_done_word_set` and `agnosai_done_word_wait`, what the owner of a detached thread has in
  place of `thread_join`. A crew's wave and a turn's tool calls had a copy each, and the load tester would have been
  the third.
- **The guard's allocator forms**: `agnosai_is_safe_url_a`, `agnosai_url_is_admissible_a`, `agnosai_url_host_a`,
  `agnosai_is_private_host_a`, `agnosai_is_metadata_host_a`. The bare forms are unchanged.
- **`agnosai_lt_worker_release`**, and **`benches/load_test.bcyr`**: a request on a kept connection and on a new one, on a
  loopback server.

### Changed

- **`load_testing`** gives each user one connection through sandhi's pool, and retries once on a new connection when a
  reused one dies, since a server may close one without warning. A timeout is not retried, and a failure on a new
  connection is not either. Each worker holds a third arena, for its connection (see `agnosai_lt_http_executor`).
- **`load_testing`'s threads are detached**, and the run waits on a done word. A run leaves nothing per user, where it
  left 4,120 B.
- **The URL check runs in the caller's allocator**, once per call and once per redirect hop. A check left 136 B on the
  global heap for a refusal, and more for a pass, and leaves none.
- **Dependencies:** kavach 3.14.7 → 3.14.9. Every other dependency was already on its latest tag.

### Fixed

- **A target that accepted a connection and never answered held the call for good.** `load_testing`, the security audit,
  the remote tool registry and the agnos tools set only sandhi's total deadline, and sandhi checks that between reads, so
  it could not end a read already blocked. A model could start one, and a crew waits on its tools. They now set a read and
  write limit beside it, as the hoosh and OTLP clients did. Measured: a 150 ms budget was still blocked at 300 s, and now
  returns a timeout on time. Filed with sandhi.
- **`tests/sandbox_wasm.tcyr` raced two limits.** Its spinning guests had the default 1e9 fuel, which lasts 476 ms on the
  development box and under 300 ms on a GitHub runner, so a 300 ms deadline read as exhausted fuel there. The guests whose
  test is the deadline now have more fuel than a deadline can burn. No code outside the suite changed.
- **`load_testing`'s real HTTP path asserted nothing about its answer.** It now runs against a loopback server that keeps
  its connections: what status was counted, how many connections were opened, and what a 404, a chunked body, a close with
  and without warning, a timeout and a silent target each count as.

### Performance

- **A kept connection, new rows in `benches/load_test.bcyr`:** `load_test_request_kept` 37.4 µs against
  `load_test_request_new_connection` 127.5 µs (−71%), on loopback with no TLS, where a handshake is at its cheapest.
- `tool_registry_list_50`: 12.83 → 12.37 µs (−3.6%), `tool_registry_list_500`: 125.9 → 122.8 µs (−2.5%), and now in name
  order. A sort per list cost +83% and +139%, so the registry keeps the order and rebuilds it when the set changes.
- **The interleaved A/B against a 2.3.5 build on the same `lib/`:** five rounds of `tools`, `orch` and `server` at a mean load
  of 1.5, median −0.2% across 151 rows, then four rounds of `tools` once the list was fixed, at 2.4, median +0.5% across 21.
- A load test leaves 0 B per user, from 4,120 B. A URL check leaves 0 B, from 136 B for a refusal and more for a pass.
- ⚠ **Not free:** a request on a kept connection leaves 568 B on the global heap, against 312 B for a new one in the same
  measurement, because sandhi's pool builds its route key there for each take and put. Filed with sandhi.

## [2.3.5] — 2026-11-08

A spawned tool is answered when it finishes, a WASM module is checked when it is loaded, and a staged module goes with its
tool. The spawner waited in a 5 ms sleep and now waits in `ppoll`, so `/bin/true` takes about 0.5 ms through it where it
took 10.3. A module with no `_start` loaded, ran and exited 0 on every call, and now fails to load, as does one wasmtime
cannot compile. Removing or replacing a WASM tool unlinked nothing, and now frees its module once no run holds it. The
suites take their scratch paths from `$TMPDIR`, one set per run, and leave none behind.

### ⚠ Behaviour changes

- **A WASM module that is not a WASI command fails to load**: `invalid WASM module: no \`_start\` function export, so
  wasmtime would run nothing and exit 0`. So does a module whose sections do not fit it, and, where wasmtime is installed,
  one it cannot compile, with `invalid WASM module: wasmtime refused it: <wasmtime's words>`. A bare eight-byte header
  loaded through 2.3.4. **To migrate:** export `_start`, as every WASI command and the tool SDK's modules do.
- **A WASM module is staged under `$TMPDIR`** when it names a directory, else `/tmp`, as before.
- **Removing a WASM tool, or registering another under its name, frees its staged module**, once its last run ends. A
  run that starts after that is refused with `WASM module was freed: its tool was removed`. A library consumer holding
  the tool past its removal holds a tool that will not run.

### Added

- **tools/native:** `agnosai_tool_with_release`, `agnosai_tool_hold`, `agnosai_tool_drop` and `agnosai_tool_holds`: a
  registry holds a tool while it is registered, and the last to let it go runs its release.
- **sandbox/wasm:** `agnosai_wasm_stage_dir` and `agnosai_wasm_module_freed`.
- **`tests/test_tmp.cyr`**: scratch paths a suite owns, `$TMPDIR/agnosai-<tag>.<pid>`, removed by `_tt_cleanup()`
  without following a link.

### Changed

- **The spawner's drain loop waits in `ppoll(2)`** on the pipes still open, with the deadline as its timeout, capped at a
  second. It slept 5 ms on every turn that moved nothing, the last one included, after both pipes had closed. agnos and
  Windows, with no `ppoll`, keep the sleep.
- **`agnosai_wasm_load_module` walks the sections, requires an `_start` function, and runs `wasmtime compile` on the
  staged file**, under the process tier's confinement, as it parses bytes a caller sent. About 4 ms a load. ⚠ With
  `-C cache=n` (`agnosai_wasm_check_argv`): wasmtime otherwise creates `$HOME/.cache/wasmtime` first, which the confinement
  does not give, and the CI replica, running as a fresh user, refused every module that way.
- **`agnosai_wasm_module_free` is safe from any thread and while a run holds the module**: the file goes when the last of
  the two is done, once. A WASM tool frees its module through its release.
- **A registry holds what it registers**: `register` holds the new tool and lets a replaced one go, and `remove` lets
  the removed one go, each outside its lock.
- **Nine suites** take their scratch paths from `tests/test_tmp.cyr` and remove them: `server_routes_sse`, `sandbox_oci`,
  `sandbox_manager`, `orch_durable_state`, `definitions_packaging`, `definitions_loader`, `sandbox_wasm`, `orch_ipc` and
  `tools_wasm`. `orch_ipc`'s socket stays in `/tmp`, as a socket path is at most 108 bytes and `TMPDIR` can be longer.
- **Roadmap.** 2.3.5 shipped and leaves it. 2.3.4's CHANGELOG entry gains the `/proc/self` line its *Verified* note
  already pointed at, and the threat model says it too.

### Fixed

- **A spawned tool waited out the sleep.** `/bin/true` took 10.3 ms through the spawner and a Python tool call 41 ms,
  most of it two 5 ms sleeps. Now 0.51 and 35.1 ms (*Performance*).
- **A WASM module with no `_start` "succeeded".** wasmtime runs nothing for one and exits 0, measured with wasmtime
  50.0.1, so a tool built on it answered every call with empty output and no error.
- **A malformed WASM module failed only at execute.** The oracle's `Module::new` refused it at load, and so does this now.
- **`DELETE /api/v1/tools/{name}` and every re-register left the staged module for the life of the host.**
  `agnosai_wasm_module_free` had no caller outside the suites. On the development box 305 had built up in `/tmp`.
- **Nine suites wrote to fixed `/tmp/agnosai-*` paths** and left 314 files there between them, so two runs at once shared
  each other's files and `TMPDIR` was ignored. A run of all nine now leaves none.
- **`sandbox_oci`'s re-executed copy** made a script of its own and never removed it.

### Performance

Interleaved A/B against a 2.3.4 build with the same `lib/`, four rounds of `sandbox` and `tools` at a mean load of 3.3:
**median +0.0% across 25 rows**, 19 within ±5%.

| Row | 2.3.4 | 2.3.5 | |
|---|---|---|---|
| `spawn_true_unconfined` | 10.26 ms | 0.51 ms | −95.1% |
| `spawn_true_confined` | 10.27 ms | 1.12 ms | −89.1% |
| `python_tool_call_unconfined` | 42.42 ms | 35.08 ms | −17.3% |
| `python_tool_call_confined` | 44.20 ms | 35.94 ms | −18.7% |

- **Confinement's own cost shows now**, about 0.6 ms a spawn: the 14 landlock paths opened in the child and the filter
  loaded. The 5 ms sleep hid it.
- **`tool_registry_register`: 661 → 773 ns, +16.9%**, in a second `tools` A/B, four rounds at a load of 3.6: the hold, the
  lookup of a tool being replaced and its drop. It runs once for each registration. The first run also read
  `tool_registry_has_50_miss` +25.1%, on a path this release does not touch, and the second read it −1.1%, so it is not
  claimed.
- **A WASM load costs a `wasmtime compile`**, about 4 ms, where wasmtime is installed. No row times a load.

`bench-history.csv` has 245 rows at 2.3.5, one sweep at a load of 1.8–2.3: median +3.6% against 2.3.4's rows, which ran at
0.3–0.9, 164 of 245 within ±5%, not claimed. Its spawn rows agree with the A/B: 0.51 and 1.13 ms.

### Tests

- `sandbox_spawn` +9: the fastest of ten `/bin/true` spawns under 4 ms; 1 MiB out and in, data the child writes or reads
  after the loop is already waiting, and a 300 ms deadline, each bounded under what a wait missing that wake costs.
- `sandbox_wasm` +23: each refusal at load and its reason, wasmtime's verdict and the cache flag it runs with, staging in
  the stage directory, a free
  that unlinks once, a freed module refused, and a free 400 ms into a run that holds the file keeping it until the run
  ends. `tools_wasm` +9: a tool in two registries kept by the second, replaced, re-registered over itself, and removed.
  `tools_native` +8: a release runs once, when the last holder lets go, and with the tool's ctx.
- **22 mutants**, each a new check reverted, run against `sandbox_spawn`, `sandbox_wasm` and `tools_wasm` with `TMPDIR`
  set: all 22 fail a named assertion. The first run found five spawner mutants surviving bounds that were too loose, and
  one redundant guard, which is gone.

### Verified

- **106 suites, 11,347 assertions, 0 failed** under `CYRIUS_DCE=1` with wasmtime 50.0.1, counted from each suite's
  printed line as well as its exit code. 2.3.4's tree read 11,298. Coverage 99%, 1,853 of 1,864 functions, the same 11
  unreferenced. **A full `cyrius test` leaves nothing in `/tmp`**, compared before and after.
- `check-symbols.sh`, `check-clean.sh` (fmt, lint, doc, vet, deny, `deps --verify`, the lib snapshot, log lengths, dist),
  fmt and lint on every test, bench and fuzz file, the build, the aarch64 build, the example, fuzz 4/4,
  `distlib --all --check` and `cyrius bench`.
- **The `ubuntu:26.04` CI replica**, every `ci.yml` step from a clean clone with this tree laid over it, new files
  included, wasmtime 47.0.3, all 8 pins resolved from GitHub: 106 suites, 11,201 assertions, 0 failed. Its first run refused
  every WASM module, for the cache directory under *Changed*. `sandbox_wasm` and `tools_wasm` also pass here with a `$HOME`
  that has no wasmtime cache.
- The binary answers `/ready` with `"version":"2.3.5"` and exits 0 on SIGTERM.

## [2.3.4] — 2026-11-08

Process and Python tools run confined. Each child applies kavach's confinement before it execs: NO_NEW_PRIVS, kavach's
seccomp filter, and landlock rules that give it the system's own trees to read and run, `/tmp` and its work directory to
write, and nothing else. agnosai keeps its own spawner around that, so argv, stdin, the environment, the deadline and the
captured streams are what they were ([ADR 031](docs/adr/031-confine-the-process-and-python-tiers-in-agnosais-spawner.md)).
Since 2.3.0 a model can reach these tiers, and through 2.3.3 a tool there ran with the server's authority. The OCI tier's
containers drop every capability, and the image runs as an unprivileged user. A process or Python tool call in the
call's arena now keeps nothing on the global heap.

### ⚠ Behaviour changes

- **A process or Python tool that reads or writes outside its rules gets EACCES.** Read and execute: `/usr`, `/bin`,
  `/sbin`, `/lib`, `/lib32`, `/lib64`, `/libx32`, `/etc`, `/run/systemd/resolve`, `/proc/self`, `/dev/urandom`,
  `/dev/random`, `/dev/zero`. Read and write: `/tmp`, `/dev/null`, `/dev/shm`, the call's work directory. That leaves out
  `$HOME` and `~/.local`'s site-packages, `/var`, `/opt`, `/srv` and another process's `/proc`. `/proc/self` is the
  confined process's own, so a process the tool starts cannot read its own `/proc` (added after the release: the
  *Verified* note below named this line before it was here). **To migrate:** give a tree
  to every tool with `AGNOSAI_SANDBOX_READ_PATHS` or `AGNOSAI_SANDBOX_WRITE_PATHS` (`:`-separated, read at start-up), to
  one tool with `agnosai_confinement_with_path`, or run an operator's own command unconfined with
  `agnosai_process_config_set_confinement(c, 0)` or `agnosai_python_sandbox_with_confinement(s, 0)`.
- **A setuid or file-capability binary no longer raises a tool's privileges** (NO_NEW_PRIVS), and `mount`, `unshare`,
  `setns`, `ptrace`, `bpf`, `kexec_load` and the rest of kavach's list are refused.
- **A program that resolves to nothing executable fails before any fork**, pinned by descriptor as kavach pins its own.
  The message is the one it was: `failed to spawn <program>`.
- **A confinement step that refuses fails the call**, with `failed to confine <program>: cannot apply landlock` (or the
  step kavach names). A host where kavach cannot build its seccomp filter refuses every process and Python tool.
- **An OCI tool's container gets `--cap-drop=ALL`, `--security-opt=no-new-privileges` and `--pids-limit 256`**, after
  `--memory`. A tool that needed a capability inside its container, or more than 256 processes, stops working.
- **The image runs as `agnosai`, uid 10001**, not root. It listens on 8080 and writes only `/tmp`, so it needs nothing
  root-only, and a root server would give every process and Python tool root's capabilities (*Security*).

### Added

- **sandbox/spawn:** `agnosai_spawn_capture_confined` and `agnosai_spawn_capture_confined_a`, the spawn with a
  confinement, and `agnosai_spawn_confine_failure`, the step that refused. `agnosai_confinement_default`,
  `agnosai_confinement_new`, `agnosai_confinement_allow`, `agnosai_confinement_with_path`, `agnosai_confinement_resolve`,
  `agnosai_confinement_landlock_abi`, `agnosai_confinement_rule_count`, and `AGNOSAI_CONFINEMENT_DEFAULT`.
  `AGNOSAI_SPAWN_FAIL_CONFINE` and `AGNOSAI_SPAWN_FAIL_CONFINE_FDS`.
- **sandbox/process:** `agnosai_process_config_confinement`, `agnosai_process_config_set_confinement`,
  `agnosai_process_execute_argv_a` and `agnosai_process_result_new_a`.
- **sandbox/python:** `agnosai_python_sandbox_confinement`, `agnosai_python_sandbox_with_confinement`,
  `agnosai_python_execute_script_a`, `agnosai_python_execute_tool_a`, `agnosai_python_bridge_input_a` and
  `agnosai_python_result_new_a`.
- **tools:** `agnosai_python_tool_output_of_a`, `agnosai_wasm_tool_output_of_a` and `agnosai_wasm_tool_input_payload_a`.
- **The binary** reads `AGNOSAI_SANDBOX_READ_PATHS` and `AGNOSAI_SANDBOX_WRITE_PATHS`.
- **`tests/sandbox_confine.tcyr`**, 87 assertions, each measured from inside the child, and **`benches/sandbox.bcyr`**,
  four rows: `spawn_true_unconfined`, `spawn_true_confined`, `python_tool_call_unconfined` and
  `python_tool_call_confined`.
- **ADR 031.**

### Changed

- **The process and Python tiers are confined by default** (`agnosai_process_config_default`, so the manager's, and
  `agnosai_python_sandbox_new`). kavach's `sandbox_exec` was the door the roadmap named, and it is not used: measured on
  kavach 3.14.7, it refuses `python3`, `sh` and every other interpreter by name without a rootfs, and it shares each
  run's stderr between threads (*Fixed* has the numbers). The child calls `confine_child_caps` itself, and reports
  through agnosai's own pipe. It writes a marker word once confined, so a program exiting 124 is not read as kavach's
  landlock step, which exits 124 too.
- **The Python and WASM tools build in the call's allocator** (`agnosai_tool_input_alloc`), as 2.3.2's built-ins do.
- **The sanitized environment and the Python bridge script are built once and shared.** Each was rebuilt on the global
  heap on every spawn.
- **The policy agnosai's confinement builds says the network is on**, which is what it applies. kavach's
  `policy_basic()` says off, which nothing enforces without a namespace, and a kavach that began enforcing it would cut
  every tool off in a patch release.
- **Roadmap.** 2.3.4 shipped, and confinement leaves it. 2.3.5 also takes the spawner's 5 ms idle tick, which is most of
  a spawned tool's latency. *Waiting on another project* gains three kavach rows: concurrent runs' stderr, network rules
  without a namespace, and a root child's capabilities. The threat model, README and API reference say what a confined
  tool can reach.

### Fixed

- **A process or Python tool ran with the server's authority.** Measured from inside the child on this release: a read
  of a file in the server's tree and of `/proc/1/environ` is EACCES, a write outside `/tmp` and the work directory is
  EACCES, `NoNewPrivs` is 1, `Seccomp` is 2, and `unshare` is killed.
- **A process call kept 13,992 B on the global heap, and a Python tool call 11,032 B**, for good. In the call's arena
  both now keep 0 B. A bare process call keeps 368 B. The 4 KiB read buffer is on the stack, a chunk is appended with no
  Str made for it, and a bare name's `PATH` search compares `PATH=` in place, where it made a 16-byte Str for each
  environment entry it passed.

### Security

- **The threat model's largest gap is closed for the process and Python tiers** (ADR 031): landlock, kavach's seccomp
  filter and NO_NEW_PRIVS, with the binary pinned by descriptor, which also narrows its time-of-check entry. ⚠ Still
  open, and stated in the threat model: the network is not isolated on these tiers; a root server's tools keep root's
  capabilities (the image no longer runs as root); a kernel with no landlock runs them with no filesystem rules, and
  agnosai warns once.
- **kavach shares a run's stderr between threads.** Measured with kavach's API alone: two threads, 100 runs each, and
  116, 125 and 100 of the 200 read the other's stderr, or both spliced. agnosai's WASM tier goes through it and reads
  stderr to call a module refused for its store limits, so a concurrent call can be misclassified. It returns no stderr
  to a caller. Filed with kavach (`docs/development/issues/2026-11-07-agnosai-concurrent-runs-read-each-others-stderr.md`).

### Performance

**Confinement costs nothing measurable.** `benches/sandbox.bcyr`, one run: `spawn_true_unconfined` 10.310 ms and
`spawn_true_confined` 10.320 ms, `python_tool_call_unconfined` 41.27 ms and `python_tool_call_confined` 41.24 ms. Both
pairs are the drain loop's 5 ms idle tick, twice, which roadmap 2.3.5 replaces with `poll(2)`. The rows are new, so
there is nothing earlier to compare them with. No row in the other ten files runs code this release changed, and
`bench-history.csv` has 245 rows at 2.3.4, one sweep at a load of 0.3–0.9: median −1.2% against 2.3.3's rows, 188 of 241
within ±5%, not claimed.

### Tests

- **`tests/sandbox_confine.tcyr`, 87 assertions.** The rules from inside the child, a work directory written and the
  next call unable to read it, the marker against a program's own 124, a refusing step named, a binary outside the
  rules refused at the exec, the deadline on a confined child, a path given at start-up and one given to one
  confinement, both tiers confined by default and unconfined on 0, the manager confined, Python confined, 100 calls on
  four threads with no result crossing, a call in an arena keeping 0 B, and each new allocator form building what the
  bare one builds, in the arena it was given.
- `sandbox_oci` +6 for the run line's hardening, `tools_wasm` +7 for the WASM tool's allocator forms.
- **26 mutants**, each a new check reverted, run against `sandbox_confine`, `sandbox_spawn` and `sandbox_oci`: all 26
  fail a named assertion.

### Verified

- **106 suites, 11,298 assertions, 0 failed** under `CYRIUS_DCE=1` with wasmtime 50.0.1, counted from each suite's
  printed line as well as its exit code. 2.3.3's tree read 11,199. Coverage 99%, 1,846 of 1,857 functions, the same 11
  unreferenced.
- `check-symbols.sh`, `check-clean.sh` (fmt, lint, doc, vet, deny, `deps --verify`, the lib snapshot, log lengths,
  dist), fmt and lint on every test, bench and fuzz file, the build, the aarch64 build, the example, fuzz 4/4,
  `distlib --all --check` and `cyrius bench`.
- **The `ubuntu:26.04` CI replica**, every `ci.yml` step from a clean clone with this tree laid over it, new files
  included, wasmtime 47.0.3, all 8 pins resolved from GitHub, inside docker's default seccomp profile: 106 suites, 11,152
  assertions, 0 failed. Its first run failed four `sandbox_confine` checks, on Ubuntu's dash, which forks a lone command
  that bash execs: that is the `/proc/self` limit in *Behaviour changes*, and the suite now pins it.
- **The image** builds, answers `/ready` and runs as `uid=10001(agnosai)`. The binary answers `/ready` with
  `"version":"2.3.4"`, exits 0 on SIGTERM, and logs a path in `AGNOSAI_SANDBOX_READ_PATHS` as allowed or, where the host
  has none, skipped.
- **docker took the OCI tier's run line**: `CapEff` 0, `NoNewPrivs` 1 and `pids.max` 256 inside the container.

## [2.3.3] — 2026-11-08

A model is chosen by what hoosh says it is. hoosh 2.10.2's catalog says each model's tier, what it is for, and whether it
takes tools, and agnosai now reads all three ([ADR 030](docs/adr/030-a-model-comes-from-the-gateways-catalog.md)'s
addendum). An agent with tools is never given a model the gateway says takes none, and an embedder is never sent to
chat. On 2.3.2 a `complexity: high` agent with tools on an OpenAI route got `gpt-6-astra`, which takes no tools on Chat
Completions, and a box of local models with `bge-m3` listed first sent every task to it. kavach moves to 3.14.7, which
gives back the 1 MiB each WASM call kept.

### Added

- **model_catalog:** `agnosai_model_catalog_pick_for(c, tier, tools)` and `agnosai_model_for_tier_tools_a(a, client, tier,
  tools, out_model)`, which choose for a task that sends tools when `tools` is 1. The bare `agnosai_model_catalog_pick` and
  `agnosai_model_for_tier_a` choose for a task with none, as before. An entry's `agnosai_model_entry_hoosh_tier`, `_kind`,
  `_tools` and `_chat`, with `AGNOSAI_HOOSH_TIER_*` (hoosh's four words, and undeclared) and `AGNOSAI_MODEL_KIND_*`.
- Two benchmark rows: `model_catalog_parse_200_tiered`, hoosh 2.10.2's shape of the 200-model list, and
  `model_for_tier_premium_tools`.

### Changed

- **Selection reads hoosh's `tier`.** Where any model on the ladder has one, the tier decides and the first listed in it
  wins. Fast takes `economy`, Capable `standard`, and Premium `premium` and then `reasoning`. A tier with nothing in it takes
  the nearest tier below it, then the nearest above. A model with no tier is left out while any model has one, and the price
  rule of 2.3.1 runs only when none does, which is every gateway older than hoosh 2.10.2. On hoosh's Claude lineup the answers
  are the ones 2.3.1 gave: Fast `claude-haiku-5-5`, Capable `claude-sonnet-5-5`, Premium `claude-fable-5-1`.
- **`kind` says what is a chat model**, and outranks the twelve words. `chat` is chat even when the id holds one of them
  (`gpt-4o-audio-preview`), and any other word is not. The words are read only for an entry with no `kind`, which on hoosh
  2.10.2 hoosh has already run through the same words.
- **A task whose request carries tools is chosen for under the tools rule.** A task carries tools when its crew has a tool
  loop and its agent names a tool. Such a task is never given a model with `tools: false`, and a model nobody spoke for may
  take them. Its ladder is the paid models it can send, so a local model that takes tools serves where every paid one says
  `false`. A refused id is re-selected under the same rule. The agent's `llm_model` and the `AGNOSAI_MODEL_*` overrides are
  sent as written, unchecked.
- **A list with chat models and none that takes tools** fails such a task before any request, with
  `no model catalog: hoosh lists no chat model that takes tools; name a model on the agent, or set AGNOSAI_MODEL_CAPABLE`.
  The list is read again at most once a minute in this case, as only hoosh changing it helps. A gateway that is down, or
  that lists no chat model at all, is still asked again at once.
- **The `model catalog read` line** also says what a task with tools gets, where that is something else:
  `capable+tools=gpt-6-sol premium+tools=gpt-5.6-sol`, or `none`.
- **kavach 3.14.6 → 3.14.7.** ⚠ **A crew profile's `sandbox_strength` for the process policy reads 55, not 60.** kavach's
  `score_backend` stopped crediting the process backend +5 for `network_enabled = 0`, which its path applies only with a
  rootfs or `config_require_namespaces`, and agnosai's process tier sets neither. Native (10), WASM (75) and container (60)
  are unchanged. kavach's other changes reach agnosai only through WASM, below.
- **Roadmap.** Confinement of the process, Python and OCI tools leaves *Waiting on another project*, as kavach shipped its
  fix, and is 2.3.4, the threat model's largest gap. So WASM tools move to 2.3.5, network tools to 2.3.6, and JSON forms and
  log fields to 2.3.7. The roadmap's lookup table says so, for text written before this release, 2.3.2's entry below
  included. *Require hoosh 2.10.2 or newer?* now lists the twelve words among what it would retire.

### Fixed

- **An agent with tools was sent a model that takes none**, and got the provider's 400, which no re-selection answers. The
  catalog had no tools bit to read, and ADR 030 listed this as its sharpest known wrong answer. hoosh 2.10.2 added the bit, and
  selection now reads it.
- **An embedder listed first was every tier on a box of local models.** `bge-m3` holds none of the twelve words, and was
  free and first. `kind: embedding` keeps it off every tier.
- **An Anthropic route limited to Haiku made Premium a Haiku**, as only Anthropic declared reasoning. hoosh's tier decides
  now, so beside an OpenAI route Premium is OpenAI's first `premium` model.
- **CONTRIBUTING's check that every unit compiles failed on every benchmark.** It ran `cyrius build` on `benches/*.bcyr`,
  which does not add the bench library and reports `bench_new` undefined on all eleven. It builds tests and fuzz targets,
  and leaves the benchmarks to `cyrius bench`, which exits 1 on a compile error.
- **A WASM call kept 1 MiB for good**: kavach's capture buffer, whatever the guest wrote. kavach 3.14.7 copies the capture out
  and gives the buffer back. `tests/sandbox_wasm.tcyr` reads 3,160 B a call, where kavach measured 1,051,513 B on 3.14.6, and
  now bounds it at 16 KiB.

**Measured end to end:** a real hoosh 2.10.2 at stub providers, and the real agnosai server running one-agent crews. Each
cell is the model the provider was asked for:

| Crew | 2.3.2 | 2.3.3 |
|---|---|---|
| OpenAI, `high`, with tools | `gpt-6-astra` | `gpt-5.6-sol` |
| OpenAI, `high`, no tools | `gpt-6-astra` | `gpt-6-astra` |
| OpenAI, `medium`, with tools | `gpt-6.1-sol` | `gpt-6-sol` |
| OpenAI, `medium`, no tools | `gpt-6.1-sol` | `gpt-6.1-sol` |
| Ollama, `high` | `bge-m3:latest` | `llama3.2:3b` |
| Ollama, `medium`, with tools | `bge-m3:latest` | `llama3.2:3b` |

### Performance

Interleaved A/B against a 2.3.2 build with the same `lib/`, so kavach 3.14.7 is on both sides: `llm` and `orch`, five
rounds at a mean load of 1.9, read **median −0.1% across 115 rows**, 109 within ±5%. Two groups moved, and both are a call:

- **`model_for_tier_{fast,capable,premium}`: 59 → 62 ns, +5%**, in a second `llm` A/B, four rounds at a load of 2.5. The
  bare form now forwards to `agnosai_model_for_tier_tools_a`. The first run read +10.5%, 57 → 63 ns, with the catalog's
  read also a call of its own, so `_agnosai_model_slot_pick` now reads the pick itself. A crew does not take the bare
  form, and `model_for_tier_premium_tools`, the path it does take, reads 58 ns.
- **`crew_select_model_routed`: 144 → 151 ns, +4.9%**, in a second `orch` A/B, three rounds at a load of 2.3, from +6.8%
  before the read was written out. The row calls the bare `_agnosai_crew_select_model`, one call above the path a task
  takes. `task_one_tool_call` reads −0.1% and `task_four_tool_calls_kept` −0.9%.
- **`model_catalog_parse_200`: 1.87 → 1.94 ms, +3.3%**: three more fields read for each entry. It runs once for each
  change at hoosh. New: `model_catalog_parse_200_tiered`, the same list in hoosh 2.10.2's shape, 2.08 ms, as one entry in
  four refuses tools, so the three picks for a task with tools are computed too.
- **A held catalog is 164 B an entry**, 24 B more than 2.3.2's, for the three fields.

`pubsub_subscribe_at_cap` (−19%) and `scheduler_load_dag_linear_500` (+5.3%) moved in the second `orch` run, and this
release touches neither. They are not claimed. `bench-history.csv` has 241 rows at 2.3.3, one sweep at a load of 1.0–1.3:
median +0.0% against 2.3.2's rows, 210 of 239 within ±5%, not claimed, as a sweep is one run.

### Tests

- `llm_model_catalog` +62: every field read, absent and unknown words, the four known wrong answers each gone and each
  fallback still in place, the nearest-tier order, the tools ladder, and the read line. `orch_model_selection` +28: what a
  task with tools sends end to end, its error, the ration in that case, a gateway coming back, the unchecked overrides, and a
  re-selection under the tools rule. `sandbox_wasm` bounds a call's cost, and `sandbox_kavach_bridge` pins the process
  score at 55.
- **26 mutants** of the new rules, each applied, run against both selection suites, and restored: all 26 fail a named
  assertion.

### Verified

- **105 suites, 11,199 assertions, 0 failed** under `CYRIUS_DCE=1` with wasmtime 50.0.1, counted from each suite's
  printed line as well as its exit code. 2.3.2's tree read 11,105. Coverage 99%, 1,823 of 1,834 functions.
- `check-symbols.sh`, `check-clean.sh` (fmt, lint, doc, vet, deny, `deps --verify`, the lib snapshot, log lengths, dist),
  fmt and lint on every test, bench and fuzz file, the build, the aarch64 build, the example, fuzz 4/4,
  `distlib --all --check` and `cyrius bench`.
- **The `ubuntu:26.04` CI replica**, every `ci.yml` step from a clean clone with this tree laid over it, wasmtime 47.0.3,
  and all 8 pins resolved from GitHub: 105 suites, 11,053 assertions, 0 failed.
- The binary answers `/ready` with `"version":"2.3.3"` and exits 0 on SIGTERM.
- The end-to-end run above, through a real hoosh 2.10.2, on both builds.

## [2.3.2] — 2026-11-07

A tool's answer goes back with its turn. A tool used to leave what it built on the global heap for good, the one thing on
a crew's path an arena could not give back (ADR 029). Now the loop gives each call an arena of its own, a
tool reads it from its input, and `execute_fp` is unchanged, so a tool that ignores it works as it did. Every built-in is
on it, and in the suites `echo`, `json_transform` and all nine AGNOS tools leave 0 B, on every arm.

### Breaking

- **`agnosai_agnos_client_new`'s `transport_fp` and `agnosai_agnos_call`'s `shape_fp` take the allocator first.** They were
  `fn(client, method, url, body, detail_out)` and `fn(value)`, and are now `fn(a, client, method, url, body, detail_out)`
  and `fn(a, value)`, as a response has to be parsed where the call's answer lives. **To migrate:** add `a` as the first
  parameter, and parse and shape in it, as `agnosai_agnos_http_transport` does. agnostic and thoth call neither. joshua and
  kiran are not on this machine, so that neither does is unchecked.

### Added

- **`agnosai_tool_input_alloc(input)`**, the allocator a call's answer belongs in, and `agnosai_tool_input_with_alloc`. Off
  the loop, and for an input of 0, it is the global allocator, so a tool needs no second path. `agnosai_tool_output_ok_a` and
  `agnosai_tool_output_err_a` build an output in it. ⚠ **The allocator is this call's and this thread's**: an arena has no
  lock, so a tool that starts a thread gives it its own, and what outlives the call does not go here. The guide says how
  (`docs/guides/adding-tools.md`).
- `_a` forms, each beside a bare one that keeps its behaviour: `agnosai_agnos_add_segment_a`, `_form_encode_a`, `_url_a`,
  `_segment_err_a`, `_request_err_a`, `_parse_err_a`, `_call_a`; `agnosai_mneme_search_path_a`,
  `agnosai_mneme_create_note_body_a`; `agnosai_synapse_completion_text_a`, `agnosai_synapse_infer_body_a`;
  `agnosai_analyze_cors_a`, `agnosai_audit_analyze_a`, `agnosai_audit_result_to_value_a`; `agnosai_lt_worker_new_a`,
  `agnosai_lt_aggregate_a`, `agnosai_lt_result_to_value_a`, `agnosai_load_test_run_a`.

### Changed

- **tool_loop:** each call that runs takes an arena from the loop's pool, on the turn's thread before any worker starts, and
  the turn gives them all back after delivery, the one place the model and the record have each taken their copy. **Not the
  conversation's arena:** a turn's calls run at once, and sharing it segfaults. With no arena to be had a call answers on the
  global heap, as it would off the loop.
- **A call's output lives as long as its turn.** Giving back zeroes it, so `agnosai_tool_call_output` reads 0 afterwards, and
  a gate or a journal that keeps one must copy it. It used to stay on the global heap for good, so a consumer could have kept
  the pointer. ⚠ A pointer kept from `result_fp` or a journal was never promised, but it did work, and now it does not.
- **tools/builtin:** `echo`, `json_transform`, `delta_*`, `mneme_*`, `synapse_*`, `load_testing` and `security_audit` build
  what they answer in the call's allocator. `delegate` does for its answer, and its crew stays where a crew lives, as it
  outlives the call. A gate's refusal at the chokepoint and a refused `target_url` are built there too.
- **security_audit:** its request headers and options live in the call's allocator rather than the exchange's arena, as
  `agnosai_guarded_fetch_hops` resets that arena between hops and they are read on every one.

- **The roadmap is by release, in plain words.** Each release says what it does, releases are in the order they can
  ship, and work that waits on another project has no number until its fix ships. An appendix maps the item codes older
  comments cite to where that work is now. Model choice by what hoosh's catalog says moved to the front, 2.3.3, as hoosh
  2.10.2 already shipped it. MCP 2026-07-28 and trace ids in log lines turned out to wait on nothing: bote serves both
  eras, and sakshi's hook passes fields apart.
- **Two upstream filings that the roadmap said were owed:** hoosh exports its span with the caller's span id
  (`hoosh/docs/development/issues/2026-11-07-agnosai-inference-span-takes-the-callers-span-id.md`), and bote has no MCP
  client while its roadmap lists one as a non-goal (`bote/docs/development/issues/2026-11-07-agnosai-no-mcp-client-to-call-a-hosts-tools.md`).
  ⚠ Neither is committed, nor are the four agnosai filings already in sigil and sandhi, so none of those six is visible
  upstream. kavach's is.

### Fixed

- **`str_cstr` copies onto the global heap whatever it is given, and three paths called it per exchange:**
  `agnosai_lt_http_executor`, once per request, up to 100,000 a run; `agnosai_guarded_fetch_hops`, once per hop; and
  `agnosai_agnos_http_transport`. Each now uses a NUL-terminated copy in an arena. A load test leaves nothing per request:
  4,120 B a user across 100,000 requests, which is its threads.
- `agnosai_agnos_segment_ok` allocated two Strs on the global heap per check, to search for a literal.

- **A suite that failed could exit 0, and CI would count it as passing.** The epilogue `CLAUDE.md` asked of every `.tcyr`
  ended in `syscall(60, f)`, which on Linux ends the calling thread only. With another thread still running, the process
  took the *last* thread's status, and a worker's is 0. Measured: a probe returning 1 with one thread asleep exited 0
  every time, and a mutant here exited 0 while printing `1 failed`. 17 suites can have a thread alive at exit. Every
  suite and fuzz harness now ends in `sys_exit_group`, as `src/main.cyr` already did, and `CLAUDE.md` and
  `CONTRIBUTING.md` teach it. That mutant now exits 1, five runs of five. **No run hid a failure before this:** every
  failure printed in this tree's runs and in 2.3.1's CI was also caught by its exit code.

### Performance

Interleaved A/B against a 2.3.1 build, three rounds of `tools`, `orch` and `server` at a mean load of 3.3: **median +0.2%
across 149 rows**, 109 within ±5%. The rows that moved in code this does not touch, `rank_agents_*`, `pubsub_*` and
`prompt_*` among them, are the position effect (roadmap 2.7.1) and are not claimed, and nor are `route_mcp_*` at −7%.

- agnos_form_encode_52b: 1,161 ns → 767 ns (−33.9%). The encoders work a stack chunk at a time. Appending per byte, which was
  this change's first draft, read 2,050 ns, so the bench is what caught it.
- agnos_segment_ok: 279 ns → 230 ns (−17.6%), allocating nothing.
- lt_result_to_value: 2,165 ns → 1,940 ns (−10.4%).
- task_one_tool_call: 31,279 ns → 31,891 ns (+2.0%). ⚠ **This is the cost:** about 600 ns for the arena's acquire and release.
- task_four_tool_calls_at_once: 250.6 µs → 249.8 µs (−0.3%), and tool_execute_gated, tool_execute_no_gate and tool_execute_echo
  flat, as the allocator is read only by a tool or a refusal.
- New rows: `task_one_tool_call_kept` 33.4 µs and `task_four_tool_calls_kept` 259.1 µs, beside the rows above: what building
  an answer costs on top of the loop.

### Tests

- `tests/orch_tool_loop.tcyr` +18: a tool on its call's arena through the loop, what it answers read by the model and the
  record, each surviving `_t_churn` over every slot, three calls at once on three arenas with 4,000 stamped blocks each, and a
  journal reading 0 for an output past its turn. The per-call bound for a real tool reads **0**, for one call, three at once,
  a full turn of eight past the pool's slots, a failure and a gate's refusal.
- `tests/tools_agnos.tcyr` +54: all nine tools at 0 on every arm, each `_a` form against its bare form, the encoders across
  their stack chunk's edge at every offset, and **the live transport on a socket**, which no suite had run: it succeeds,
  POSTs, reports a body that is not JSON, and leaves no more than sandhi's own, 408 B for this response's headers.
- `tests/tools_gate.tcyr` +7, on its loopback server: an audit in a call's arena following a redirect, its result where the
  call said, and the two paths that called `str_cstr` held to sandhi's own, exact: 352 B a load-test request and 928 B a
  two-hop chain. Each bound is under the leak it guards, which is the URL's length.
- `tests/tools_native.tcyr` +14, `tests/tools_builtin_load_testing.tcyr` +10, `_security_audit` +5, `_basic` +6 and `_delegate`
  +5: the rest of the built-ins, and a crew from `delegate` finishing with the call's arena written over.
- **105 suites, 11,105 assertions** (2.3.1's tree reads 10,986 here, so +119). **31 mutants, every one killed.** Five survived
  the first pass: three bounds were looser than the leak they guarded and two tests proved behaviour and not where the bytes
  lived, so each was tightened, and the last "survivor" was the exit code above (*Fixed*).

### Not in this release

- **Confining the process, Python and OCI tools**, which was this release's other half. Through kavach today, every run
  would keep a 1 MiB capture buffer for good, so it waits on kavach's fix
  (`kavach/docs/development/issues/2026-11-06-agnosai-every-exec-keeps-its-1-mib-capture-buffer.md`, filed and on
  GitHub). The roadmap lists it under *Waiting on another project* and gives it the next free release once kavach
  ships.

### Verified

- `check-symbols.sh` 3,136 definitions; `check-clean.sh` fmt 234, lint 234, doc 118, doctest 1 files; `deps --verify` 119; lib
  snapshot 113; then build (2,998,968 B), aarch64 (6,967,520 B, built and not started), 105 suites and 11,105 assertions with 0
  failed under `CYRIUS_DCE=1`, counted from each suite's printed line as well as its exit code, coverage 99% with the same 11
  unreferenced as 2.3.1, `distlib --all --check`, the example, fuzz 4/4, and `cyrius bench`. The binary answers `/ready` with
  `"version":"2.3.2"` and exits cleanly on SIGTERM.
- **The `ubuntu:26.04` CI replica**, from a clone of 2.3.1 with this diff on it, as an unprivileged user with wasmtime 47.0.3:
  every `ci.yml` step, 105 suites and 0 failed. It read the first draft's `tools_builtin_delegate` failing too, as did this
  machine: a measurement taken while another test's crew was still allocating, fixed by running it before any crew exists,
  then 400 runs of that suite on four CPUs with none failing.
- ⚠ **Not run:** a provider or an AGNOS service that is not a stub; `load_testing`'s HTTP executor against anything but a
  loopback server; the aarch64 binary; a consumer.
- ⚠ **What is not 0 is pinned, not hidden:** the SSRF guard's parse is 136 B a check and `load_testing`'s threads 4,120 B a
  user, both now in the roadmap's 2.3.5, and sandhi's own share of an exchange waits on sandhi.

## [2.3.1] — 2026-11-07

An agent with no `llm_model` now gets a model its gateway lists. agnosai carried `llama3:70b` and `llama3:405b`, so a gateway
with no such route answered every agnostic crew 404, and one with an Ollama route sent the task to a model the box might not
have. A tier now means what hoosh's catalog says, by what each model declares and costs, a listed id goes out exactly as
listed, and a response with no `usage.provider` is attributed to the catalog's `owned_by` (ADR 030). With the tool loop in
2.3.0, this is the other half of what agnostic's M6 was waiting on.

⚠ **Behaviour changes, for a consumer that names no model:** a crew with an agent that has no `llm_model` now reads the
gateway's catalog before its first request, and fails with `no model catalog: …` if it cannot, where it used to send a guess.
`complexity: high` now means the dearest model that declares the most reasoning, which on hoosh's table today is
`claude-fable-5-1` at $10/$50. `AGNOSAI_MODEL_PREMIUM` holds it to less. A crew whose agents name their models sends the bytes
it always sent, but for an id the catalog lists with a `provider/` prefix, which now keeps it.

### Breaking

- **A crew that names no model needs a catalog or an override (ADR 030).** With neither, a task fails before any request,
  with `no model catalog: <why>; name a model on the agent, or set AGNOSAI_MODEL_CAPABLE`. **Migration:** a hoosh since 2.4.9
  has the catalog, and an older one's `/v1/models` is read in its place. On anything else set `AGNOSAI_MODEL_CAPABLE` and
  `AGNOSAI_MODEL_PREMIUM`, or `agnosai_model_set_tier_override`.
- **`agnosai_default_model` and `agnosai_default_model_a` are removed.** Each named a model nobody had listed. **Migration:**
  `agnosai_model_for_tier_a(a, client, tier, &out)`, which answers an id or says why there is none.
- **`agnosai_select_cheapest_model` and `BUDGET_MODELS` are removed.** It priced eight models that no longer exist, and
  nothing called it. **Migration:** `agnosai_model_catalog_pick(catalog, AGNOSAI_TIER_FAST)` is the cheapest listed chat model.
  `agnosai_estimate_crew_cost` stays: it estimates self-hosted GPU hours, not a provider's price.
- **`metadata.provider` can be absent.** With no `usage.provider` and no catalog entry it used to read `ollama`, whatever
  served the task. It is now omitted, as `cost_micro_usd` is, since a guess cannot be told from a report. Only a hoosh before
  2.6.0 reaches this. **Migration:** read it as optional.

### Added

- **`src/model_catalog.cyr`.** `GET /v1/models/catalog`, falling back to `/v1/models` on a 404, once per process per gateway
  and again when a selection fails, into storage that outlives every crew. A read that fails keeps what was held, and one that
  finds the same bytes keeps nothing.
- **A tier from the catalog.** The ladder is the paid chat models, or every chat model when none is paid. Fast is the cheapest.
  Capable is the lower median of the distinct prices that declare reasoning, and never costs more than Premium. Premium is the
  dearest of what declares the most, with `effort` outranking `thinking`. The first listed wins a tie. ADR 030 has the price
  list each clause was a wrong answer on: by price alone, Premium is `claude-opus-4-1`, which is dearer than Fable and older.
- **`AGNOSAI_MODEL_FAST`, `AGNOSAI_MODEL_CAPABLE`, `AGNOSAI_MODEL_PREMIUM`** and `agnosai_model_set_tier_override`: the operator's
  word on a tier, sent exactly as written, needing no catalog.
- **A selection the gateway refuses reads again.** A held catalog goes stale, so a refused id re-reads the list and the task
  selects once more, unless a tool has already run, as this rebuilds the request. Both spellings of a refusal are recognised,
  including the 502 hoosh hands back for a provider's 404 (`agnosai_hoosh_refused_model`). A read is rationed to one a minute
  (`agnosai_model_catalog_set_reread_ms`), and an id no list could change reads nothing.
- **Public:** `agnosai_model_for_tier_a`, `agnosai_model_catalog_of`, `_parse_a`, `_count`, `_get`, `_pick`, `_find`, `_listed`,
  `_owner`, `_reread`, `agnosai_model_entry_id`, `_owned_by`, `_input_price`, `_output_price`, `_reasoning`,
  `agnosai_model_tier_override`, `agnosai_model_tier_env`, `agnosai_hoosh_get_a`, `agnosai_hoosh_catalog_path`,
  `agnosai_hoosh_extract_models_a`, `agnosai_hoosh_client_get_fp`, `agnosai_hoosh_client_with_get`,
  `agnosai_inference_response_with_provider`.

### Changed

- **Attribution.** A response with no `usage.provider` gets its entry's `owned_by`, then that of the id asked for, as a provider
  answers with the dated form of an alias. The spelling is hoosh's, so it matches `usage.provider`. `o4-mini`, `gpt-oss` and
  `qwen/…` no longer bill to Ollama. The nine prefix needles are gone.
- **A listed id goes out as listed.** `_agnosai_crew_strip_provider_prefix_a` no longer renames `openai/gpt-oss-120b`. The strip
  stands for an id the catalog does not list, and with no catalog. An id it would not touch reads nothing.
- **A validation retry asks for the id that answered**, where it selected again from the start.
- **`scripts/stack.sh`** no longer defaults `AGNOSAI_MODEL` to `llama3`: `check` sends what the gateway's Fast tier means.

### Fixed

- **`README.md` and `docs/architecture/overview.md` showed `"llm_model": "capable"`**, which is sent as the word, as hoosh has no
  tier aliases.
- `docs/guides/adding-providers.md` described an enum nothing in `src/` reads since this release.
- **A lazy build is published with a fence and then a store.** `atomic_store` is a plain store, so on aarch64, which
  ships, a thread on an unlocked path could see a pointer before what it points at. The later `mutex_unlock` does not
  help, as it comes after the store. `_agnosai_hoosh_pool` and `_agnosai_tool_pool`, the tree's only double-checked
  locks, now fence first. So do the two lazy builds that take no lock: `agnosai_wasm_tool_sandbox`, whose first use can
  be a tool call's worker, with `agnosai_wasm_tool_set_sandbox`, which writes the same pointer, and
  `agnosai_metrics_global`, which a library consumer's first crew builds on whatever thread it runs on. Their readers
  follow the pointer, so they need no fence. `_agnosai_kavach_ensure_init` publishes a flag, and nothing follows a flag,
  so its fast path has a fence too: without one a thread could report "backend not available" for a backend that is
  registered. x86 is unaffected. ⚠ **No test here can show this, none was added, and it has not been run on aarch64.**
  What was checked is the aarch64 build: its disassembly has a `dmb ish` before each store it holds, which is all of
  them but `agnosai_wasm_tool_set_sandbox`, a consumer's call that the binary does not reach.
- **`agnosai_config_holder_update` fences before it publishes**, for the same reason. It is not lazy: a reload swaps
  the pointer with readers running, so `agnosai_config_holder_get`'s promise of the whole old config or the whole new
  one did not hold on aarch64. Nothing in `src/` calls it, so this reaches a library consumer and not the binary, and
  the test and aarch64 caveats above apply to it too.

### Removed

- `_agnosai_crew_infer_provider` and its nine needles; `agnosai_default_model`; `agnosai_select_cheapest_model` and
  `BUDGET_MODELS` (see *Breaking*).

### Performance

An interleaved A/B against a 2.3.0 build, three rounds of `llm`, `orch`, `fleet` and `server` with the order flipped each round,
at a load of about 2.3, medians: **−0.6% across 157 rows**, 152 within ±5%.

| Row | 2.3.0 | 2.3.1 | |
|---|---|---|---|
| `crew_select_model_routed` | 126 ns | 146 ns | +15.9% |
| `run_crew_1_task_sequential` | 98.1 µs | 96.2 µs | −1.9% |
| `run_crew_10_tasks_sequential` | 403.2 µs | 391.4 µs | −2.9% |
| `run_crew_10_tasks_parallel_4` | 462.5 µs | 461.9 µs | −0.1% |
| `task_one_tool_call` | 31.3 µs | 30.4 µs | −2.7% |
| `task_four_tool_calls_at_once` | 243.7 µs | 246.4 µs | +1.1% |

- `crew_select_model_routed`'s +20 ns is real: the walk to a gateway's slot, once per task. A selection now allocates nothing,
  where it minted a 16-byte Str per task.
- New rows: `model_for_tier_*` 57 ns, `crew_attribute_owned_by` 143 ns, `model_catalog_owner_200_last` 3.8 µs,
  `model_catalog_parse_200` 1.8 ms. `default_model_*` and `crew_infer_provider_fallthrough` are gone with what they measured.
- `crew_runner_10_tasks_parallel_4_{quiet,llm_quiet,llm_watched}` read −19% to −29% in both A/B runs. **Not claimed:** this
  release does not touch what those rows spend their time on, and they have swung by as much on placement before (B27).
  `ipc_accept_close_under_load` +5.3% is on a path this does not touch.
- **The fences cost nothing a row can see**, as each is paid once, by the build, or beside a sandbox starting. Three
  interleaved rounds of `llm.bcyr` and `orch.bcyr` against a build without them read median 0.0% across 112 rows.
  `task_one_tool_call`: 29.6 → 30.4 µs. `task_four_tool_calls_at_once`: 240.0 → 243.2 µs. Each range overlaps the other.
- **`hoosh_pool_fast_path` is new**, as no row reached that function: the crew benches answer through the client's
  stub. It reads 4 ns on both sides, and 21 ns on a mutant with the fence moved onto the fast path.

### Tests

- **`tests/llm_model_catalog.tcyr`, new**, on bodies in the shape `catalog_emit_entry` writes and at hoosh's prices: parsing,
  each tier on real lineups, the reads, the ration, the override, a race of eight, and a real socket for `agnosai_hoosh_get_a`'s
  success arm, which no stub can reach.
- **`tests/orch_model_selection.tcyr`, new:** from the agent to the wire. Selection per tier, a listed `openai/…` id sent
  unchanged, attribution from `owned_by`, the no-catalog error at task and crew level, and a refused selection, with and without
  tools. A tool that has run is not run again.
- The `llama3:*` assertions moved with the change: `tests/llm_router.tcyr`'s to the catalog suite, and
  `tests/orch_crew_runner.tcyr`'s onto a canned catalog. `tests/fleet_cost_planning.tcyr` loses `select_cheapest_model`'s.
- **63 mutants, every one killed by an assertion.** Of the first 46, one survived, and it was a guard written twice. Of the rest,
  one survived because a good read had just stamped the time a failed read was meant to be tested for, and one test could only
  fail by hanging. Both are fixed. ⚠ The aarch64 fences are not among them: x86 cannot show that reordering.
- **Two races in `tests/tools_builtin_delegate.tcyr`, one of which failed CI on this release's merge.** Neither is a product
  defect, and both predate this release. The suite asserted a crew still read PENDING right after `delegate` returned, but the
  worker stores RUNNING as soon as its thread starts (ADR 022). It now asserts the crew has not finished, and still fails with
  `run_crew` swapped in. And the telemetry test ran after tests that leave detached crews running, so one could report a trace
  of its own into the document it read, so it now runs first. Interleaved on four CPUs, the old suite failed 9 of 1,200 runs and
  the new one 0 of 1,200.

### Verified

- `check-symbols.sh` 3,110 definitions; `check-clean.sh` fmt 234, lint 234, doc 118, doctest 1 files; `deps --verify` 119;
  then build, 105 suites and 10,990 assertions with 0 failed under `CYRIUS_DCE=1`, coverage 99% with the same 11 unreferenced
  as 2.3.0 and every new public name named by a test, `distlib --all --check`, examples, fuzz 4/4.
- **Against a real hoosh 2.10.1**, with a stub provider behind it speaking Anthropic's and OpenAI's wire and the binary
  taking `POST /api/v1/crews`. hoosh's parsers built the catalog, so its shape, capabilities and prices are hoosh's own. `medium`
  reached the provider as `claude-sonnet-5-5` and `high` as `claude-fable-5-1`. `openai/gpt-oss-120b` arrived unchanged, on a
  route that lists it as Groq's. A retired id, past the interval, was refused and the same task finished on the new pick. A
  list with no catalog path read through `/v1/models`, and a dead gateway failed the crew by name.
- **An independent review** found one must-fix and eight should-fixes, all taken here or recorded in ADR 030 and the roadmap.
  The worst: publication with no fence, which on aarch64 could fault a reader on a half-built slot. A provider's 404 with no
  `message` key reached agnosai as a bare 502, as hoosh writes it into JSON unescaped, so Ollama's never re-read. An unrationed
  re-read let a caller grow hoosh by naming models: measured at 15.4 KB per GET at 9 entries. Capable could cost more than
  Premium, and the span kept the refused id.
- ⚠ **Not run:** a provider that is not a stub, so no real model answered; `usage.provider`-less attribution end to end, as
  a current hoosh always writes one and REST results do not carry `metadata`, so that is pinned by suites only; the aarch64 binary,
  which was built and not started, so **the fences are unproven by any run**; the `ubuntu:26.04` CI replica; a consumer.
  joshua and kiran are not on this machine, so that neither calls the removed functions is unchecked.

### Not in this release

- **Selection cannot see tools.** The catalog has no such bit, and `gpt-6-astra` takes none on Chat Completions, so on an
  OpenAI-only gateway a `complexity: high` agent with tools fails with the provider's 400 until `AGNOSAI_MODEL_PREMIUM` is set.
  hoosh 2.10.2 now publishes `tier`, `kind` and `tools`, so reading them is owed (roadmap), as are its two fixes this found.
- **A local embedder the twelve words miss.** On a box of local models the first listed is every tier, so a tag like `bge-m3`
  listed first is sent to chat.

## [2.3.0] — 2026-11-07

An agent can now use its tools. Until this release an agent was one prompt, and a registered tool was never called by
a model. A crew's agents are now offered the tools they name, and the model calls them until it answers, under four
rules: every call is journaled before it runs, a tool's output is data and never instructions, the calls of a turn are
approved as a set, and an agent sees only what it was granted (ADR 029). This is what agnostic's M6 was waiting on.
The audits moved to `docs/audit/`, and the roadmap is now a list of release pins.

⚠ **Behaviour changes, all opt-in for a library consumer, who gets the loop by calling `agnosai_orchestrator_with_tools`:**
in the binary, a crew whose agent names a tool the server does not hold now **fails**, naming the tool, where the model
used to answer and the name was only words in its prompt. A crew naming `echo`, `json_transform`, `load_testing` or
`security_audit` now runs it. A crew that names no tool sends the bytes it always sent.

### Added

- **The tool loop (`src/tool_loop.cyr`, ADR 029).** Between one answer and the next request a turn prepares each call
  against the agent's grant, approves the set, journals every call, runs them at once, and delivers each result, checked,
  in the order the model asked. A task stops at 16 turns, on a cancel or at the crew's deadline, with a reason of its own.
  A turn runs at most 8 calls, a result is cut at 32 KiB and a task reads 256 KiB of results, so a transcript stays inside
  hoosh's limits (`agnosai_tool_loop_set_limits`).
- **`agnosai_orchestrator_with_tools(o, registry)`**, with `agnosai_orchestrator_tools` and
  `agnosai_crew_runner_with_tools`. The registry stays the caller's, which answers agnostic's `handoff.md` §8.
  `agnosai_execute_task_with_tools_a` is the same below a runner.
- **`tool_calls` on a task's entry in `POST /api/v1/crews`' `results`**, when it called any: the one addition to the
  oracle's response, so a caller of the binary can tell what a tool measured from what a model claimed.
- **`metadata.tool_calls` is written**, one entry per call in the model's order: `id`, `tool`, `arguments`, `effect`,
  `success`, `result` or `error`, and `flagged`, `held_back` or `asked_for` when they apply.
  `metadata.tool_calls_dropped` counts what a turn could not take.
- **A journal (rule 1).** `agnosai_tool_journal_new(record_fp, ctx)` and `agnosai_orchestrator_with_tool_journal` write a
  call down before it runs, and a call the journal refuses does not start. The audit chain gets `tool_call_started`,
  `tool_call_finished` and `tool_call_refused`, with no arguments in them.
- **Two more gate callbacks.** `agnosai_tool_gate_with_batch` judges a turn's calls as a set (rule 3), and
  `agnosai_tool_gate_with_result` holds a result back from the model (rule 2).
- **`gen_ai.tool.call.id` on `execute_tool` spans**, with the agent's name and the task's id (roadmap B7 item 8).
  `gen_ai.tool.call.arguments` and `.result` need `AGNOSAI_OTEL_CAPTURE_TOOL_CONTENT=1`, as the conventions make them
  Opt-In, and are filtered by ADR 020 and cut at 4 KiB. `agnosai_telemetry_set_capture_tool_content` is the library's
  switch.
- **`agnosai_tool_input_span_ctx(input)`**: a tool that starts more work keeps it in the call's trace.
- **The wire for it** in `llm/hoosh.cyr`: `agnosai_inference_request_with_tools`, `_say_tool_calls`, `_say_tool_result`,
  `agnosai_inference_response_tool_calls`, `agnosai_inference_response_clone_a` and `agnosai_chat_tool_call_*`.
- **`docs/development/known-unreachable.md`**, the record of code kept for oracle shape, out of the roadmap.

### Changed

- **The roadmap is release pins.** Every open item is pinned to one release from 2.3.1 to 2.7.2, or listed as waiting on
  another project, and "any release" is gone. Rows are cut to what is still open, checked against the tree: B10, B11 and
  B12 lost what had shipped, the 2.2.x re-check narrative left B16, the filed sandhi paragraph left C, and the
  `gen-presets` line left the deletion checklist, as it no longer writes a `rust-old/` comment.
- **The `rust-old/` deletion waits on bhava.** The roadmap said "at 2.3.0, once every Rust porting item is done", and the
  port is not done while `personality` is missing, so it has no number until B5 lands. What else the Rust line had is
  pinned: B10 and B11 at 2.3.5, `StateStore` at 2.5.0, the JWT key at 2.6.1 and B7 (1) at 2.6.2.
- **`docs/development/m7-audit-2026-08-04.md` and `m12-bench-audit-2026-08-10.md` moved to `docs/audit/`.**
- **`agnosai_tool_execute_for` puts the call's own span context on its input**, and reads the call's id, agent and task
  from it, so an `execute_tool` span names them. A call no loop made, such as `/mcp`'s, has none, and they are omitted.
- **`agnosai_task_result_record_tool_call` and `agnosai_tool_call_to_value` copy what they keep**, so a record no longer
  points at a tool's value, which may be its own input.

### Fixed

- **A chat response with a null `content` and a tool call is an answer** (ADR 029). It read as a body with no content,
  which is how OpenAI's API answers one. hoosh sends `""`, which is why nothing noticed.
- **The `delegate` tool's crew starts in the caller's trace** (roadmap B7 item 9). It started a new root, so a call under a
  `traceparent` lost the crew. With a parent it reports no `invoke_workflow` span, as the conventions ask of a tool
  delegating to a sub-agent, and its `invoke_agent` spans go under the tool's.

### Security

- **What a tool writes cannot end the markers around it.** `agnosai_prompt_sanitize_a` alters nothing inside them, so a
  page holding `</user_input>` would have read as ours. In a tool result `user_input` and `system_instructions` are
  rewritten, in any case and spacing. A model that obeys a page still holds only what it was granted, and each such call
  meets the gate (`threat-model.md`, surface 2).
- **A name or an id a model wrote stays out of the audit chain.** A call to a tool its agent does not hold is
  `unknown_tool` in the journal and the chain, which are kept for good, and an id the filter would touch is replaced.

### Performance

An interleaved A/B against a 2.2.5 build, three rounds of the five files this touches, medians: **+0.3% across 172
rows**, 146 within ±5%. No crew with no tools costs anything new:

| Row | 2.2.5 | 2.3.0 | |
|---|---|---|---|
| `run_crew_1_task_sequential` | 98.4 µs | 98.8 µs | +0.3% |
| `run_crew_10_tasks_sequential` | 407.6 µs | 406.3 µs | −0.3% |
| `run_crew_10_tasks_parallel_4` | 492.2 µs | 472.0 µs | −4.1% |
| `run_crew_10_tasks_sequential_traced` | 656.2 µs | 666.7 µs | +1.6% |
| `run_crew_then_release` | 94.4 µs | 93.7 µs | −0.7% |

The loop itself, with a stub gateway and a tool that does nothing, so a real call adds the tool and two round trips:

| Row | |
|---|---|
| `task_one_tool_call` | 31.0 µs |
| `task_four_tool_calls_at_once` | 244.9 µs, three threads of it |
| `tool_result_wrap_clean_4k` | 42.1 µs |
| `tool_result_wrap_marked_4k` | 85.4 µs |

- `bench-history.csv` has 234 rows at 2.3.0, one sweep ending at a load of 3.3: median +0.1% against 2.2.5's rows. Two
  earlier sweeps ran beside other sessions' VMs at loads of 7–9 and were discarded, as they read +9% and +10.5% on code
  the interleaved run reads flat.
- **Every span is back to one lookup.** The new attributes cost `otlp_encode_span` 12.0 → 13.9 µs, on spans that could not
  hold them. Asked of a tool span alone, `otlp_ring_enqueue` reads +1.3% and `otlp_encode_span_child` +3.6% over five
  rounds. ⚠ `otlp_encode_span` still reads +10.3%, 13.05 → 14.38 µs. The rows either side, which run the same encoder, say
  that is mostly placement, and it is not claimed as nothing.
- **`tool_execute_no_gate` +13% and `tool_execute_gated` +10.7%**, about 3 ns: the call is bound through a function now,
  and reads what the loop put on the input. Real, and against a tool of any size it is not a cost.
- `crew_runner_10_tasks_parallel_4_quiet` +11.9% and its `_llm_` rows −9% and −10% are B27, the rows that measure the
  heap's position. `lt_aggregate_100k_500workers` +9.3% is B18. `metrics_record_task` +20% is 2 ns of code nobody touched,
  and the other rows past ±7% are the same: placement.

### Tests

- **`tests/orch_tool_loop.tcyr`, new: 361 assertions.** One section for each rule ADR 029 states, on a scripted gateway
  whose bodies take a real response's path. Two calls meet at a barrier, which a run one at a time cannot pass, and a
  model that obeys a hostile page has its call refused.
- **74 mutants, every one killed.** Seven survived their first run. One was a guard written twice, now once, and six were
  tests that could not fail, which is the point of running them. A reset arena keeps its bytes and the pool hands arenas out first in, first out, so a result
  dangling into one read fine until every slot had been written over. A test that counted with the helper under test
  agreed with its own mutant. A key is known by its prefix alone, so only an SSN shows what the redaction window is for.
- **A call through the loop leaves 0 B on the global heap**, measured as `tests/orch_crew_arena.tcyr` measures a crew, for
  one call, for two at once and for a refusal. A small real tool leaves 489 B (roadmap B41).
- **Roadmap B7 item 9's repro**, in `tests/tools_builtin_delegate.tcyr`: every span of a delegated crew is in the call's
  trace.

### Verified

- `check-symbols.sh` 3,057 definitions; `check-clean.sh` fmt 231, lint 231, doc 117, doctest 1 files; `deps --verify` 119;
  then build, 103 suites and 10,721 assertions with 0 failed under `CYRIUS_DCE=1`, coverage 99% with the same 11
  unreferenced as 2.2.5 and every new public name named by a test, `distlib --all --check`, examples, fuzz 4/4.
- **Against a real socket:** the binary, a stub gateway speaking hoosh's wire, and `POST /api/v1/crews`. A sequential and
  a parallel crew each ran two tools in one turn and answered, with the second request's roles `system, user, assistant,
  tool, tool`, and `results[].tool_calls` said what each did. A crew with no tools sent no `tools` key and answered in the
  oracle's three keys. A crew naming `vulnerability_scan` failed, naming it. SIGTERM shut it down cleanly.
- **An independent review** of the loop found 14 defects, all fixed here. The worst: `delegate` kept a pointer into the
  conversation's arena, so a delegated agent could read another task's bytes. Also a result's control bytes taking six
  times the bytes the budget counted, a 4 MiB object leaving the pool at 170 MB, and ids that repeat across turns defeating
  a journal. Its concurrency, grant and gate, and stop-path reviews came back clean.
- ⚠ **Not run:** a live hoosh or provider, so the wire shapes are read from hoosh's source and not from a provider's
  answer; the `ubuntu:26.04` CI replica; the aarch64 binary, which was built and not started. Nothing here is a change to
  how the loop behaves on aarch64 that a suite would see, and the done word's fences are `_agnosai_crew_job_*`'s.

### Not in this release

- **`rust-old/` stays**, until bhava is ported and B5 is done.
- **B33 is next, at 2.3.1.** A crew whose agent names no model still sends a guessed id, so agnostic's M6 needs it too.
- **agnostic has to adopt this.** It needs `agnosai_orchestrator_with_tools` at engine init, and a preset that names its
  36 unresolved tools will fail rather than run. No consumer was re-run against this release.
- **A tool's own allocations stay on the global heap** (roadmap B41), and a crew on the global heap keeps its records for
  good (B38).
- **No event carries a tool call**, so a watcher sees nothing of a task's turns until F3.
- **External MCP tools** wait on bote's client, and the registry needs nothing more for them.

## [2.2.5] — 2026-11-06

agnostic's two reports from 2026-11-06, repaired, and kavach moved to its latest release. A task that declares
an `output_schema` is now held to it, and a crew built in an arena can be given back whole, so a long-lived
consumer's memory follows the crews it holds and not the crews it has served. kavach's new release closes two of
agnosai's own reports, so the 64 KiB cap on WASM input is gone and a guest is held to the Rust line's store limits.
The rest of the stack was already on its latest tags, cyrius 6.7.18 included.

⚠ **Behaviour changes:** a task whose answers never meet its `output_schema` is `failed`, not `completed`, so
its crew fails too and a DAG's dependents do not run. The first prompt of a task with a schema is longer. A
fenced answer that passes is returned as the block, without its fence. `tokens` and `cost_micro_usd` on such a
task count every call. `agnosai_event_bus_remove` empties the sender's subscriber list. A WASM input over 64 KiB
runs, where it was refused. A guest declaring more than 10 tables or memories is refused, with an error.

### Added

- **A crew can live in an arena and be given back (ADR 028).** `agnosai_crew_new_in(a, name)` builds a crew in an
  arena from `agnosai_crew_pool_acquire`, and everything the engine allocates for it comes from there.
  `agnosai_orchestrator_release_crew(o, spec)` ends it, scrubbed, and gives the arena back to its pool for the
  next crew. Opt-in, crew by crew: a crew from `agnosai_crew_new` runs on the global heap as it always did, and
  `agnosai_orchestrator_forget_crew` keeps its contract.
  - **`src/crew_arena.cyr`:** `agnosai_crew_pool_new`, `_acquire`, `_minted`; `agnosai_crew_arena_is`, `_holds`,
    `_used`, `_give_back`. Locked, as a parallel crew's workers share one. Scrubbed on release, so the next
    tenant cannot read a crew's prompts through an allocation it never wrote.
  - **`agnosai_event_bus_subscribe_a` and `agnosai_event_bus_recycle`:** a crew's 2 KiB channel goes back to the
    bus and serves the next one. `agnosai_chan_reopen` is the one store into a private field it takes.
  - **`_a` forms** of everything a consumer needs to build a spec in the arena: `agnosai_crew_new_a`,
    `agnosai_task_new_a`, `agnosai_task_with_dependency_a`, `agnosai_task_with_context_a`,
    `agnosai_process_*_a`, `agnosai_uuid_*_a`. The engine's own path has them throughout, with a bare form beside
    each public one.
- **`agnosai_inference_response_carry_usage(r, prior)`:** what an earlier call cost, added to `r`.

### Changed

- **A task's `output_schema` is in its first prompt.** It reached the model only inside the retry prompt, after a
  failure, so every task with a schema paid for a call that could not have passed. It goes after
  `expected_output`, sanitized the same way. A retry is anchored to the prompt without it, as its own template
  ends with the schema, so a retry says it once.
- **A fenced answer that passes is returned as the validated block**, so a consumer that parses `output` need not
  strip the fence again.
- **A task's `tokens` and `cost_micro_usd` count every call it made.** A validation retry replaced the response
  it retried and its usage with it, so a task that took three calls reported one.
- **A parallel crew's workers are detached.** `thread_create` left a handle and 4 KiB of TLS on the global heap
  per task, which `thread_join` does not give back. A worker now says it is done through a futex-woken word on
  its job, and the wave waits on that, in dispatch order, as it joined.
- **`agnosai_event_bus_remove` empties the sender's subscriber list**, so a stale sender cannot publish into a
  subscription the bus has given to another crew.
- **kavach 3.14.2 → 3.14.6.** A payload with a rootfs on the process path holds twelve capabilities and enters by
  `pivot_root`, an OCI container is bounded under any policy with `/proc` masked, and a failed WASM `memory.grow`
  traps. `cyrius.lock`'s pin is `b772c152`, matching its tag.
- **WASM input has no size limit (roadmap B9).** 2.2.3 refused anything over 64 KiB, because kavach's capture wrote
  stdin before draining stdout, so a guest that wrote while it read hung its worker past any deadline. kavach 3.14.4
  writes stdin from the drain loop, so `AGNOSAI_WASM_MAX_STDIN_BYTES` and the refusal are gone. Re-run here rather
  than taken from its CHANGELOG: an echoing guest finishes 200,000 B in 103 ms, 10 MiB in 609 ms, and a guest that
  reads nothing is killed at 307 ms of a 300 ms deadline, with stdin still full. Output stays cut at 1 MiB.
- **A WASM guest is held to the Rust line's store limits (roadmap B9).** 10 instances, tables and memories, through
  kavach's new `-W` options, and a failed grow traps. Blocked on kavach until 3.14.4. A guest past a limit never runs,
  so it is an error and not an exit code, as it is in the oracle, and a forced grow trap reads
  `AGNOSAI_WASM_EXIT_TRAP`, where it read a bare 1.

### Fixed

- **The last answer to a task with a schema was never checked** (agnostic, 2026-11-06). The loop validated before
  each retry, so response 2 went unread, and the result was built `COMPLETED` regardless: a model that never
  produced the shape got three calls and the crew read `completed`. Every answer is checked now, and a task that
  never passed is `Failed`, with what the model last said as `output`, filtered as any answer is, and metadata
  `error`, `validation_attempts` and its usage. It emits no `token` event.
- **A crew a consumer had forgotten kept about 9 KiB of the engine's for the life of the process** (agnostic,
  2026-11-06). See *Added*, and ADR 028.
- **`agnosai_contains_prompt_leak` left 4 KiB on the global heap per task a model answered.** It minted a 16-byte
  `Str` for each 50-byte window of the system prompt. A window is compared in place now.
- **`agnosai_is_retryable` left about 300 B per error**: a lowered copy, and a `Str` per needle. It folds as it
  compares.
- **An arena pool leaked an arena on every overflow.** `agnosai_arena_pool_release` dropped what a full channel
  would not take, on the reasoning that this bounded the pool. The bump has no free, so it bounded nothing, and
  every acquire past `slots` cost another: the crew context pool's 8 KiB under load, and the hoosh pool's 64 KiB
  and up past 32 calls at once. Measured, 6 threads of parallel crews left 7.1 MB over 360 crews. Surplus is kept
  and reused, so a pool settles at its peak. `tests/arena_pool.tcyr` pinned the old behaviour as a feature.
- **`agnosai_wasm_execute` copied its whole input onto the global heap on every call.** `str_cstr`, for a reader
  that was `strlen`-based once. kavach has gone by the length since 3.11.9 and copies nothing, so neither does this.
  A cap made that tolerable, and lifting one needed it gone.
- **`agnosai_prompt_scan_input` minted its reason on every hit.** "you are a" is one of its patterns, so honest
  task descriptions paid it. The five reasons are made once.
- **Per-crew constants on the no-free bump:** the sandbox strength's policy, the retry policy, and the spellings
  `agnosai_parse_complexity` compares against are each made once.

### Performance

Interleaved A/B against a 2.2.4 build: all eleven bench files three rounds, and `orch.bcyr` and `server.bcyr` five
more on a quiet machine. `orch.bcyr` reads **median 0.0%**, 79 of 89 rows within ±5%, and `server.bcyr` −0.0%, 34 of
34. Across all files, three noisier rounds read median −0.7%, 178 of 229 within ±5%. `auth_jwt_verify_ok`'s +22.5% in
those rounds was load: five quiet rounds a side read 1,186 µs on both builds. Rows in the other nine files were not
re-run. The one row past +5% in `orch.bcyr`'s quiet rounds is `conv_buffer_push_sliding_32`, 108 → 115 ns, on code
this release does not touch. The sweep in `bench-history.csv` reads +0.2% against 2.2.4's rows, 185 of 229 within ±5%, at a load of 3.0–3.3
against 1.9–2.1. An earlier sweep ended at 6.6 with other work on the machine, and was thrown out.

- **A parallel crew is faster with detached workers:** `crew_runner_10_tasks_parallel_4_quiet` 542 → 478 µs (−12%),
  `_watched` 576 → 414 µs (−28%), `_llm_quiet` 1,007 → 737 µs (−27%), `_llm_watched` 1,063 → 766 µs (−28%).
  `run_crew_10_tasks_parallel_4` is flat, 450 → 448 µs.
- **A crew in an arena costs less than one on the global heap, scrub and lock included:** `run_crew_then_release`
  87.4 µs against `run_crew_then_forget` 92.2 µs, on the same build.
- **Model selection does not allocate its spellings:** `parse_complexity_*` −56 to −78% (`_medium` 193 → 43 ns), and
  `crew_select_model_routed` 247 → 121 ns (−51%). `output_scan_clean` 6,659 → 6,230 ns (−6%).
- **What this costs:** bare forms now go through the allocator's vtable. `uuid_v4_generate` 545 → 579 ns (+6.2%),
  `uuid_to_str` 214 → 226 ns (+5.6%), `run_crew_10_tasks_sequential` 372 → 380 µs (+2.0%),
  `run_crew_1_task_sequential` 91.4 → 92.2 µs (+0.9%).

**Bytes, which is what this release is about.** One placeholder task, measured as the issue measures it:

| Bytes per crew, on the global heap | 2.2.4 | 2.2.5 |
|---|---|---|
| A crew in an arena, released | 9,368 | **0** |
| A crew on the global heap | 9,368 | 8,361 |
| What an arena crew uses, while held: one task, no gateway | | 6,912 |
| The same, one task a model answered | | 14,568 |

### Found, not changed

- **`POST /api/v1/crews` takes no `output_schema`.** The route refuses the field, so the schema repair reaches
  embedding consumers and not the binary's REST callers. `agnosai_task_from_value` does read one.
- **The binary's own crews stay on the global heap** (roadmap B38), and **sandhi leaves 480 B per exchange** (B39),
  more with more response headers, attributed site by site and added to agnostic's open report there. ADR 028 lists
  these with the rest of what still grows, and who owns each.
- **agnostic has to adopt this.** It builds specs with `agnosai_crew_new`, so its measurement does not move until it
  does. No consumer was re-run against this release.
- **Every kavach exec keeps its 1 MiB capture buffer, whatever the payload writes** (roadmap B40). All nine backends
  allocate it per exec and hand it to the `ExecResult`, and `sandbox_exec` takes no allocator, so agnosai cannot reach
  it. Found measuring the copy above, and resident: 100 WASM calls took RSS from 7.4 MB to 110 MB. Filed in kavach.

### Verified

- **The gate:** `check-symbols.sh` (2,931 definitions across 115 files, both targets) → `check-clean.sh` (fmt 229,
  lint 229, doc 116, doctest 1 files; `deps --verify` 119; lib snapshot 113; log lengths; dist) → build → **102
  suites, 10,281 assertions, 0 failed** under `CYRIUS_DCE=1` → coverage 99% (1,724/1,735 fns) → `distlib --all
  --check` → examples → fuzz 4/4 → `cyrius bench` (230 rows). 2.2.4's tree reads 8,908 in the same shell, and the
  +1,373 is the new `orch_crew_arena` 1,288, `sandbox_wasm` +42, `orch_crew_runner` +38 and `arena_pool` +5.
- **The measurement the issue asked for reads 0.** `tests/orch_crew_arena.tcyr` runs crews to their release and reads
  `alloc_used()`: sequential, parallel and DAG, with a model answering, a schema met and failed, redaction on, a
  description the guard flags, and 600 crews submitted on detached threads and released the moment their channel
  closed. Against a real socket the bound is sandhi's 480 B per exchange, and the suite holds the crew path to it.
- **A stub hid the real path.** The first run against a real socket showed what the stubbed gateway could not: 4 KiB
  a task in the prompt-leak scan, and the retry classifier's allocations.
- **Every fix was run against the defect it guards.** 37 mutations, each reverting one decision, and all 37 fail by
  name. Four first survived, each a real gap, and each now has a test: a chain's link past a chunk too small to
  reuse, a worker that finds its crew cancelled, the idle stack's link in the lag slot, and redaction tests that
  compared a function with its own wrapper.
- **An independent review of the diff found six defects, and all six were confirmed before they were fixed:** a
  worker's result published with no ordering on aarch64, the arena pools' leak on overflow (above), a release that
  purged before it waited, so a second run of a spec put a dangling entry back, usage dropped by a refused retry,
  the guard's reasons, and a fault on `agnosai_event_bus_recycle(bus, 0)`. `tests/arena_pool.tcyr` had pinned the
  overflow leak as a feature.
- **The WASM limits, against real guests.** Hand-assembled modules under wasmtime 50.0.1, kept as hex so no toolchain is
  needed: the echoing guest the 2.2.3 audit hung on, two that never end, one that grows past its ceiling, and 10 and
  11 tables and memories, so neither half of a limit passes on a run that failed for another reason. A core module is
  one instance and `agnosai_wasm_load_module` takes nothing else, so `max-instances` is read from the config and not
  run. 12 more mutations, each reverting one decision, all fail by name.
- ⚠ **The fences are reasoned, not measured.** `tests/orch_crew_arena.tcyr` passes as an aarch64 build under qemu, 1,288
  assertions, but qemu on an x86 host cannot show weak ordering, and nothing here ran on aarch64 hardware.
- **The shipped binary, end to end.** `/ready` says 2.2.5, `/metrics` answers, and a sequential and a parallel crew ran
  through `build/agnosai` against a gateway on a socket, each billed its calls, and SIGTERM drains and exits.

## [2.2.4] — 2026-11-06

agnostic's four reports from its 0.2.2 audit and its crew-target design, repaired, and bote moved to its
latest release. An independent review of this work found an SSRF bypass older than the work itself, and
building it turned up a second. Both are fixed here too. The rest of the stack was already on its latest tags, cyrius 6.7.18 included.

⚠ **Behaviour changes:** `GET /api/v1/presets` answers three presets, not eighteen (below). A transport
error no longer carries the gateway's URL. The crew registry keeps finished crews it used to drop. A host
spelled with a leading zero is refused if either reading of it is private, and a blocked name is refused with
a trailing dot.

### Breaking

- **The built-in presets are three examples, not a library (ADR 027).** `GET /api/v1/presets` and
  `agnosai_builtin_presets()` answer `security-lean`, `security-standard` and `security-large`, the three
  agnosai names agnostic's canonical library does not use, so a name now means one thing across the two. The
  other fifteen documents are deleted. **Migration:** nothing in this stack reads them. A deployment that
  did can take its document from git history (`git show 2.2.3:src/presets/<name>.json`) and pass it to
  `agnosai_load_preset_from_file`, which is unchanged.

### Security

- **⚠ A leading zero got a private address past the SSRF guard.** `agnosai_is_safe_url` read `0127.0.0.1` as
  octal, the public 87.0.0.1, as a browser does. sandhi reads it as decimal and connected to loopback: a real
  request landed on a test server there, with no gate involved. `169.0254.169.254`, `010.0.0.1` and
  `172.016.0.1` passed the same way, and sandhi's parser reads each as the private address it spells, at a
  target and at a redirect hop alike. The rule came across from the Rust line, where the `url` crate
  normalises the host before it is dialed.
  - A host is now judged by `sandhi_net_parse_ipv4`, the parser that dials, as well as the WHATWG reading,
    and must pass under both (`_agnosai_dialed_ipv4`).
  - `tests/server_ssrf.tcyr` asserted that `010.0.0.1` was safe, and called refusing it a mirror-image bug.
    That pinned this bug, so it is reversed, with the reason beside it.
- **A trailing dot took a name off the SSRF guard's blocked list.** `_agnosai_is_blocked_hostname` compares exact
  names and suffixes, so `http://localhost./`, `http://foo.internal./` and `http://foo.local./` passed as public
  names, and a resolver reads each as the name it spells. Root dots now go first, as many as there are, and the
  metadata floor shares the helper. `localhost.` did not connect on the test box, where sandhi's resolver
  answered DISCOVERY, so what this opened depended on a network's DNS.
- **A hoosh transport error no longer names the gateway's URL.** It reads `hoosh transport error: <KIND>`. That
  text becomes a task's `output` and `error`, which a consumer serves to any reader and stores, and a URL with
  userinfo put its password there. The URL's place is a WARN line (`agnosai_hoosh_log_url_a`), rebuilt from
  sandhi's parsed scheme, host and port, and withheld if it holds an `@` or an odd host, because no cut of a
  URL's text can be made safe. `src/main.cyr`'s start-up line logged `HOOSH_URL` raw, and goes through it too.

### Added

- **A consumer's gate between the model and its tools (ADR 025).** `agnosai_tool_gate_new(call_fp, url_fp, ctx)`,
  held on the tool and set for a whole registry by `agnosai_tool_registry_set_gate`. It is asked at the one
  chokepoint every call passes, so no tool implements the rule and no path can skip it. `/mcp` `tools/call` is
  held to it with no change to its route.
  - **A tool can see its task.** `agnosai_tool_execute_for(t, input, task, parent_sc)` stamps the call on its
    input, read with `agnosai_tool_input_task` and `_tool`. `execute_fp` is unchanged, as is every tool.
  - **A declared private host can be reached.** A `url_fp` answers `AGNOSAI_GATE_PASS`, `_ADMIT` or `_REFUSE`,
    so a gate narrows and widens. Anything else refuses. `load_testing` and `security_audit` take the rule from
    `agnosai_tool_target_refused`.
  - **A redirect goes through the same gate.** `agnosai_guarded_fetch_hops` takes a hop check, and both of the
    audit's chains use it, or a target check would end at the first 302. `load_testing` follows no redirect.
  - **An admission has a floor:** `agnosai_url_is_admissible` refuses 169.254/16, `fd00:ec2::254`,
    `metadata.google.internal`, `metadata.goog` and any scheme sandhi will not speak, whatever a gate says.
  - `agnosai_url_host` and `agnosai_url_same_host`, so a gate compares what sandhi will connect to and not
    the text of a URL.
- **What a tool measured stays on its task result.** `agnosai_task_result_record_tool_call(r, t, out)` appends
  `tool`, `effect`, `success` and `result` or `error` to `metadata.tool_calls`. The effect is F1's rule 1:
  `none`, it never started; `committed`, it reported success; `unknown`, it may have done part of its work.
  ADR 020's redaction applies under its own switch, to strings and keys only, so a measured number stays
  that number.
- **`agnosai_orchestrator_forget_crew(o, crew_id)`** takes a crew a consumer has read out of the registry,
  and refuses one a runner still holds. agnostic's `_agnostic_crew_retire_a` can stop reaching into
  `AGN_OR_CREWS`.
- `tests/tools_gate.tcyr` and `tests/orch_crew_retention.tcyr`, which run the real tools against a loopback
  server and a real polling consumer on threads. `benches/tools.bcyr` and `benches/orch.bcyr` gain four rows.

### Changed

- **The crew registry evicts oldest-first (ADR 026).** Through 2.2.3 the next submit at 1,000 entries dropped
  every finished crew at once: agnostic's 1,300 unpolled crews at 190/s lost 885, and clients polling every
  crew to its end lost 7 of 4,000. Now it evicts the crews that ended longest ago, down to 900, so a crew
  stays readable until 900 others have ended after it. The marks are over ended crews, so running crews
  cannot shrink the window, and the order is when a crew ended and not when it arrived.
- **bote 3.8.11 → 3.8.15.** `dist/bote-core.cyr` grew by about 4,450 lines of JSON Schema work. agnosai calls no
  bote function, so nothing here changes with it. `cyrius.lock` was regenerated, since `cyrius deps` keeps a
  pin the manifest has moved past until the lock is deleted.
- `tools/native`'s input, output and tool structs each grew by the fields above, and `agnosai_tool_execute_in`
  is now `agnosai_tool_execute_for` with no task.

### Fixed

- **A cancelled crew could be evicted while its work was running**, and its runner's final state then put it
  back. A crew is queued for eviction only once it has stopped.
- `_agnosai_orch_register` published a crew's state and its cancel flag in two steps, so a cancel between them
  was lost. They are published together, and `cancel_crew`'s branch for the opposite order, which could
  never run, is gone.
- A crew whose thread would not start kept its cancel flag and event channel for good. It gives both up.

### Performance

Interleaved A/B against a 2.2.3 build, three rounds of all eleven bench files, medians: **−0.0%**, 208 of 222
rows within ±5%. The one sweep in `bench-history.csv` reads −1.0% against 2.2.3's rows, at a load of 1.9–2.1
against 3.2–3.4, 183 of 222 within ±5%. The trailing-dot fix came after the A/B and touches only the SSRF guard,
so its rows were measured again, five interleaved rounds.

- **What this release costs:** `tool_execute_no_gate` 21 ns, `tool_execute_gated` 26 ns, so a gate costs about
  5 ns before its own callback. `is_safe_url_octal_host` 1,033 → 1,124 ns (+8.8%), the second parse, and
  `is_safe_url_public_host` 989 → 1,003 ns (+1.4%). `orchestrator_new` 2,888 → 3,064 ns (+6.1%), one `vec_new`.
- **Eviction costs nothing a crew can see:** `run_crew_at_registry_cap` 92.5 µs and `run_crew_then_forget`
  91.8 µs, against `run_crew_1_task_sequential` at 92.7 µs on the same build.
- **`GET /api/v1/presets` does a sixth of the work:** `builtin_presets_18` 564.5 µs → `builtin_presets_3`
  95.8 µs, and `preset_to_value_18` 109.7 µs → `preset_to_value_3` 18.1 µs. That is the set shrinking, not a
  faster parser. The rows are renamed, and do not continue the old ones.
- **The rows outside ±5% are not this change.** `crew_runner_10_tasks_parallel_4_{quiet,watched}` read +30–34%,
  and that is B27: the 2.2.3 build alone read 407, 399 and 551 µs over its three rounds, and this one sits at
  its upper mode, with `crew_runner.cyr` untouched. `default_model_premium` +31% and `_capable` −23% move
  opposite ways on unchanged code, as do `otlp_post_url_passthrough` +28% and `route_summarize_simple` −12%.
- ⚠ **Rows added above existing ones move them.** The first sweep had the new `orch.bcyr` rows ahead of the
  crew rows, and `run_crew_10_tasks_parallel_4` read +22% with nothing changed under it. Moved to the end of
  `main` it reads +0.3%, so new rows go last.

### Found, not changed

- **A cyclic crew stays PENDING, with its event channel open** (roadmap B37). Older than this release, and
  `forget_crew` is now a way out of the registry for it.

### Verified

- **The gate:** `check-symbols.sh` (2,818 definitions across 114 files, both targets) → `check-clean.sh` (fmt 227,
  lint 227, doc 115, doctest 1 files; `deps --verify` 119; lib snapshot 113; log lengths; dist) → build → **101
  suites, 8,912 assertions, 0 failed** under `CYRIUS_DCE=1` → coverage 99% (1,660/1,672 fns) → `distlib --all
  --check` → examples → fuzz 4/4 → `cyrius bench` (229 rows). 2.2.3's tree reads 8,748 in the same shell, and
  the +164 is accounted for suite by suite in `state.md`.
- **Every fix was run against the defect it guards.** 29 mutations, each reverting one decision, all re-run
  against the final code, and all 29 fail by name: the registry's identity check, compaction, the flag test, the
  marks over ended crews, the queueing at a finish, a cancel and a failed run, abandoning a crew; the
  chokepoint's refusal, its fail-closed check, the hop check, ADMIT's floor, a stray verdict, redaction of values
  and of keys, the CORS chain, each tool's target check, the registry stamp; the transport error's text and the
  log line's two refusals; both readings of an address; and root dots at the guard and the floor.
  - One first survived: the fail-closed check for a gated call with no input. Its test's gate refused anyway,
    so the check was not what passed it. The test now passes through a gate that lets everything by.
  - ⚠ **One test was disarmed by a later fix, and only the final re-run showed it.** Moving the marks to ended
    crews left `_t_reused_id` at 999 ended, one short of eviction, so it passed for nothing and the identity
    mutation survived. It now crosses the cap and asserts that eviction fired.
  - Three first crashed rather than failed, and one of those was a real defect: `agnosai_tool_target_refused`'s
    first form dereferenced the 0 input its sibling accepts.
- **An independent review of the diff found eight defects, and all eight were confirmed before they were fixed.**
  The SSRF bypass above, reproduced here with a real request landing on loopback; a window that collapsed with
  950 crews running; a crew stranded when its thread would not start; keys missing redaction; two inputs that
  beat the first cut of the log line; a cancelled crew that could never be evicted; a refused target reading
  `unknown`; and a window in registration. One sub-case is documented, not fixed: overlapping runs of one id have
  always shared an entry and a flag.
- **The shipped binary, end to end.** `/ready` says 2.2.4; `/api/v1/presets` lists the three; `/mcp` refuses
  `http://0127.0.0.1:<port>/`, `http://169.0254.169.254/`, `http://localhost./` and `http://foo.internal./`; a crew against a dead gateway answers `LLM error:
  hoosh transport error: CONNECT` with the URL on a WARN line only; a `HOOSH_URL` holding a password logs
  `(withheld)`; SIGTERM exits cleanly.
- **The CI way, on the runner's image.** An `ubuntu:26.04` container ran every `ci.yml` step as an unprivileged
  user from a clean copy of this tree, with the Test step under `CYRIUS_DCE=1` and wasmtime 47.0.3: the toolchain;
  `lib sync --full` and `deps` from an empty cache, resolving bote 3.8.15 from its tag; the symbol check;
  `check-clean.sh`; the DCE build (2,908,008 B, as here); 101 suites, 0 failed; coverage; the example; fuzz and
  `cyrius bench` (229 rows). It reads 8,768 assertions, as the suites that count per environment variable and `sandbox_cx`
  read fewer in a container. The aarch64 binary builds at 6,897,048 B and was not run on the Pi this release.

## [2.2.3] — 2026-11-05

The P(-1) audit and hardening the roadmap scheduled after three language bumps (cyrius 6.6.14 → 6.7.18 over
2.1.8–2.2.1): a whole-tree review rather than another per-move read. It found:
- two guards that could let a suite pass without testing;
- a server that failed to start without saying why;
- a WASM path that could hang a worker past every deadline;
- a stats-block leak;
- a threat model that still described the Rust build and claimed four mitigations this tree does not have.

The release binary is now built with dead-code elimination: x86_64 is 2.9 MB, down from 5.8 MB. There is no
dependency change.

⚠ **Behaviour change:** a WASM tool's input over 64 KiB is refused (below).

### Fixed

- **A server that could not start said nothing about why.** `main` logs "listening on 0.0.0.0:<port>"
  before the loop binds, so a port already in use printed that line and exited 1 with no other output.
  `agnosai_serve` and `agnosai_serve_with_rate_limit` (`src/server/serve.cyr`) now read the failing step and
  errno back with `sandhi_server_last_failure` (sandhi 1.10.10+) and log `server failed`, e.g. `"reason":"bind
  (errno 98)"`. The "listening on" line is kept, because consumers may watch for it.
  `tests/server_serve.tcyr` pins the step names and the round trip (+8).
- **⚠ A WASM guest could hang its worker for good; input over 64 KiB is now refused.** kavach 3.14.2's
  capture writes the whole of stdin before it drains stdout, and checks its deadline only in the drain loop. A
  guest that writes while it reads deadlocked once both pipes filled, measured at 200 KB of input, and
  kavach's timeout never fired.
  - `agnosai_wasm_execute` refuses input over `AGNOSAI_WASM_MAX_STDIN_BYTES` (64 KiB) before anything spawns,
    with an error that says why. 64 KiB is one pipe buffer, the exact bound under which the write cannot block,
    whatever the guest does.
  - Reading-first tools with 64 KiB–1 MiB of input, which worked, are refused too. A visible refusal replaces
    a hang that could not be bounded.
  - `tests/sandbox_wasm.tcyr` (+3): one byte over is refused, and exactly 64 KiB runs.
  - It is filed in kavach (below).
- **`agnosai_rate_limit_total_evicted` leaked majra's stats snapshot**, a 32-byte freelist block per call;
  its siblings all go through `_agnosai_rl_stat`, which frees it. It does too now. `tests/server_rate_limit.tcyr`
  (+1) watches the freelist's carve position: a thousand reads leave it unmoved. Against the old code it moved
  48,000 B.
- **Two test guards that could let a suite pass without testing**, the class behind 2.2.1's two vacuous tests:
  - **The WASM suites** (`sandbox_wasm`, `tools_wasm`) assert both arms of `agnosai_wasm_available()`, so a
    regression in kavach's wasmtime probe would have turned them into tests of the missing-runtime message on a
    host that has wasmtime, CI included. Each now asserts availability when wasmtime sits on a path kavach
    probes (+1 each). With availability forced to 0, both fail.
  - **`sandbox_cx`**'s four `if (cyx == 0) { return 0; }` let a guest that stopped compiling skip its test.
    Each asserts the compile first (+4).
- `src/fleet/relay.cyr` frees majra's relay stats with `relay_stats_free` (majra 2.11.0), and its comment no
  longer says majra has none.

### Changed

- **The release binary is built with dead-code elimination** (`[build] dce = true`; cyrius 6.7.18 compacts
  x86_64 ELF). Native **5,805,816 → 2,897,688 B**. aarch64 is NOP-filled but not compacted, since cyrius has no
  aarch64 compaction yet: 6,632,776 B. The checks before adopting it:
  - The full suite built with `CYRIUS_DCE=1`: 99 suites, 0 failed.
  - The same 24 requests sent to a plain and a DCE server, with ids and timestamps normalised. Covered: health,
    the 405, tools, presets, definitions, approvals, the dashboard, five MCP calls, a crew run and its
    readback, A2A, a tool delete, and `/metrics`. The responses differ only in the order of the tool list, and
    that order already varies between two runs of the same plain binary (B36).
  - `[build] dce` reaches only `cyrius build`. So CI's Test step now sets `CYRIUS_DCE=1`, and tests the shape
    it ships.
- **`cyrius.cyml`'s stdlib lists:**
  - `bench` moved to a new `[test] stdlib` (cyrius 6.7.6), so a production build no longer prepends it. A
    `.bcyr` builds through `cyrius bench`, which CI and `bench-history.sh` already use.
  - `hashmap_fast` is dropped: no caller in `src/`, tests, benches or any dep bundle.
  - `sys` is declared, which bote-core 3.8.11's and sigil's sidecars name; both include it themselves.
  - `assert` **stays**: `src/learning/optimizer.cyr` calls the stdlib's `panic()`, which lives in
    `lib/assert.cyr`. The roadmap's premise that it was test-only was wrong.
  - Native, before DCE: 5,826,992 → 5,805,816 B.
- **`docs/development/threat-model.md` is refreshed against the Cyrius tree.** Surfaces 1–6 still described
  the Rust build: axum, serde, rustls, `Arc<RwLock>`, cargo-audit. Four of their rows claimed mitigations this
  tree does not have, each now marked ⚠:
  - `setrlimit` memory limits on the process tier;
  - `ResourceBudget` stopping cost runaway (only `max_duration_secs` is enforced, roadmap F5);
  - "fleet endpoints behind the auth middleware" (no route reaches the fleet modules);
  - `Arc<RwLock>` fleet state (no fleet type takes a lock).

  New rows cover bayan 1.11.1's duplicate-key refusal, the 128-deep JSON nesting cap, sandhi's 60 s request
  budget, native TLS's nameConstraints (CYRIUS-2026-0042), and the WASM hang above. The accepted risk that the
  process, Python and OCI tiers run unconfined is confirmed and sharpened. kavach's confined backend is bridged
  and tested, but no production tier calls it (new roadmap B35).
- **Upstream gaps filed** in each project's own `docs/development/issues/`, with that project's source paths
  and repros (uncommitted in those repos):
  - kavach `2026-11-05-agnosai-wasm-capture-deadlocks-when-a-guest-writes-while-reading-stdin.md`, with its
    probe and guest under `repros/`;
  - kavach `2026-11-05-agnosai-wasm-backend-has-no-store-limits.md`;
  - sigil `2026-11-05-agnosai-lane-pool-refuses-the-overflow-of-a-burst.md` (below);
  - sigil `2026-11-05-agnosai-rsa-over-4096-bits-cannot-verify.md`;
  - sandhi `2026-11-05-agnosai-server-cannot-receive-a-chunked-request-body.md`.
- **The roadmap:**
  - Your ruling is recorded: `rust-old/` is deleted at 2.3.0 once every Rust porting item is done.
  - The items are inventoried: five portable (B7's spans, B10, B11, B15's `StateStore`, a certificate-format
    JWT key) and three blocked upstream (B5 bhava, RSA over 4096 bits, the WASM store limits). Whether the
    blocked ones are exempt is your call at 2.3.0.
  - New rows: B34 (stale citations), B35 (unconfined process tiers), B36 (tool order), and D8 (`--locked` in
    CI, a policy decision).
  - The 2.2.3 section is removed now that it has shipped.

### Found, not changed

- **B27 cannot be fixed by moving its rows first, so it was tried and reverted.** Moving the four
  `crew_runner_10_tasks_parallel_4_*` rows to the top of `benches/orch.bcyr` gave them a fresh heap. But they
  start the parallel runner's threads, so every row after them ran at the threads-have-existed level that B20
  records. In an interleaved A/B against 2.2.2, about 50 `orch.bcyr` rows read 25–157% slower with no code
  change: `pattern_match_*` +130–157%, `pubsub_*` +32–81%, the scheduler +27–48%. The file is back as 2.2.2
  had it, and B27's row now says the fix is a `.bcyr` of the rows' own.
- **sigil's lane pool refuses a burst.** 100 threads each verifying a valid ECDSA P-256 signature at once gave
  64 accepted and 36 refused, in each of five runs, and 0 lanes held afterwards. Nothing leaks; the overflow of
  a burst fails. On agnosai's outbound TLS that is a failed handshake when more than 64 verify at once. Inbound
  JWT RSA verification takes no lane. Recorded on the roadmap's sigil row, and filed in sigil.
- **The JSON parse cost** (2.2.1, +38–66%) is bayan's alone: each preset and each request body is parsed once.
  D3 keeps `builtin_presets` uncached by the user's decision, so there is nothing agnosai-side to recover.
- **39 of the 60 `lib/<file>:<line>` citations in `src/` comments no longer point at the identifier they
  name** (a 12-line heuristic). An automated rewrite picked the wrong function for some, so it was not applied.
  It is roadmap B34, by hand.
- `CYRIUS_DCE=1` on test builds, `[test] stdlib` and `sandhi_server_last_failure` are adopted (above).
  `--locked` is not, because it changes `CLAUDE.md`'s lock policy; it is roadmap D8.

### Performance

**Flat.** Every `benches/*.bcyr` was built from the 2.2.2 tag and from this tree on the same toolchain, and the
two ran interleaved, alternating which went first. Because `bench` now lives in `[test] stdlib`, which a plain
`cyrius build` does not see, the 2.2.3 side was built from a copy of this tree with `bench` back in
`[deps] stdlib` and DCE off. So the A/B measures the source and manifest changes, not the build mode.

- **The ten files other than `orch.bcyr`** (3 rounds): 137 rows, median −0.2%, 131 within ±5%. The outliers are
  1 ns steps (`noop`, `route_research_complex`), the bimodal `tool_registry_has_50_miss`, and the two
  `fleet_compute_*` rows moving in opposite directions on code unchanged since 2.2.2.
- **`orch.bcyr`**, after reverting the B27 attempt (*Found, not changed*), 3 rounds: 87 rows, median −0.1%, 85
  within ±5%. With the attempt in place, the same file read 25–157% slower on about 50 rows.
- No benchmark covers the changed paths (the serve failure log, the WASM input cap, the eviction-total read),
  and all three run only on an error or a read the benchmarks do not make.
- **The release binary halves** with DCE: 5,805,848 → 2,897,776 B (*Changed*).
- `bench-history.csv` gains 224 rows at 2.2.3 from one unpinned `bench-history.sh` sweep at a 1-minute load of
  3.2–3.4. Against 2.2.2's rows (load 3.8–4.1) they read median −1.3%, 206 of 224 within ±5%. Three sweeps were
  thrown out before it. One had the B27 attempt in place. The other two saw the load climb past 5 (one to
  17.3) while other sessions ran. A sweep is only recorded if the load at its end is below 5.

### Verified

- **The gate:** `check-symbols.sh` (2,791 definitions, both targets) → `check-clean.sh` (fmt 224, lint 224,
  doc 114, doctest 1 files; `deps --verify` 119; lib snapshot 113; log lengths; dist) → build → **99 suites,
  8,746 assertions, 0 failed** → coverage 99% (1,635/1,647 fns) → `distlib --all --check` → examples → fuzz 4/4
  → `cyrius bench` (11 files). The suite also passes built with `CYRIUS_DCE=1`, which is how CI now runs it.
- **Every new check was run against the defect it guards:**
  - the eviction-total leak test against the old code (+48,000 B);
  - the WASM runtime guard with availability forced to 0 (both suites fail);
  - the stdin cap one byte over and at the bound.

  The four cx compile asserts were not mutation-checked, because a failing `cycc_cx` compile cannot be induced
  without breaking the toolchain. Each is a plain `assert(cyx != 0, …)` ahead of the early return it guards.
- **The shipped binary, end to end.** The same 24 requests went to the 2.2.2 release binary and to the 2.2.3
  DCE binary. After normalising the version string, only two things differ, and the per-process hash seed
  varies both between runs of the 2.2.2 binary itself (B36): the order of the tool list, and the key order
  inside a task's `metadata`. A second server on a taken port now logs `"reason":"bind (errno 98)"`; it used to
  say nothing.
- **The CI way, on the runner's image.** An `ubuntu:26.04` container ran every `ci.yml` step as an
  unprivileged user, from a fresh clone with this diff applied, with the Test step under `CYRIUS_DCE=1`. It
  covered the toolchain; `lib sync --full` and `deps` from an empty cache; the symbol check; `check-clean.sh`;
  the DCE build (2,897,776 B, as here); the tests (99 suites, 0 failed); coverage; the example; fuzz and
  `cyrius bench`. That run had the B27 attempt in place. `orch.bcyr` is since restored byte-for-byte to 2.2.2's
  version, and `cyrius bench` builds and runs it.

## [2.2.2] — 2026-11-05

The quick items open on the roadmap:
- three fleet defects the port had reproduced from the Rust line, now fixed (B30);
- the cleanliness gate now lints `tests/` (B31);
- the upstream-gap list re-checked against each project's latest release (B16);
- stale facts in `CLAUDE.md` corrected (B23).

The roadmap is restructured into a release plan: **2.2.3 is a P(-1) audit and hardening** after three language
bumps, and 2.3.x–2.6.x carry the primary work. There is no toolchain or dependency change: cyrius 6.7.18 and
the same eight pins as 2.2.1.

⚠ **Library behaviour changes in `fleet/`** (below). No route reaches these modules, so the wire is unchanged,
and agnostic calls none of them.

### Fixed

- **`fleet/gpu`: allocating again for a task id replaces its allocation** (B30 item 1). The scheduler keys
  allocations by task id, and the oracle's `allocate` ended with an insert that replaced the record while the
  first allocation's memory stayed charged. So `release` could never return it: allocating 5 GB twice for one
  task charged 10 GB and released 5.
  - `agnosai_compute_scheduler_allocate` now releases a task's previous allocation before placing the new one.
  - If the new request cannot be placed, the task holds nothing and the call returns 0, as any failed
    placement does.
  - `tests/fleet_gpu.tcyr` inverts the pinning assertions and adds a resize and a refused replacement (+4).
    The old suite fails two assertions against the new code.
- **`fleet/coordinator`: `max_retries` is the number of retries** (B30 item 2). `task_failed` counted the
  failure and then tested `count < max_retries`, so the default 3 gave two retries, and `max_retries = 1`
  gave none. It tests `<=` now: three retries, then Exhausted on the fourth failure, and `max_retries = 0`
  means no retry.
  - ⚠ This changes what the oracle's own tests pinned (`max_retries = 2` "retries once").
  - `tests/fleet_coordinator.tcyr` crosses every boundary from 0 to 3 (+4). The old suite fails seven
    assertions against the new code.
- **`fleet/topology`: `topology_score` counts distinct linked pairs, so it stays within 0.0–1.0** (B30 item
  3). Its doc promised the fraction of GPU pairs with a high-bandwidth link. The body divided a raw link count
  instead, so two GPUs with three links between them scored 3.0, and on three GPUs the same links read as fully
  connected.
  - The numerator is now the number of distinct unordered device pairs a high-bandwidth link connects: (0,1)
    and (1,0) are one pair, and a link from a device to itself is none.
  - The result is also clamped to 1.0, because link ids are GPU ordinals the inventory does not validate.
  - `tests/fleet_topology.tcyr` (+2). A clamp-only implementation fails two of the new assertions: one pair of
    three GPUs is 1/3, not 1.0.
- **B30 item 4, federation's term rule, is kept and documented as correct.** `declare_coordinator` adopts any
  term that is not stale. That is the leader-election rule. Federation has no vote, so refusing a conflicting
  declaration at the same term would buy nothing: a peer could declare at term+1. `src/fleet/federation.cyr`
  says so in place, and `docs/development/threat-model.md` surface 4 gains the row "a peer advancing the
  coordinator term". The decision is under the roadmap's *Settled decisions*.
- `src/server/auth.cyr`'s comment on the JWT key ceiling cited sigil's size check at `lib/sigil.cyr:17608`; it
  is at `:21832` in sigil 3.13.15.

### Changed

- **`scripts/check-clean.sh` lints `tests/`** (B31). fmt covered the 99 suites and lint did not, so a test line
  over 120 characters or an untracked deferral passed the gate: 68 findings across 19 suites at 2.2.1. The fixes
  are layout only. With whitespace and the markers stripped, every touched file matches 2.2.1 except one reworded
  header comment.
  - The 42 WASM module byte-table rows in `sandbox_wasm` and `tools_wasm` are split four `store8` calls a row.
  - 18 lines carry `#skip-lint`: literals that cannot be wrapped without changing their bytes (hex vectors,
    embedded Python and cx programs, JSON bodies, a raw request), and four deferral-word false positives such
    as "not yet completed".
  - Seven doubled blank lines are removed.
  - The lint count goes from 125 files to 224.
- **The upstream-gap list was re-checked** against bayan 1.11.1, sigil 3.13.15, sandhi 1.13.7 and kavach 3.14.2
  (B16), each with a probe:
  - bayan's quoted-scalar escapes are closed (since 1.8.0).
  - Its other YAML refusals are a declared non-goal upstream.
  - sigil's 4096-bit RSA ceiling, sandhi's 501 on a chunked request body and kavach's missing WASM store-limit
    options are each still open and ready to raise.
  - ⚠ **Found:** what the roadmap called kavach's "guest stdin over 64 KiB" is a deadlock. Its capture writes
    the whole stdin before it drains stdout. A WASM guest that writes while it reads hung at 200 KB of input,
    and kavach's timeout never fired. A guest that reads first and then writes works at 200 KB. It is recorded
    under B9 and B16 with a mitigation for agnosai, and drafting the kavach filing is a 2.2.3 input. Nothing in
    this release changes it.
- **`CLAUDE.md`** (B23):
  - Its consumers line named daimon, which has no agnosai dependency. It now names agnostic (the full bundle)
    and thoth (the guard profile).
  - Its `rust-old/` lines say the deletion is owed and waits on the user's OK, and that history stays reachable
    "through the last tag that carries it" instead of "up to 2.1.0".
  - It described `roadmap.md` as "milestones through v1.0".
  - `docs/development/state.md`'s *Consumers* is corrected the same way.
- **`docs/development/roadmap.md` is restructured around a release plan:**
  - 2.2.3: a P(-1) audit and hardening, with the inputs the three toolchain moves left behind.
  - 2.3.x: the tool-calling harness (F1, B33).
  - 2.4.x: the orchestration contract (F3, F5 with B6, F9, F2).
  - 2.5.x: durable execution (F4).
  - 2.6.x: protocol and server currency (F8, B8, B7).

  Finished sections are removed as the file's own rule says: the 6.6.15 pin-move analysis, the cyrius 6.6.16 and
  6.6.17 notes, and the closed kavach row. Every one stays readable with `git show 2.2.1:docs/development/roadmap.md`.
  The sigil row is rewritten for sigil 3.13.14's lane pool. Read at this release, agnosai's outbound TLS
  reaches only the scoped entry points, which refuse when all 64 lanes are held. It never reaches the
  process-ending sticky claim. A probe is a 2.2.3 input.

### Performance

**One cost, and it is the GPU fix's.** The only compiled change is `src/fleet/`, so `benches/fleet.bcyr` was
built from the 2.2.1 tag and from this tree on the same toolchain. The two ran interleaved for 5 rounds,
alternating which went first:

| benchmark | 2.2.1 | 2.2.2 | change |
|---|---|---|---|
| `fleet_compute_allocate_8dev` | 573 ns | 643 ns | +12.2% |
| `fleet_compute_release_realloc_8dev` | 411 ns | 479 ns | +16.5% |

- Both are the lookup `allocate` now makes to release a task's previous allocation, about 70 ns. That is the
  price of not leaking it, on a path taken once per task placement.
- The other 14 fleet rows are within ±1%, including the topology-based ranking and placement rows.
- `bench-history.csv` gains 224 rows at 2.2.2 from one unpinned `bench-history.sh` sweep at a 1-minute load of
  3.8–4.1. Against 2.2.1's rows (load 2.5–4.4) they read median +2.5%, 213 of 224 within ±5%. The two allocate
  rows read 565 → 637 ns and 400 → 481 ns, as in the A/B. A first sweep, during which the load climbed from 5.0
  to 7.2, read median +7.0% with 48 of 224 within ±5%. Its rows were removed rather than recorded, since the
  only compiled change is two fleet functions.

### Verified

- **The gate:** `check-symbols.sh` (2,788 definitions, both targets) → `check-clean.sh` (fmt 224, **lint 224**,
  doc 114, doctest 1 files; `deps --verify` 119; lib snapshot 113; log lengths; dist) → build → **99 suites,
  8,728 assertions, 0 failed** → coverage 99% (1,635/1,647 fns) → `distlib --all --check` → examples → fuzz 4/4
  → `cyrius bench`. The suite passed at a 1-minute load of 15.
- **Each fix was checked against its old tests.** The 2.2.1 suites for gpu, coordinator and topology, built
  against the new code, fail exactly the assertions that pinned the old behaviour: 2, 7 and 1. A clamp-only
  `topology_score` fails two of the new assertions.
- **The binaries** are the same sizes as 2.2.1 (5,826,992 B native, 6,698,984 B aarch64), since `main` does not
  reach the fleet code. The native binary answers `GET /ready` with `"version":"2.2.2"`; a `DELETE /health` is
  a 405 with `Allow: GET`; SIGTERM shuts down gracefully; no startup line carries a NUL.
- **The CI way, on the runner's image.** An `ubuntu:26.04` container ran every `ci.yml` step as an
  unprivileged user, from a fresh clone with this diff applied: the toolchain, `lib sync --full` and `deps`
  from an empty cache, the symbol check, `check-clean.sh` with lint at 224 files, the build, the tests (99
  suites, 0 failed), coverage, the example, fuzz and `cyrius bench`.

## [2.2.1] — 2026-11-05

Cyrius **6.7.18**, and every `[deps.*]` tag on its latest release. Every pin inside those tags names
a 6.7.18 fold, so unlike 2.2.0 nothing is held back and no pin is off its fold. Three fixes ride along:
the guard bundle, which 6.7.18's `distlib` regenerated with a requirement missing; a lane-race test
that a sigil change had left checking nothing; and the cx suite, whose guest tests 6.7.18's tarball
made run on CI for the first time.

⚠ **Wire-visible**, from the toolchain: a JSON body that repeats a key, or has a number with a leading
zero, is now **400 "malformed JSON body"**, and a JWT whose header or claims do either is **401**
(below).

### Changed

- **Cyrius pin `6.7.9` → `6.7.18`.** The re-provisioned `lib/` (113 files) moves the folds sandhi
  1.10.9 → 1.13.7, sakshi 2.5.8 → 2.5.10, patra 1.16.0 → 1.16.6, sigil 3.13.11 → 3.13.15, sankoch
  2.8.3 → 2.8.9 and bayan 1.5.13 → 1.11.1, each byte-identical to its tag's `dist/` bundle. Of the
  toolchain notes the build printed at 2.2.0, sigil's static-array warning is gone and static data
  falls 1,026,656 → 725,456 B. What reaches agnosai:
  - ⚠ **bayan 1.11.1's JSON parser refuses a duplicate key and a leading zero** (`{"a":1,"a":2}`,
    `01`, `-01`). Every JSON route parses its body with it, so such a body is now 400 "malformed
    JSON body" where 2.2.0 parsed it. Measured on `POST /api/v1/approvals`: the duplicate-key and
    leading-zero bodies were 422 on 2.2.0, past the parser to the field checks, and are 400 on 2.2.1.
    The JWT header and claims go through the same parser (`src/server/auth.cyr:635`, `:652`), and a
    parse failure is `HTTP_UNAUTHORIZED`, so a token that repeats a key is refused. That is the
    hardening: a duplicate key is how two JSON parsers come to disagree about one token.
  - **bayan's YAML** (definitions loaded from file, `src/definitions/loader.cyr`) now decodes the
    escapes in a double-quoted scalar (`"x\ny"` is a real newline) and accepts `''` in a
    single-quoted one, which used to be "malformed quoted scalar".
  - **Outbound native TLS** (the remote registry, the AGNOS and security-audit tools, guarded fetch,
    hoosh): nameConstraints are enforced (CYRIUS-2026-0042); the TLS 1.2 client keeps the server's
    intermediates, so a chain that failed `TLS_ERR_CERT_INVALID` may now verify; a 33rd KeyUpdate
    with no data between is refused; secrets are wiped on close. ChaCha20-Poly1305's lane aliasing
    (CYRIUS-2026-0040) reached agnosai only past 63 concurrent crypto threads.
  - **sandhi 1.13.7:** `sandhi_server_run_pooled` (`src/server/serve.cyr:798`) waits up to 5 s for
    its workers before it accepts, and logs WARN "worker pool degraded" if fewer start. The client
    drops a response header line that contains a NUL. No server status, timeout or default changes.
  - **`cyrius tests` is gone** (6.7.12; "Unknown command"). CI runs `cyrius test`. The procedures in
    `docs/development/state.md` now say `cyrius test tests`.
  - **The compiler's output changes** at 6.7.11, 6.7.13, 6.7.14 and 6.7.17, on identical inputs. What
    reaches agnosai is 6.7.14's constant folding of a const name on the right (`src/server/router.cyr:391`,
    `:416`) and its dropped startup stores for constant-initialised globals (15,392 B less code). The
    rest touch derive code agnosai never runs.
- **Every `[deps.*]` tag moves to its latest release:**

  | dep | from | to | what reaches agnosai |
  |---|---|---|---|
  | `ai-hwaccel` | 2.4.2 | **2.5.6** | ⚠ different numbers (below) |
  | `kavach` | 3.14.0 | **3.14.2** | on aarch64, the cx tool's namespace confinement now runs instead of refusing |
  | `sigil` | 3.13.11 | **3.13.15** | the 6.7.18 fold. An RSA public key's DER walks are bounds-checked, so a malformed JWT key is refused (`AGNOSAI_JWT_KEY_BAD`). Crypto lanes come from a pool while in use, so `crypto_bank_set` does nothing (*Fixed*) |
  | `bote` | 3.4.10 | **3.8.11** | nothing: `src/` calls no bote symbol, and none of its new ones collides. Its sidecar names `sys`, which it includes itself |
  | `majra` | 2.12.0 | **2.13.0** | nothing: `ratelimit_*` and the relay are byte-identical, so B4's sweep is unchanged |
  | `tyche` | 1.2.0 | **1.2.2** | nothing: `rng_uniform` gives the same bits |

  Through bote, libro moves 2.11.0 → **2.11.3**; `src/` calls none of it. samay 1.5.1, kavach's
  optional dep, is not vendored, since agnosai enables no features.

  ⚠ **ai-hwaccel 2.5.6 returns different numbers** from what agnosai's wrappers hand back.
  `estimate_training_memory` (`src/core/resource.cyr:857`) counts full, DPO, RLHF and distill
  optimizer state at 7x the base instead of 2x. A 7B full fine-tune reads 117.4 GB, against 52.2 GB.
  LoRA is unchanged. `reg_plan_sharding` (`src/fleet/coordinator.cyr:349`) is rewritten:
  - tensor parallelism needs one device kind;
  - pipeline layers split by memory;
  - tokens/s depends on model size;
  - a model that fits nowhere returns `fits = 0` and prints a WARN on stderr.

  `reg_suggest_quant` (`src/llm/router.cyr:246`) counts every AI ASIC, not just Gaudi. In a container,
  `registry_detect` caps the CPU profile's memory at the cgroup limit, and each detection leaks 40 KB
  instead of 1.28 MB. No production path in `src/` calls these wrappers; they are API for
  consumers, and every test of them still passes.
- **`cyrius.lock` was regenerated from empty: 119 files, 8 commit pins**, each matching its tag on
  GitHub (`git ls-remote`).

### Fixed

- **6.7.18's `distlib` regenerated the guard bundle with a requirement missing.** Its sidecar verify
  credited `_uc_decode_utf8`, which `src/server/output_filter.cyr:472` calls, to a named dep.
  bayan 1.11.1 now includes `lib/unicode` itself, and a dep brings bayan. So it dropped `unicode` from
  both sidecars. `dist/agnosai-guard.cyr` carries no named dep, so it came out with an empty
  requires block.
  - Tested with a consumer that vendors only the guard bundle and declares a core stdlib, as thoth
    does. The 2.2.0 bundle builds. The regenerated one fails: "undefined function
    '_uc_decode_utf8' … defined by stdlib leaf 'unicode'".
  - Fixed with the remedy the cyrius guide gives for a leaf the verify misattributes: an `include
    "lib/unicode/_decode.cyr"` in `src/server/output_filter.cyr`, the first `lib/` include in `src/`.
    distlib keeps a bundled module's `lib/` includes as sidecar leaves, so both sidecars list
    `unicode/_decode` again. Includes are include-once by spelling, so agnosai's own builds skip the
    line, and the binary is unchanged. The same consumer then builds, at 154,240 B against 478,856:
    one file of the family instead of all seven.
  - `math` also left the base sidecar. That is consistent: bayan 1.11.1 includes it, and a
    full-bundle consumer resolves bayan through ai-hwaccel. It is not changed.
- **`tests/server_auth_lane_race.tcyr`'s pinned arm had stopped pinning.** It put two threads on one
  crypto lane with `crypto_bank_set(1)`, which sigil 3.13.14 made a no-op, so the RSA verify guard
  became a second copy of its control arm. It passed and tested nothing.
  - It uses `_crypto_lane_alias(1)` now, which sigil keeps, marked "TESTS ONLY", for the lane-race
    tests.
  - Each worker records the lane it holds, and main asserts both hold lane 1 (+2). With
    `crypto_bank_set` back, both assertions fail ("got 0, expected 1").
- **`tests/sandbox_cx.tcyr` ran its guest tests on CI for the first time and failed 7 of them.** The
  cyrius 6.7.9 release tarball shipped `cxvm` but not `cycc_cx`, so on every runner the suite found
  no compiler and each execution test returned before asserting anything. 6.7.18's tarball ships
  both, so they ran in this release's `ubuntu:26.04` CI replica, and they met the bridge's
  fail-closed rule. The cx policy demands a network namespace. Unprivileged, that needs a new user
  namespace, which docker's seccomp profile and Ubuntu's AppArmor restriction both refuse. kavach's
  child then exits 123 (`SPAWN_EXIT_NS`) before cxvm starts. The tests measured that refusal and
  read it as a broken guest. The failures had nothing to do with the move itself: the 2.2.0 suite
  with 6.7.9's tools fails the same 7 in the same container.
  - ADR-006's acceptance test passed there for the wrong reason: it asserts the guest's `open` code
    is ≥ 100, and 123 is.
  - The seven guest tests now take `_t_cx_have_sandbox()`, which asks kavach's own
    `spawn_namespaces_available` with kavach's own flags for this policy (`_spawn_ns_flags`). On a
    host that can confine, nothing changes: 87 assertions, as before.
  - On one that cannot, `_t_cx_fails_closed_without_namespaces` asserts the refusal in their place.
    The guest, which would print a marker and exit 42, must not run, and no fallback may run it. The
    child's exit must be one of kavach's two namespace-stage codes: `SPAWN_EXIT_NS` (123) where the
    `unshare` itself is refused, as in docker, and `SPAWN_EXIT_IDMAP` (118) where the namespace is
    created but its id maps are refused. The suite's final check insists that every guest test this
    host could not run was covered by it. In the container: 68 passed, 0 failed, as root or not.
  - Mutation-checked with the audit's mutation, an unconfined `persistent_spawn_confined` in place of
    `_ns`. In the container the fail-closed test fails ("got 42, expected 123"), and on a host with
    namespaces the uid test fails as it did.
  - **GitHub's `ubuntu-26.04` runner does not grant them either, and it refuses at the other step.**
    Ubuntu's AppArmor restriction lets an unprivileged process create the user and network namespaces,
    then refuses the id maps. The fix's first version demanded 123, and the first 2.2.1 push to
    `main` failed CI on "got 118, expected 123". That is kavach's own case for 118: "a CI runner
    already inside a restricted user namespace creates one happily and then cannot write uid_map".
    `_t_cx_host_confines` probes both steps, so a host that takes this arm refuses at one of the two.
  - Checked in four places: this host (namespaces work: 87, as before); an unmapped user namespace
    here and a default docker container (123: 68 each); and docker with seccomp off, where the
    container does get namespaces and all 87 run. The 118 path itself is checked only by GitHub's
    runner, since this host has no AppArmor.

### Performance

**⚠ JSON parsing is 38–66% slower: bayan 1.11.1's hardened parser. Everything else is flat.**
Measured as at 2.2.0: every `benches/*.bcyr` was built from the 2.2.0 tag on cyrius 6.7.9 and from
this tree on 6.7.18, and the two ran interleaved, alternating which went first, for 3 rounds of all
eleven files. **All 224 benchmarks: median +0.3%, 199 within ±5%.** A third build, 2.2.0's source
and deps on the 6.7.18 toolchain, then ran interleaved with both for 5 rounds of the seven files
holding the movers. That splits the toolchain from the dep moves:

| benchmark | 2.2.0 | 2.2.0 source, 6.7.18 | 2.2.1 | cause |
|---|---|---|---|---|
| `resource_budget_from_json` | 1,660 ns | 2,752 ns (+65.8%) | 2,746 ns (**+65.4%**) | bayan's parser |
| `hw_inventory_from_json_8dev` | 16,538 ns | 27,070 ns (+63.7%) | 26,959 ns (**+63.0%**) | bayan's parser |
| `agent_from_json` | 7,701 ns | 12,150 ns (+57.8%) | 12,226 ns (**+58.8%**) | bayan's parser |
| `builtin_presets_18` | 381.0 µs | 592.0 µs (+55.4%) | 592.6 µs (**+55.5%**) | bayan's parser |
| `load_preset_from_json_5a` | 19,223 ns | 28,171 ns (+46.5%) | 28,358 ns (**+47.5%**) | bayan's parser |
| `crew_from_json_10x10` | 171.0 µs | 251.6 µs (+47.1%) | 251.2 µs (**+46.9%**) | bayan's parser |
| `task_from_json` | 8,726 ns | 12,137 ns (+39.1%) | 12,068 ns (**+38.3%**) | bayan's parser |
| `durable_deserialize_crew_state` | 2,182 ns | 3,056 ns (+40.1%) | 3,007 ns (**+37.8%**) | bayan's parser |
| `route_mcp_initialize_global` | 8,871 ns | 10,448 ns (+17.8%) | 10,608 ns (**+19.6%**) | the body's parse |
| `route_approvals_post_global` | 5,670 ns | 6,344 ns (+11.9%) | 6,348 ns (**+12.0%**) | the body's parse |
| `auth_jwt_key_prepare` | 10,768 ns | 12,284 ns (+14.1%) | 12,233 ns (**+13.6%**) | sigil's DER walks |

- **Every one is the toolchain**: the toolchain-only build already reads it, so no dep move
  contributes. The toolchain reader then held the compiler fixed and swapped only the stdlib
  snapshot, and the JSON rows moved the same way. That puts them on bayan 1.11.1, which reads
  through bounds-checked slices and now refuses duplicate keys (see *Changed*); bayan's own notes
  put the cost at "~1.5x". `auth_jwt_key_prepare` is sigil 3.13.15's bounds-checked RSA key walks.
  Both are hardening of the parsers an unauthenticated request reaches first, so they are kept.
  In absolute terms, a crew body of 10 agents and 10 tasks parses in 251 µs, and the 18 built-in
  presets load once at startup in 0.59 ms.
- **Placement, not claimed either way:** `default_model_capable` +28% and `default_model_premium`
  −27%, the same pair moving in opposite directions as at 2.1.8. `otlp_ring_drain_16` (+6.2%) and
  `scheduler_enqueue_100_prebuilt` (+8.5%) are flat in the toolchain-only build (−0.2%, +0.8%) and
  touch no dep that moved. `tool_registry_has_50_miss` is bimodal again.
- **`tool_registry_list_{50,500}` +7–8%**, of which about 5.5% is already in the toolchain-only build.
- `bench-history.csv` gains 224 rows at 2.2.1 from one unpinned `bench-history.sh` sweep, started
  once the 1-minute load fell below 5 (4.4 at the start, 2.5 at the end). Against 2.2.0's rows, taken
  at a load of 3.9–4.6, they read median −1.7%, 187 of 224 within ±5%. The JSON rows above are among
  those outside it.

### Verified

- **The gate**, in CI's order: `cyrius lib sync --full` (113 files) → `deps` (119 locked, 8 commit
  pins) → `check-symbols.sh` (2,787 definitions, both targets) → `check-clean.sh` (fmt 224, lint
  125, doc 114, doctest 1 files; `deps --verify` 119; lib snapshot 113; log lengths; dist) → build →
  **99 suites, 8,718 assertions, 0 failed** → coverage 99% (1,635/1,647 fns) → `distlib --all
  --check` → examples → fuzz 4/4 → `cyrius bench` (11 files, 224 benchmarks).
- **Assertion counts are unchanged by the move.** Each suite of 2.2.0's tree, built on its own pin and
  run in the same shell, reads 8,716 in total. The only suite that differs is
  `server_auth_lane_race`, +2 for the lane preconditions. 2.2.0's recorded 8,718 came from another
  environment.
- **The binaries.** Native **5,826,992 B** (2.2.0: 5,380,856). The growth is unreachable code: the
  DCE note reads 2,930,627 dead bytes, against 2,401,264. aarch64 **6,698,984 B** (6,097,136). The
  native binary answers `GET /ready` with `"version":"2.2.1"`; a `DELETE /health` is a 405 with
  `Allow: GET`; SIGTERM shuts down gracefully; no startup line carries a NUL. The aarch64 binary was
  cross-built and not run. `CYRIUS_DCE=1` now compacts the native binary to 2,898,352 B. That build
  is not adopted, because it is untested.
- **Every dep tag exists on GitHub** (`git ls-remote`) at the commit the lock pins, and the cyrius
  6.7.18 release carries the `x86_64-linux` tarball CI's `install.sh` fetches.
- **The guard profile, from the consumer's side.** A project that vendors only
  `dist/agnosai-guard.cyr` and declares a core stdlib builds against it. Without the `include` in
  `output_filter.cyr`, it does not (*Fixed*).
- **The CI way, on the runner's image.** An `ubuntu:26.04` container ran every `ci.yml` step in
  order, as an unprivileged user, from a fresh clone with this diff applied. That covered the
  `install.sh` toolchain at 6.7.18; `lib sync --full` and `deps` from an empty dep cache with no
  sibling checkouts; the symbol check; `check-clean.sh`; the build (5,826,992 B, as here); wasmtime
  47.0.3; 99 suites, 0 failed; coverage; the example; fuzz; and `cyrius bench`. The run before the cx
  fix failed `sandbox_cx` 7 times (*Fixed*), and the run after it passed every step. The replica
  is docker, so it refuses at the `unshare` (123). GitHub's runner refuses at the id maps (118),
  which the replica could not show, and the first push failed CI on exactly that.

## [2.2.0] — 2026-11-04

Cyrius **6.7.9**, every `[deps.*]` tag on its release on the 6.7.9 line, and the CI and release
workflows on the latest stable GitHub Actions. kavach 3.14.0 closes the limitation 2.1.8 recorded:
on a host whose coreutils are uutils (Ubuntu 25.10+), a process-isolated tool that names one now
runs. majra 2.12.0's force-evict makes the rate limiter's 4,096-key cap hold at any rate (roadmap
B4). Two test fixes ride along. `rust-old/` is still present: this release does not carry the
deletion the 2.1.0 notes schedule either.

### Changed

- **Cyrius pin `6.6.20` → `6.7.9`.** The re-provisioned `lib/` (113 files) moves the folds sandhi
  1.10.8 → 1.10.9, sakshi 2.5.7 → 2.5.8, patra 1.15.2 → 1.16.0, sigil 3.13.10 → 3.13.11, sankoch
  2.8.1 → 2.8.3 and bayan 1.5.12 → 1.5.13. Each is byte-identical to its tag's `dist/` bundle. The
  build prints the same toolchain notes as 2.1.8 and nothing new. Read against this tree, 6.7.0–6.7.9
  changes nothing agnosai sends: no HTTP status, header or timeout moves on Linux. sandhi 1.10.9's
  accept and pool changes are macOS and Windows only; on Linux `sandhi_server_run_pooled`
  (`src/server/serve.cyr:798`) runs as before. What does reach agnosai:
  - **`sha256()` wipes its context** (sigil 3.13.11), about 20 ns a call, with identical output:
    `src/server/auth.cyr:468-469` and `src/orchestrator/audit.cyr:189`.
  - **A child the stdlib's capture forks starts with SIGPIPE and SIGXFSZ at their defaults and an
    empty signal mask** (6.7.9). kavach's capture reaches it (`lib/kavach.cyr:454`). agnosai's own
    spawner (`src/sandbox/spawn.cyr`) does not use that path and already resets SIGPIPE itself.
  - **`cyrius tests` is deprecated** (6.7.6) and goes in the next cyrius release. CI already runs bare
    `cyrius test`. `README.md`, `CONTRIBUTING.md` and `docs/guides/getting-started.md` now say
    `cyrius test tests`.
  - **A `path` beside `git` + `tag` applies only in local mode** (`--local` / `CYRIUS_LOCAL`, 6.7.6).
    agnosai's are commented out, so nothing changes: a local `cyrius deps` writes the same 8-pin lock
    CI resolves.
  - **cyrius renumbered its security advisories** (6.7.6). It kept 35 of its 104 `CVE-NN` ids as real
    vulnerabilities, renamed to `CYRIUS-2026-NNNN`, and withdrew the rest as bugs or hardening items.
    Earlier entries here keep the ids they were written with. Those that were cited map as follows:
    CVE-68 → CYRIUS-2026-0023, CVE-73 → 0024, CVE-74 → 0025, CVE-75 → 0026, CVE-78 → 0028, and
    CVE-100 → 0034. CVE-21, -69, -70 and -71 are withdrawn as hardening items.
- **Every `[deps.*]` tag moves to its release on the 6.7.9 line:**

  | dep | from | to | what reaches agnosai |
  |---|---|---|---|
  | `kavach` | 3.13.3 | **3.14.0** | ⚠ the pinned exec runs uutils (below) |
  | `majra` | 2.9.3 | **2.12.0** | `ratelimit_evict_to` (roadmap B4, unblocked, not adopted); `relay_msg_release` is atomic and refuses a second release; `ratelimit_check` stamps a last-seen clock |
  | `bote` | 3.3.17 | **3.4.10** | nothing: `src/` calls no bote function, and none of its 69 new symbols collides |
  | `sigil` | 3.13.10 | **3.13.11** | the 6.7.9 fold (above) |
  | `tyche` | 1.1.1 | **1.2.0** | the version header only |
  | `ai-hwaccel` | 2.4.2 | 2.4.2 | unchanged: there is no ai-hwaccel release on 6.7.9 (2.4.2 pins 6.6.20, 2.5.0 pins 6.7.18), and kavach 3.14.0 and samay 1.2.0, both on 6.7.9, pin 2.4.2 too |

  Through bote, libro moves 2.10.8 → **2.11.0**; its bundle differs only in the version line. Two pins
  inside the new tags are off the 6.7.9 folds, and the fold wins both. libro 2.11.0 declares sigil
  3.13.12 (`cyrius deps`: "3.13.12 (wanted by libro) not used; 3.13.11 (the root) resolved first"), and
  ai-hwaccel 2.4.2 declares bayan 1.5.12.

  ⚠ **kavach 3.14.0 runs uutils coreutils.** 3.13.x execed a pinned program with
  `execveat(AT_EMPTY_PATH)`, which hands it `/dev/fd/N` as its path, and uutils take their utility
  name from that path. So on Ubuntu 25.10+ every coreutils program a process-isolated tool named
  exited 1 with no output (2.1.8's *Fixed*, last item). 3.14.0 execs `/proc/self/fd/N` first, once it
  has checked procfs, the pinned dev/inode and that the file is not a `#!` script. **A tool that
  failed on such a host now runs.**
- **`cyrius.lock` was regenerated from empty: 119 files, 8 commit pins**, each matching its tag on
  GitHub (`git ls-remote`).
- **The workflows run the latest stable GitHub Actions**, each still pinned by commit SHA:
  `actions/checkout` v4 → **v7.0.1**, `actions/upload-artifact` v4 → **v7.0.2**,
  `softprops/action-gh-release` v2 → **v3.0.3**. All three now run on Node 24, which needs a runner
  ≥ 2.327.1 (GitHub-hosted runners have it). No input these workflows pass changed. checkout v7's
  refusal to check out a fork's PR under `pull_request_target` / `workflow_run` does not apply, since
  neither event is used. The pin comments cited cyrius's CVE-21, now withdrawn, and name the
  release-integrity hardening item instead.

### Fixed

- **The rate limiter's key cap holds at any rate (roadmap B4).** Since majra 2.8.1,
  `ratelimit_evict_stale` skips a bucket that has not refilled to burst. So at a strict rate, a client
  minting a fresh `X-Forwarded-For` per request kept every sprayed bucket out of reach of both pressure
  rungs, and the 4,096-key cap held only as "one refill interval of keys". A 200,000-key spray at
  1 req/s peaked at **83,199** keys on 2.1.8, and every 256th request walked that map whole.
  - `_agnosai_rl_maybe_sweep` (`src/server/rate_limit.cyr`) now has a third rung, majra 2.12.0's
    `ratelimit_evict_to`. It runs only when the two lossless rungs leave the map over the cap, and
    trims it to the new `AGNOSAI_RL_TRIM_KEYS` (3,072) by least-recently-seen. The target is below the
    cap because the call selects over every live key under the limiter's lock: this way it runs about
    once per five sweeps during a spray instead of every sweep. The peak is the same either way.
  - The same spray now peaks at **4,352**, the cap plus one sweep interval, at both 1 req/s and
    100 req/s (2.1.8: 83,199 and 5,284).
  - ⚠ **The trim is lossy, as the old zero rung was before majra 2.8.1.** An evicted key that had
    spent tokens gets a fresh burst at its next check. It ranks by last-seen, which every check stamps,
    refused ones included. So the sprayed one-request keys go first, and a client being metered goes
    last: spraying does not reset the sprayer's own limit. It runs only above the cap, which only a
    flood of distinct keys reaches.
  - `tests/server_serve.tcyr` (+9), two strict-rate tests:
    - At 1 req/s, a fresh key per request stays within the cap plus one sweep, and the trims reclaimed
      what the cap kept out.
    - A drained client that keeps sending through a spray stays refused through every trim, and
      after it.

    Removing the rung fails three assertions. Trimming to 0 (evict everything) fails two, as does
    evicting in slot order (5 runs of 5).
- **`tests/telemetry_otlp.tcyr`'s thread-count assertions raced a correct join.** They counted
  `/proc/self/task` entries. `thread_join` returns once the kernel clears the thread's tid in
  `exit_mm`, but the task stays listed until `release_task` at the end of `do_exit`, and the exit in
  between is preemptible. This release's first full run, at a load average of 10, failed two of them
  ("got 2, expected 1"). The race predates the move. Under 24 copies in parallel, 2.1.8's suite on
  6.6.20 failed 22 runs of 72 and this tree's old suite 27 of 72.
  - The suite now counts **live** threads, the entries whose stat flags lack `PF_EXITING`.
    `do_exit` sets that flag before `exit_mm`, so a thread still listed after its join always
    carries it. 0 runs of 72 failed under the same load.
  - It still catches B15's regression. With `stop`'s `thread_join` removed, the ⭐ assertion and
    two more fail on every run (3 of 3), because a thread nobody joined is still sleeping in its
    poll loop.
- **`tests/sandbox_kavach_bridge.tcyr`'s payload header** described kavach's exec as `execveat` /
  `/dev/fd/9`, which is 3.13.x. It now says 3.14.0 execs `/proc/self/fd/N`.

### Added

- **`tests/sandbox_kavach_bridge.tcyr` (+3): the host's own `/bin/echo` through the bridge.** The
  suite's other executions use its own payload so that they test the bridge and not the host. This
  one pins the production path that payload avoids: a tool naming a host program. On a GNU host it
  passes either way. In `ubuntu:26.04` it passes on kavach 3.14.0, and against 3.13.3 two of its
  three assertions fail.

### Performance

**Flat overall: three rows move and are explained, one is a reversal of 2.1.8, and B4's spray is
3–4x cheaper.** The host was
shared (a 1-minute load of 2–5), so, as at 2.1.8, every `benches/*.bcyr` was built from the 2.1.8
tag on cyrius 6.6.20 and from this tree on 6.7.9. The two binaries ran interleaved, alternating which
went first: 3 rounds of all eleven files, then 5 more of the six holding the movers. Medians:

- **All 223 benchmarks: median +0.0%, 206 within ±5%.** In the six re-run files: median +0.0%, 174
  of 181 within ±5%.
- **What moved, and why.** A third build, 2.1.8's source and deps on the 6.7.9 toolchain, splits
  the toolchain from the dep moves. Interleaved with the other two for 5 rounds:

  | benchmark | 2.1.8 | 2.1.8 source, 6.7.9 | 2.2.0 | cause |
  |---|---|---|---|---|
  | `agnos_form_encode_52b` | 1,352 ns | 1,193 ns (−11.8%) | 1,177 ns (**−12.9%**) | the compiler |
  | `replay_buffer_push_1000cap_full` | 6,154 ns | 7,061 ns (+14.7%) | 7,163 ns (**+16.4%**) | the compiler |
  | `route_approvals_global` | 3,898 ns | 3,905 ns (+0.2%) | 4,398 ns (**+12.8%**) | placement |
  | `route_approvals_arena` | 3,690 ns | 3,680 ns (−0.3%) | 4,168 ns (**+13.0%**) | placement |

  - **The compiler's rows:** the stdlib code they run is the same in 6.6.20 and 6.7.9. `math`,
    `str`, `vec` and `alloc` differ in comments only, apart from `f64_parse`, which neither calls.
    `agnos_form_encode_52b` is the row 2.1.8 recorded at +15% (1,180 → 1,357 ns) from the compiler,
    so 6.7.9 gives most of that back.
  - **The approvals rows are placement:** the toolchain-only build reads ±0.3%. The route calls only
    `hashmap`, `sync` and `bayan`, which are byte-identical between that build and this one, and
    agnosai's source is identical apart from the version string. What differs is the size of the
    dep bundles around it in the binary. Not claimed as a regression in agnosai's code.
- **Noise:** `tool_registry_has_50_miss` read −20% in both the 3-round and the 5-round run (113 →
  91 ns), then −1.1% in the three-way run, where all three builds read 91–92 ns: the 2.1.8 side was
  bimodal. `noop` (2 → 3 ns) and `route_research_complex` (9 → 10 ns) are 1 ns steps.
- **New: `rate_limit_spray_strict_rate`** (`benches/server.bcyr`, B4) sends a sustained fresh-key
  spray at 1 req/s through the request path, sweep included, in the over-cap steady state. It reads
  **2.97 µs** a check. Built without the new rung, it reads 9.5–11.5 µs over three runs, and that
  side keeps climbing the longer the spray runs, because its map is unbounded. The 200,000-key spray
  that roadmap B4 measures costs 2,973 ns a check here, against 20,299 ns on 2.1.8, where the map
  reached 83,199 keys.
- `bench-history.csv` gains 224 rows at 2.2.0 from one unpinned `bench-history.sh` sweep, started
  once the 1-minute load fell below 5 (4.6 at the start, 3.9 at the end). Against 2.1.8's 223 rows,
  taken at a load of 4–5, they read median +0.0%, 207 within ±5%.

### Verified

- **The gate**, in CI's order: `cyrius lib sync --full` (113 files) → `deps` (119 locked, 8 commit
  pins) → `check-symbols.sh` (2,787 definitions, both targets) → `check-clean.sh` (fmt 224, lint
  125, doc 114, doctest 1 files; `deps --verify` 119; lib snapshot 113; log lengths; dist) → build →
  **99 suites, 8,718 assertions, 0 failed** → coverage 99% (1,635/1,647 fns) → `distlib --all
  --check` → examples → fuzz 4/4 → `cyrius bench` (11 files, 224 benchmarks).
- **Assertion counts are unchanged by the move.** Each suite of 2.1.8's tree, built on its own pin and
  run in the same shell, reads 8,706 in total. With the pin move alone, the only suite that differed
  was `sandbox_kavach_bridge`, +3 for the new test. B4 adds 9 to `server_serve` (315 → 324). 2.1.8's
  recorded 8,704 came from another environment: `sandbox_spawn` and `sandbox_process` assert once per
  environment variable.
- **The binaries.** Native **5,380,856 B** (2.1.8: 5,337,008; the pin move alone 5,380,840); aarch64
  **6,097,136 B** (6,032,848; the pin move alone 6,097,128).
  The native binary answers `GET /ready` with `"version":"2.2.0"`; a `DELETE /health` is a 405 with
  `Allow: GET`; SIGTERM shuts down gracefully; no startup line carries a NUL. The aarch64 binary
  was cross-built and not run.
- **Every dep tag exists on GitHub** (`git ls-remote`) at the commit the lock pins, and the cyrius
  6.7.9 release carries the `x86_64-linux` tarball CI's `install.sh` fetches. The pinned action SHAs
  are the release commits of checkout v7.0.1, upload-artifact v7.0.2 and action-gh-release v3.0.3.
- **The CI way, on the runner's image.** An `ubuntu:26.04` container ran every `ci.yml` step in
  order as an unprivileged user, from a fresh clone with this diff applied: the `install.sh`
  toolchain at 6.7.9, `lib sync --full` and `deps` from an empty dep cache with no sibling checkouts,
  the symbol check, `check-clean.sh`, the build, wasmtime 47.0.3, the tests, coverage, the example,
  fuzz and `cyrius bench`.

## [2.1.8] — 2026-11-04

Cyrius **6.6.20**, and every `[deps.*]` tag moved to its release on the 6.6.20 line. sigil is
declared at the 6.6.20 fold, so every commit pin in the lock names the code `lib/` holds. This is
the pin move the roadmap has carried since 2.1.5 (*Moving the cyrius pin to 6.6.15*). The siblings
it waited on (kavach and libro, then bote) all have releases on 6.6.20, so no override pin was
needed. Three fixes ride along: a 2.1.7 regression in four startup log lines, the arena leak
agnostic 0.1.17 found, and the kavach bridge suite, which failed on `ubuntu-latest` once it became
Ubuntu 26.04. `rust-old/` is still present: like 2.1.1 through 2.1.7, this patch does not
carry the deletion the 2.1.0 notes schedule.

⚠ **Wire-visible**, from the toolchain: the server answers **408** to a connection that has not sent
a complete request within 60 s of accept (below).

### Changed

- **Cyrius pin `6.6.14` → `6.6.20`.** The re-provisioned `lib/` (113 files; `poison.cyr` is new)
  moves the folds sandhi 1.10.4 → 1.10.8, sakshi 2.5.6 → 2.5.7, patra 1.15.1 → 1.15.2, sigil
  3.13.7 → 3.13.10, sankoch 2.8.0 → 2.8.1 and bayan 1.5.11 → 1.5.12. Every snapshot file is
  byte-identical to `git show 6.6.20:lib/<mod>`. No compiler fix in 6.6.15–6.6.20 changes code
  agnosai compiles: none of the miscompiled patterns (`continue` three loops deep, `*T` stepping in
  an inlined or generic fn, a `: f64` early return, a redefined fn, struct operands) occurs in
  `src/`, and nothing in `src/` uses a newly reserved name or a `#define`. What reaches agnosai is
  in the stdlib, each item traced to the call that reaches it:
  - ⚠ **A 60 s whole-request budget on the server** (sandhi 1.10.7, a Slowloris bound).
    `agnosai_serve_options` (`src/server/serve.cyr:747`) sets no `request_ms`, so sandhi's default
    applies. From accept to a complete request, a connection gets 60 s. Past it, the server answers
    408 and closes the connection. Handler time is not counted. With the 10 MiB body cap, a full-size
    body must arrive at about 175 KB/s or faster.
  - **The pooled server and SSE no longer risk a channel deadlock** (6.6.16). The Linux channel
    woke one waiter per operation from a shared futex word, possibly the wrong kind. One producer
    feeding consumers through a cap-1 channel is the shape of `sandhi_server_run_pooled`, which
    agnosai runs with 100 workers, and it hung on a Pi. A receiver could also sleep through
    `chan_close` for good, the shape of `src/server/sse.cyr:180`'s `chan_recv`. The channel is an
    eventcount now.
  - **Outbound TLS** (hoosh, the OTLP exporter, the remote registry, the AGNOS and security-audit
    tools; agnosai's own server is plaintext):
    - the HMAC and HKDF state and inner hash are wiped (sigil 3.13.8, CVE-68 B). The ECDSA signers
      are now constant-time (CVE-68 A), which agnosai does not reach: it holds no client
      certificate;
    - ephemeral keys and shared secrets are zeroised (CVE-70), and an all-zero x25519 result is
      refused (CVE-71);
    - CVE-69's `secret var` epilogue fix now covers every handshake, because the ephemeral key
      generation is a `secret var` since 6.6.15 (6.6.14's native TLS had none);
    - a CA's extendedKeyUsage is checked at every depth (CVE-75), and an Ed25519 signature must be
      64 bytes from an Ed25519 leaf;
    - the ClientHello offers secp256r1 and secp384r1 beside x25519;
    - the client framing is fixed for agnosai's `sandhi_http_{get,post}_opts_a` and
      `sandhi_http_request_auto_a` calls: a body shorter than
      its `Content-Length` is a protocol error, a `Connection: close` body is not cut at a NUL, and
      HEAD / 204 / 304 are framed.

    The roadmap's 6.6.15 section reads the sigil items against this tree.
  - **`lib/hashmap.cyr` counts tombstones and rebuilds in place** (6.6.20). A map under delete and
    insert churn turned every miss into a full-table scan. The crew-retention eviction
    (`src/orchestrator/orchestrator.cyr:188`) and the rate limiter's stale-key sweep (through
    majra) are that shape. Every map's entry table is 8 B larger. The header and the 24-byte slot
    that `src/core/json.cyr`'s slot walker reads are unchanged.
  - **`fmt_int_buf` writes exactly its length** (CVE-78). `_agnosai_pricing_field`
    (`src/fleet/cost_planning.cyr:120`) formats a GPU rate into a 32-byte stack buffer. On 6.6.14
    the fraction's `fmt_int_buf` always wrote 24 bytes, so a rate of $10,000,000/h or more overran
    it. On 6.6.20 two decimals write at most 24 bytes, whatever the rate.
  - **`file_write_atomic` opens its temp file `O_EXCL | O_NOFOLLOW`** (CVE-100), so a symlink
    planted at the predictable temp name cannot redirect durable state's write
    (`src/orchestrator/durable_state.cyr:421`).
- **Every `[deps.*]` tag moves to its 6.6.20 release:**

  | dep | from | to | what changes in the bundle agnosai vendors |
  |---|---|---|---|
  | `sigil` | 3.13.7 | **3.13.10** | the 6.6.20 fold: `dist/sigil.cyr` is byte-identical to `git show 6.6.20:lib/sigil.cyr`. 3.13.8 and 3.13.9 carry the fixes above; 3.13.10 is packaging only |
  | `bote` | 3.3.16 | **3.3.17** | the version header, `_bote_server_version()` and a `# Requires` block; `src/` calls no bote function |
  | `majra` | 2.9.2 | **2.9.3** | a `# Requires` block and comments on 6.6.20's hashmap; no code |
  | `kavach` | 3.13.2 | **3.13.3** | a `# Requires` block and four explicit includes; no code |
  | `ai-hwaccel` | 2.4.1 | **2.4.2** | a `# Requires` block; no code |
  | `tyche` | 1.1.0 | **1.1.1** | the version header only |

  Transitively through bote, libro moves 2.10.6 → **2.10.8**, adding patrastore's handle guards;
  `src/` calls no libro function. Every dep's own pins name the 6.6.20 folds:
  - kavach 3.13.3 and libro 2.10.8 declare sigil 3.13.10;
  - libro 2.10.8 declares patra 1.15.2;
  - ai-hwaccel 2.4.2 and samay 1.1.7 declare bayan 1.5.12.

  These are each repo's release on the 6.6.20 line, not its latest tag: every one has newer tags on
  cyrius 6.7.x.
- **`cyrius.lock` was regenerated from empty: 119 files, 8 commit pins.** `lib sync` carries commit
  pins forward by design, so re-resolving over 2.1.7's lock kept each old tag's pin beside the new
  one (16 pins, 8 of them naming code nothing vendors). The fix was to remove `lib/` and the lock,
  then run `lib sync --full` + `deps`. That gives the same 119 file rows and only the current pins.
  The new lock lists its pins sorted by name; 2.1.7's listed them in manifest order.
- **`dist/agnosai.deps` lists 7 stdlib leaves, down from 45, and `dist/agnosai-guard.deps` 1, down
  from 6.** cyrius 6.6.18's `distlib` publishes only the leaves its compile-verify proves the
  bundle needs. Every bundle now opens with a matching `# Requires` include block, so the bundle
  includes those leaves itself. ⚠ **For a consumer:** a stdlib leaf your own code uses, which you
  got only through agnosai's sidecar, now has to be in your own `[deps] stdlib`. A failed build
  names the leaf (cyrius 6.6.18's hint). agnostic (pinned to 2.1.7) and thoth (the guard profile)
  meet this at their re-pin.

### Fixed

- **Four startup warnings logged a NUL and two bytes of the next literal**, a 2.1.7 regression.
  `scripts/check-log-lengths.py` measured a literal as `literal.encode().decode("unicode_escape")
  .encode("utf-8")`, which reads the UTF-8 bytes as Latin-1 and encodes each one again. So every
  non-ASCII byte counted twice, and a `—` (3 bytes) read as 6. 2.1.7's B28 pass set four
  `src/main.cyr` warnings, each with one `—`, to that count: 3 bytes past the literal. Three of them
  had been right at 2.1.6, and the fourth was 2 bytes short. On every default start the server logged
  `"authentication disabled — set AGNOSAI_AUTH_ENABLED=true for production\u0000li"`.
  - The checker now measures with `codecs.escape_decode` on the UTF-8 bytes.
  - Before it scans, it runs a self-test of seven literals with known byte counts (ASCII, `—`, `é`,
    `\n`, `\0`, `\"`, `\\`), and it refuses to judge any file if one fails. With the old `byte_len`
    put back, the self-test fails by name.
  - The four lengths are 82, 70, 72 and 67 (`src/main.cyr:215`, `:381`, `:386`, `:415`).

  Found by this release's smoke test of the binary. Three of the four were triggered from the
  environment (auth off; auth on with no secret; a JWT key that does not decode), and each now logs
  its message whole. The fourth (signal handlers not installed) cannot be triggered from outside;
  the checker covers it. agnostic's copy of the script, which this one was adopted from, has the
  same `byte_len`.
- **The one new warning 6.6.20 printed: `src/server/routes/a2a.cyr:245`, "assigning non-pointer to
  typed pointer".** `agnosai_error_message` builds and returns a `Str` but was declared `: i64`, and
  6.6.20 types `var why = str_from_a(..)` before reassigning it. It is declared `: Str` now, like
  the other 69 Str-returning functions in `src/`. Its three callers pass the result on unchanged.
  The build prints only the same toolchain notes as 2.1.7.
- **Every agent cost 16 B on the global heap, even one built in an arena.**
  `agnosai_default_complexity()` returned a new `str_from("medium")` per call, and
  `agnosai_agent_new_a` stores it in every agent it builds — so the `_a` constructor allocated
  outside its allocator. The default is interned at load now; its readers only compare or parse
  it. Found by agnostic 0.1.17, whose crew door checks a body without building anything.
  `tests/core_agent.tcyr` (+3): `agnosai_agent_new_a` in an arena keeps 0 B, and the default is
  one shared Str; with the per-call `str_from` back, both fail by name.
- **CI was red on `ubuntu-latest`, which is now Ubuntu 26.04: `tests/sandbox_kavach_bridge.tcyr`
  failed 33 assertions.** The pin move did not cause it. The docs-only commit before it, still on
  6.6.14, failed the same Test step. 26.04's coreutils are uutils, one multicall binary hardlinked
  under every name, and it takes the utility's name from the path it was executed by. kavach execs
  an absolute program by the fd it pinned before the fork (`execveat(AT_EMPTY_PATH)`), so that path
  is `/dev/fd/9`. `/bin/echo`, `/bin/false` and `/bin/sleep` each refused to start ("Requested
  utility `9` does not match executable name"), with exit 1 and no stdout. This is roadmap C's open
  kavach filing (`2026-10-03-pinned-exec-breaks-uutils-coreutils.md`), now hit on the runner.
  - The suite's execution tests no longer run the host's coreutils. They run the test binary itself,
    through `/proc/self/exe`, as a payload that echoes a word, exits with a given code or sleeps. It
    goes through the same pinned fd exec, no_new_privs, landlock scopes and seccomp filter as a real
    tool, and it is the same program on every host. The runner image and the toolchain pin are
    unchanged.
  - The exit-code test now asserts the payload's exact code (3), not just "non-zero". The uutils
    refusal exited 1, so `!= 0` had passed a payload that never started.
  - 138 assertions on Arch and in `ubuntu:26.04`, the same 138 the old suite reads on a GNU host.
    CI's 134 was 101 passed + 33 failed: four assertions sit behind an early return the failure took.
  - ⚠ **Production keeps the limitation.** On a uutils host, a process-isolated tool whose program
    is a coreutils binary exits 1 under kavach 3.13.3. 2.1.7 has the same limitation, since kavach
    3.13.2 pins the same way, and the filing stays open.

### Performance

**Channel-bound paths are 1.2x to 6x faster, and everything else is flat.** Other sessions held this
host at a 1-minute load of 3–7 throughout, so a single sweep was not trusted. Instead every
`benches/*.bcyr` was built twice: from the 2.1.7 tag on cyrius 6.6.14, and from this tree on 6.6.20.
The two binaries ran interleaved, alternating which went first: 3 rounds of all eleven files, then
5 more of `order`, `tools`, `llm` and `orch`. Medians:

- **All 223 benchmarks: median +0.0%, 179 within ±5%.** The four re-run files: median +0.2%.
- **Faster: every row that moves events through a channel** (6.6.16 made the channel an
  eventcount, so an uncontended send or receive makes no syscall): the event bus
  (`src/server/sse.cyr`), pub/sub (`src/orchestrator/pubsub.cyr`), the fleet relay and the approval
  queue:

  | benchmark | 2.1.7 | 2.1.8 | change |
  |---|---|---|---|
  | `event_round_trip_1_sub` | 977 ns | 203 ns | −79% |
  | `event_fanout_64_subs` | 58.7 µs | 9.6 µs | −84% |
  | `event_send_evicting` | 1,025 ns | 256 ns | −75% |
  | `pubsub_publish_100_subs` | 81.5 µs | 20.5 µs | −75% |
  | `pubsub_publish_10_subs` | 13.0 µs | 5.3 µs | −59% |
  | `pubsub_publish_1_sub` | 3,146 ns | 2,387 ns | −24% |
  | `approval_request_cancel_512_pending` | 26.0 µs | 10.8 µs | −59% |
  | `approval_submit_decision` | 2,402 ns | 1,909 ns | −21% |
  | `relay_send_1_sub_drained` | 2,775 ns | 1,955 ns | −30% |

- `crew_runner_10_tasks_parallel_4_{quiet,watched}` read −25% / −26% (578 → 433 µs). The runner
  itself makes no channel call, and roadmap B27 records that this row measures where the preceding
  benchmarks leave the global heap. So the drop is not claimed as a runner win.
- **Slower:** `agnos_form_encode_52b`, 1,180 → 1,357 ns (+15%, five tight rounds a side). The
  encoder and the `str_builder_*` calls it makes are byte-identical in both trees, so this is the
  compiler's code for its per-byte branch chain. It runs once per `mneme_search` query.
- **Placement, not claimed either way:** `default_model_premium` +38% (39 → 54 ns),
  `default_model_capable` −23% (48 → 37 ns), `default_model_fast` +10%. All three are one
  two-line `str_from` of a literal, unchanged, moving in opposite directions, the same pair 2.1.7
  saw swap with no source change.
- **Noise:** the first round's large readings for the `order` sorts (+24–33%),
  `tool_registry_has_50_miss` (+42%) and `relay_send_no_subs` (+15%) did not survive. Both sides
  were bimodal under the load, and the five-round medians read +1.8% / +0.9%, +0.0% and +1.4%.
  `lt_aggregate_100k_500workers` (B18) reads 49.3 → 47.3 ms.
- `bench-history.csv` gains 223 rows at 2.1.8 from one unpinned `bench-history.sh` sweep at a load
  of 4–5. Against 2.1.7's rows, which were taken at a load of 1–2, they read median +3.4%. The
  same-box A/B above says that gap is the load.

### Verified

- **The gate**, in CI's order: `cyrius lib sync --full` (113 files) → `deps` (119 locked, 8 commit
  pins) → `check-symbols.sh` (2,786 definitions, both targets) → `check-clean.sh` (fmt 224, lint
  125, doc 114, doctest 1 files; `deps --verify` 119; lib snapshot 113; log lengths, self-tested; dist)
  → build → **99 suites, 8,704 assertions, 0 failed** → coverage 99% (1,635/1,647 fns) →
  `distlib --all --check` → examples → fuzz 4/4 → `cyrius bench` (11 files, 223 benchmarks). The full
  test log has no `undefined function` line. `check-clean.sh` was run again after the log-length fix.
- **Assertion counts are unchanged by the move.** 2.1.7's tree, run in the same shell the same day
  on its own pin, reads 8,701. Suite by suite, the only difference is `core_agent` +3, the arena
  fix's tests.
- **The binaries.** Native **5,337,008 B** (2.1.7: 5,253,128, which a rebuild of the tag on 6.6.14
  reproduces to the byte; text +81,312 B, data +1,960 B). aarch64 **6,032,848 B** (6,489,640):
  its text is 419,552 B smaller. That comes from 6.6.18's ESYSXLAT fold, which stopped every aarch64
  `syscall(N, …)` site from inlining the ~1.2 KB x86 → aarch64 translation chain. `CYRIUS_DCE=1`
  gives the same size. Both answer `GET /ready` with `"version":"2.1.8"`, the aarch64 one natively
  on a Raspberry Pi 4. A `DELETE /health` is a 405 with `Allow: GET`, SIGTERM shuts down
  gracefully, and no startup line carries a NUL.
- **Every dep tag exists on GitHub** (`git ls-remote`) at the commit its local tag names. The fold
  modules were hashed against the cyrius tag: `dist/sigil.cyr` at 3.13.10 and `dist/patra.cyr` at
  1.15.2 are byte-identical to `git show 6.6.20:lib/sigil.cyr` / `lib/patra.cyr`.
- **Certified the CI way.** The replica had no sibling checkouts and an empty dep cache, on 6.6.20
  (`SOURCE_COMMIT` `ae682e23`, `tree-matches-tag: yes`). There, `lib sync --full` + `deps` reproduced
  `lib/` and `cyrius.lock` byte for byte (8 commit pins, the lock equal to the committed one). The
  symbol check, cleanliness, both builds (each byte-identical to the working tree's),
  `distlib --all --check` and the example passed there, with nothing left dirty. Only
  `CHANGELOG.md`, `roadmap.md` and `state.md` changed after it.
- **And on the runner's own image**, after the bridge-suite fix. In an `ubuntu:26.04` container,
  running as an unprivileged user, a fresh clone ran every `ci.yml` step in order and passed them
  all: the `install.sh` toolchain at 6.6.20, `lib sync --full`, `deps` (8 pins), the symbol check,
  `check-clean.sh`, the build (5,337,008 B), wasmtime 47.0.3, **99 suites, 0 failed**, coverage 99%,
  the example, fuzz 4/4 and `cyrius bench` 11/11.

## [2.1.7] — 2026-10-08

Owed work from the roadmap, with no toolchain or dependency change (cyrius 6.6.14, the same six
`[deps.*]` tags), and one addition an embedding consumer needs: an HTTP server span agnostic can
record through agnosai's exporter (ADR 024).

⚠ **Wire-visible**, both additive: a 405 carries `Allow`; a `/mcp` `tools/call` of a tool that
answers no output is a tool-level failure where it killed the worker.

### Added

- **An HTTP server span** (ADR 024): `agnosai_http_server_span_a(a, method, route, path, scheme,
  status)`, recorded with `agnosai_telemetry_record_span_in` like any other. SERVER, named
  `<method> <route>`, with `http.request.method`, `http.route`, `http.response.status_code`,
  `url.path` and `url.scheme` and no `gen_ai.*` attribute, built in the caller's allocator so a
  per-request span costs the global heap nothing (`_agnosai_genai_span_new_a`). For agnostic, whose
  crews' `invoke_workflow` spans name a parent span it mints and nothing exported; agnosai's own
  server does not record one yet (B7). The span record grows from 120 to 152 bytes. Its fields
  read back through `agnosai_http_span_{method,route,path,scheme,status}`, which answer 0 (the
  status -1) for a GenAI span or none. `_t_http_server_span` (`tests/telemetry_otlp.tcyr`, +24;
  without the accessors' null check the suite dies with SIGSEGV).

### Fixed

- **`/mcp` `tools/call` segfaulted on a tool that answers no output** (roadmap B15). The vtable
  allows a tool to answer 0, and `agnosai_tool_execute_in` null-checks for it, but the handler read
  the output three times unchecked. It is now `isError: true` with the oracle's "Unknown error". No
  builtin answers 0, so it was latent. `_t_tools_call_no_output` (`tests/server_routes_mcp.tcyr`);
  without the guard the suite dies with SIGSEGV.
- **A 405 names the methods its path takes** (`Allow`, RFC 9110 §15.5.6; roadmap B8). The router's
  `seen` flag is a method mask now (`AGN_ALLOW_*`, `agnosai_route_match_allow`), the route
  response has a headers slot (`agnosai_route_with_headers`), and the send path forwards it — the
  HEAD path too. `agnosai_route_allow_header_a` writes the line, for a consumer with its own send
  path. Every path's `Allow` is pinned in `tests/server_router.tcyr`
  (`_t_method_mismatch_says_allow`, +27, the mask and the line directly too) and on the wire in
  `tests/server_serve.tcyr` (+4); without the forwarding the wire assertions fail by name.
- **The OTLP exporter thread could outlive `main`, and a failing suite then exited 0** (roadmap
  B15). The thread was detached and `stop` only set a flag, so a `.tcyr` epilogue ended the main
  thread while the exporter ran on and the trampoline exited 0: `telemetry_wiring`,
  `telemetry_otlp` and `telemetry_mod` each passed CI's per-suite exit-code check with an assertion
  failing. The thread is joinable now; `agnosai_otlp_exporter_stop` joins it (outside the lock),
  then makes the final flush, and starting twice starts one thread. The suite counts the process's
  threads around start and stop (+4), and with a failing assertion added, all three suites exit 1.
- **17 log literals whose declared length was not the literal's** (roadmap B28): 16 cut short —
  mostly a multi-byte `—` counted as one byte, up to five bytes short — and the shutdown line
  declared its NUL, so it ended `gracefully\u0000` in the JSON log. All corrected; the roadmap's
  "18" counted one of them twice.
- **`tests/smcyr/llm_live.smcyr` compiles again** (roadmap B29): it lacked
  `src/arena_pool.cyr` and `src/telemetry/mod.cyr`, which the chat path has needed since 2.1.6 and
  ADR 017. `cyrius tests` does not run smoke checks, so nothing noticed.

### Changed

- **One whole-file reader, `src/read_file.cyr`** (roadmap B19). `definitions/loader`'s private
  `_agnosai_loader_read` was reached into by `sandbox/wasm`, `tools/wasm_loader` and
  `definitions/packaging`, so a suite that included the sandbox or the tools without the loader
  compiled with a dangling call — 20 to 23 `undefined function` warnings a full run, hiding any new
  one. It is `_agnosai_read_file` now, in a port-local root module each caller includes itself
  (include-once). `durable_state`'s reader stays its own: its callers want the errno back.
  `telemetry_wiring` builds with no `undefined function` line.
- **The local `_agnosai_signal_default` is gone** (roadmap C2): the stdlib has had
  `signal_default` since cyrius 6.5.7, filed from here. The child still gets the default `SIGPIPE`;
  `tests/sandbox_spawn.tcyr`'s check that it does not inherit the ignored one holds.
- **`scripts/check-clean.sh` runs two more gates**: `scripts/check-log-lengths.py` (adopted from
  agnostic; B28), and `cyrius distlib --all --check`, so `dist/` cannot ship stale against `src/`
  (B24; it was run by hand at each cut).
- **Pointers that no longer said what they cited** (roadmap B22): four comments citing `CHANGELOG
  [Unreleased]` for 2.0.0's work, roadmap line numbers and gone sections, three comments calling B2
  open, two suites' "table", the presets guide (it said `GET /api/v1/presets` returned `[]` and was
  on the roadmap; it serves the 18 built-in presets), and dated notes on ADRs 006 and 017.
- **The API reference's endpoint table matches the router** (`docs/guides/api-reference.md`). It
  listed a `GET /api/v1/tools/{name}` ("one tool's schema") that the router has never served — the
  route is `DELETE`, as in the oracle — and left out `GET /api/v1/approvals`, so it counted 18 of 19
  routes. It now also says a 405 carries `Allow`, and how an embedding program records an HTTP
  server span.

### Performance

No change claimed. `bench-history.csv` gains 223 rows at 2.1.7, from one unpinned
`bench-history.sh` sweep at a 1-minute load of 1–2. Against 2.1.6's rows: median **+1.1%**, 209 of
223 within ±5%. Six rows moved more than 10%, so each was re-run in five interleaved rounds against
a 2.1.6 build of the same harness:

- `pubsub_subscribe_at_cap` (+27.7% in the sweep), `scheduler_load_dag_linear_500` (+13.9%),
  `ipc_frame_1mib_transport` (−13.9%) and `tool_registry_has_50_hit` (−29.3%) read +0.0%, −0.4%,
  −0.2% and +0.9% interleaved: the sweep's noise.
- `default_model_premium` reads 48 → 37 ns interleaved too, but nothing on its path
  (`src/llm/`) changed: code placement, not a win.
- `crew_runner_10_tasks_parallel_4_quiet` reads +7.5% interleaved: roadmap B27, the row that
  measures where the preceding benches leave the global heap.

### Verified

- **The gate**, in CI's order: `cyrius lib sync --full` → `deps` (`lib/` and `cyrius.lock`
  unchanged, 118 files) → `check-symbols.sh` (2,785 definitions, both targets) → `check-clean.sh` →
  build (native 5,253,128 B; aarch64 6,489,640 B) → **99 suites, 8,679 assertions, 0 failed**
  (2.1.6's tree in the same shell: 8,617; the +62 are this release's tests) → coverage 99%
  (1,635/1,647 fns; the 12 unreferenced are 2.1.5's) → `distlib --all --check` → examples → fuzz 4/4
  → `cyrius bench` (11 files, 223 benchmarks). The full test log has no `undefined function` line.
- **Certified the CI way:** in a replica of the tree with no sibling checkouts and an empty dep
  cache, `lib sync --full` + `deps` reproduced `lib/` and `cyrius.lock` byte for byte (118 files,
  8 commit pins); symbols, cleanliness, the build (byte-identical to the working tree's),
  `distlib --check` and the example passed there with nothing left dirty.
- **The binary:** `GET /ready` answers `"version":"2.1.7"`, a `DELETE /health` is a 405 with
  `Allow: GET`, and SIGTERM shuts it down gracefully, logging `server shut down gracefully` with no
  trailing NUL. The aarch64 binary does the same natively on a Raspberry Pi 4.
- **agnostic, its consumer:** all 32 of agnostic 0.1.15's suites pass against this tree, resolved
  through a replica-only `path` (2,701 assertions, each suite's count the same as against 2.1.6).
  ADR 024's span was checked against agnostic's plan for it before the cut: parsing its
  traceparent in the request's arena gives the span its id, and recording costs the global heap
  nothing.
- **Roadmap B26, x86_64 and aarch64 binary growth, is explained:** the aarch64 file grows in 64 KiB
  steps. Its data segment starts on a 64 KiB boundary (`Align 0x10000`; x86_64's on 4 KiB), so the
  file grows by a whole step when the text crosses one and otherwise only by the data's growth. The
  text itself tracks x86_64's. Rebuilt from the tags, every size reproduces its recorded figure to
  the byte:

  | | x86_64 text | aarch64 text | data (both) | aarch64 file |
  |---|---|---|---|---|
  | 2.1.4 → 2.1.5 | +16,968 | +19,248 | +592 | +592 (no step) |
  | 2.1.5 → 2.1.6 | +6,184 | +7,392 | +328 | +65,864 (one step + 328) |
  | 2.1.6 → 2.1.7 | +5,152 | +5,096 | +208 | +208 (no step) |

  `CYRIUS_DCE=1` does not change the aarch64 size (it NOP-fills there), so 2.1.6's "(DCE)" label
  and 2.1.5's "cross-build" name the same build. 55,624 B of text remain before the next step.

## [2.1.6] — 2026-10-04

Five fixes found by agnostic 0.1.14's adversarial review of its re-pin to 2.1.5, released so that
agnostic takes them from a tag rather than working around them (no toolchain or dependency change:
cyrius 6.6.14, the same six `[deps.*]` tags, a byte-identical `cyrius.lock`). Two are memory and
time bounds on agnosai's two outbound HTTP paths, two make crew status say what happened (ADR 022's
rule, applied where 2.1.5 missed it), and one reads `OTEL_EXPORTER_OTLP_ENDPOINT` as the OTel
specification does.

⚠ **Wire- and config-visible**, all deliberate:
- `POST /api/v1/crews/{id}/cancel` on a crew that has already finished answers **409** and changes
  nothing; it answered 200 and relabelled the finished crew `cancelled`.
- A `dag` crew whose failed branch stranded the rest ends **FAILED** with `crew_completed`; it
  ended in a "DAG deadlock" error with no state and its registry entry back at `pending` forever.
- `OTEL_EXPORTER_OTLP_ENDPOINT` is a **base URL**: `v1/traces` is appended even when it names a
  path (`https://gw/otlp` → `/otlp/v1/traces`, `http://c:4318/` → `/v1/traces`). A base already
  ending in `/v1/traces` is still used as given. The per-signal `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT`
  is new and used as-is.
- The chat call to the gateway has **timeouts** (connect 10 s, each read or write 300 s, the whole
  exchange 600 s; `agnosai_hoosh_set_timeouts`); it had none.

### Fixed

- **The OTLP exporter leaked ~258 KiB per batch and could hang for good.** `_agnosai_otlp_post`
  used the bare `sandhi_http_post`: the no-free global bump and no options, so every batch left its
  URL, headers, request and sandhi's 256 KiB receive buffer behind (measured: RSS 66 MB → 325 MB
  over 1,000 posts to a local collector; ~0.9 GB an hour at one batch a second), and a collector
  that accepted and never answered held the exporter — and `agnosai_otlp_exporter_stop`'s final
  flush, so the process's shutdown — forever. Now the exporter owns one growable arena, reset around
  every POST, and one options block: the answer is capped at 16 KiB (it is ignored), the exchange
  at 5 s connect / 5 s per read or write / 10 s total (`agnosai_otlp_exporter_with_timeouts`). A
  successful POST now leaves **480 B** on the global bump (was 264,040 B), all of it inside sandhi's
  own dispatch (16 B of it `sockaddr_in` in the stdlib's `net.cyr`) — filed upstream.
- **Two flushes could corrupt each other's batch.** The exporter thread and `stop` both flushed,
  and a drained batch lives in the ring's doc arena only until the next drain; they now share a
  lock over drain and post, and a stop waits for an in-flight POST (bounded by the timeouts above).
- **`OTEL_EXPORTER_OTLP_ENDPOINT` with a path, or an upper-case scheme, lost every span.** An
  endpoint naming any path was posted to as given — the per-signal rule applied to the generic
  variable — so a trailing `/` posted to `/` and a gateway's `/otlp` to `/otlp`, and both 404s were
  ignored. `agnosai_otlp_is_https` compared the scheme case-sensitively, so `HTTPS://host` read as
  pathed. Both fixed (see the ⚠ list); `agnosai_otlp_exporter_new_traces`,
  `agnosai_telemetry_init_export_traces`, `agnosai_otlp_traces_endpoint_from_env` and
  `agnosai_telemetry_init_tracing_from_env` (which `main` now calls) carry the per-signal form.
- **Every inference leaked ~256 KiB and had no timeout.** `agnosai_hoosh_chat_in` posted with the
  bare `sandhi_http_post` too, and built its response with five `agnosai_hoosh_extract_*` calls,
  each re-parsing the whole body on the global bump. A gateway that accepted and never answered
  held the task's thread forever (the crew deadline is read only between tasks). Now each call takes
  an arena from a 32-slot pool (`_AGNOSAI_HOOSH_POOL`, built on the first call — built at load,
  its 2 MB made parallel crew runs ~35% slower in an A/B against 2.1.5, though they never use
  it), builds the request, posts it under the
  process-wide `_AGNOSAI_HOOSH_OPTS` and parses the answer **once** in it, copying out only what the
  response keeps (`_agnosai_hoosh_response_of`). Measured against a local gateway: **2,648 B** per
  inference stays on the global bump in steady state — the 2,000-byte reply the caller keeps, its
  other fields, and sandhi's residual — after the pool's 32 arenas have each grown once. The
  timeouts are generous (a long non-streaming completion is legitimate) and finite;
  `agnosai_hoosh_set_timeouts` sets them at start-up. `agnosai_hoosh_response_from_body` parses once
  too.
- **A `dag` crew with a failed branch beside a successful one never ended** (roadmap: found by
  agnostic's review). `_agnosai_crew_run_dag` reset its failure flag every wave and checked for
  stranded tasks only after a wave that failed, so `[A fails, X, B ← A, Y ← X]` ran {A, X}, then {Y},
  then found nothing ready and took the DAG-deadlock arm: no state, no `crew_completed`, and the
  orchestrator put PENDING back for good. The flag is sticky, a ready task with no completed result
  counts as failed, and a stranded remainder ends the run like any failure — a FAILED state with
  the results it has. The deadlock arm is left to what it was written for: a dependency on a task
  the spec does not hold. A run that left any task without a result is never COMPLETED either.
  agnosai's ADR 022 said `POST /api/v1/crews` reaches neither error arm; it reached this one.
- **Cancelling a finished crew relabelled it.** `agnosai_orchestrator_cancel_crew` overwrote any
  registered state with CANCELLED, so a cancel landing a moment after the crew ended turned
  finished work into `cancelled` — and agnostic, which latches what it is told, then reported every
  completed result under `cancelled`. It now refuses a finished crew (an `Other` error, under the
  registry lock, so no completion slips between the check and the write) and the REST route answers
  409 (`AGNOSAI_HTTP_CONFLICT`). The oracle did the same as 2.1.5; this diverges on purpose (ADR 022).

### Tests

- `orch_crew_runner`: the stranded DAG ends FAILED with three results and `crew_completed` last, and
  a dangling dependency still takes the deadlock arm (mutation-verified: a per-wave flag fails it).
- `orch_orchestrator` / `server_routes_crews`: a finished crew's cancel is refused (409 over REST)
  and leaves it COMPLETED; an unfinished one is cancelled; a second cancel is refused.
- `telemetry_otlp`: twenty POSTs to a dead port leave under 512 B each on the global bump, and a
  collector that listens and never answers costs a flush its timeout (both mutation-verified: the
  bare `sandhi_http_post` fails the first and hangs the second); the base-URL and as-is rules.
- `llm_hoosh`: a response's strings survive its arena being reset and overwritten; a chat call to a
  dead gateway leaves under 1 KiB on the global bump; a gateway that never answers costs a call its
  timeout (both mutation-verified against the bare call).
- `telemetry_mod`: the per-signal readers and inits.

### Performance

`bench-history.csv` gains 223 rows at 2.1.6, from one unpinned `bench-history.sh` sweep at a
1-minute load of 2–3. Against 2.1.5's rows: median **+1.0%**, 174 of 223 within ±5%. What moved,
and why:

- `crew_runner_10_tasks_parallel_4_llm_quiet` 1,376 → 997 µs (**−27.5%**) and `_llm_watched`
  1,444 → 1,035 µs (**−28.3%**): the chat call's arena and single parse, on the bench's stub gateway.
- `otlp_post_url_passthrough` 127 → 52 ns and `otlp_post_url_append` 309 → 251 ns: the base-URL
  rule is a suffix compare, not a path scan.
- `crew_runner_10_tasks_parallel_4_quiet` 409 → 500 µs and `_watched` 470 → 560 µs read as a
  regression and are not one: **these two rows measure where the preceding benches left the global
  heap, not the runner.** Bisected with interleaved A/B builds on one quiet host: 2.1.5 itself reads
  ~420 µs as shipped and ~507 µs (501–515 over three rounds) with only the traced block before it
  in `benches/orch.bcyr` removed. That block starts and stops an OTLP exporter, and 2.1.5's
  exporter leaked ~1.5 KB of global bump per post, which happened to leave the heap where these rows
  run fast; 2.1.6's exporter leaks nothing there. No code on the measured path changed —
  aligning the wave's job structs to a cache line, folding the new OTLP constants and padding the
  data section each left it at ~505–565 µs. Recorded on the roadmap: run these rows on a heap that
  does not depend on the benches before them.
- **One real regression was found this way and fixed before the cut:** building
  `_AGNOSAI_HOOSH_POOL` at load put ~2 MB on the global bump in every program, and those same rows
  read ~35% slower with it (A/B, the pool disabled vs eager). It is now built on the first chat
  call, under double-checked locking.

### Verified

- **The gate**, in CI's order: `check-symbols.sh` (2,764 definitions, both targets) →
  `check-clean.sh` → build (native 5,248,824 B; aarch64 DCE 6,489,432 B) → **99 suites, 8,611
  assertions, 0 failed** → coverage 99% (1,624/1,636 fns) → `distlib --all --check` → examples →
  fuzz 4/4 → `cyrius bench` (11 files).
- **Certified the CI way:** in a replica of the tree with no sibling checkouts and an empty dep
  cache, `lib sync --full` + `deps` reproduced `lib/` and `cyrius.lock` byte for byte (118 files,
  8 commit pins), and symbols, cleanliness, the build, `distlib --check` and the example passed there
  with nothing left dirty.
- **The binary:** `GET /ready` answers `"version":"2.1.6"`, and SIGTERM shuts it down gracefully.
- **agnostic, its consumer:** every one of agnostic 0.1.14's 31 suites passes against this tree
  (resolved through a replica-only `path`), including the tests for the cancel refusal, the
  per-signal endpoint and the inference timeouts.

## [2.1.5] — 2026-10-04

Three roadmap items, on 2.1.4's toolchain and dependencies: cyrius 6.6.14, the same six
`[deps.*]` tags and a byte-identical `cyrius.lock`. ⚠ **B17** makes crew events and registry
status say what happened ([ADR 022](docs/adr/022-crew-events-and-status-say-what-happened.md)),
which changes what `/api/v1/crews/{id}/stream` and `GET /api/v1/crews/{id}` report. **F7**
explains agent selection through a library call, `agnosai_explain_selection_a`, and changes no
wire. ⚠ **F6** exports the four OTel GenAI semconv operations under one trace per crew and joins
an inbound W3C `traceparent` ([ADR 023](docs/adr/023-genai-semconv-spans-and-w3c-trace-context.md)).
It **breaks** the exported span vocabulary, and it renames the library's genai span functions
and constants: `agnosai_genai_inference_span` → `agnosai_genai_chat_span`,
`agnosai_genai_crew_span` → `agnosai_genai_workflow_span`, `AGNOSAI_GENAI_SYSTEM` →
`AGNOSAI_GENAI_PROVIDER_NAME`, and the rest under *Breaking*. No known consumer calls them. ADRs
022 and 023 are Accepted with this release. 99 suites and **8,573** assertions pass (2.1.4:
8,065), coverage is 99% (1,616 of 1,628 functions), `build/agnosai` is 5,240,304 B (2.1.4:
5,223,328) and `dist/agnosai.cyr` is 38,905 lines (37,619). `rust-old/` is still present: like
2.1.1 to 2.1.4, this patch does not carry the deletion the 2.1.0 notes schedule.

Roadmap **B17**: crew events and registry status say what happened
([ADR 022](docs/adr/022-crew-events-and-status-say-what-happened.md)). agnostic 0.1.9 found six
places where what a watcher of `/api/v1/crews/{id}/stream` or `GET /api/v1/crews/{id}` reads is
not what happened. All six are fixed, and each diverges deliberately from `rust-old/`. In the
first, `task_completed` moves back toward the oracle, which reports each task as it joins, but
the port joins a batch in dispatch order where the oracle reports in completion order. The ADR
records each with its oracle line as of tag 2.1.4. agnostic needs no code change.

Roadmap **F7**: explain agent selection. `agnosai_explain_selection_a` returns each agent's five
component scores beside its total, in the crew runner's rank order, and two renderers turn that
into JSON. It is a library call only: agnosai's REST, MCP and A2A wire does not change, so there
is no ADR (design principle 1 governs the wire, and ADR 015's trigger was a wire-visible
addition), and `docs/guides/api-reference.md` is deliberately unchanged. agnostic surfaces it on
its plan route when it re-pins.

Roadmap **F6** (agnosai half): OTel GenAI semantic-convention spans, and inbound W3C trace
context ([ADR 023](docs/adr/023-genai-semconv-spans-and-w3c-trace-context.md), amending ADR 017).
agnosai now exports the four semconv operations — `invoke_workflow` per crew, `invoke_agent` per
task, `chat` per inference attempt and `execute_tool` per tool call — linked parent to child under
one trace, and joins a caller's `traceparent`. The convention is pinned at
`open-telemetry/semantic-conventions-genai` commit `e07f4ebacb08f56db8c4c882d117720333fbca04`
(gen-ai-dev/1.42.0-dev on base semconv v1.44.0, status Development). `rust-old/` had none of this:
no propagator, and its genai helpers were never called. **The telemetry wire changes** (see
*Breaking*); the REST, MCP and A2A responses do not. agnostic's half — stamping its request's
traceparent on the crews it submits, and `agnosai_telemetry_init_export` at boot — lands at its
re-pin.

⚠ **Wire-visible changes**, all deliberate:

- `/api/v1/crews/{id}/stream` (B17, *Changed*): a parallel or DAG crew's task events interleave
  per batch, its workers send `token` events, every runner `token` carries the real crew id, and
  a timed-out crew's `crew_completed` says `failed` with `task_count: 0`.
- `GET /api/v1/crews/{id}` (B17, *Changed*): `running` is now stored, with one backward edge,
  `running` → `pending`, on the DAG error arm. LLM-answered results carry `metadata.agent`,
  which `GET /api/v1/dashboard/agents` also reads.
- A `traceparent` request header is honoured on `POST /api/v1/crews`, `POST /api/v1/a2a/receive`
  and `/mcp` `tools/call` (F6, *Added*). Responses are unchanged.
- The exported OTLP span vocabulary (F6, *Breaking*).

F7 changes no wire.

### Breaking

- **The exported span vocabulary (F6, ADR 023).** No dual emission; a dashboard built on 2.1.4
  must be updated.

  | 2.1.4 | now |
  |---|---|
  | span `gen_ai.invoke_agent` (CLIENT) — it was the hoosh chat call | `chat {model}` (CLIENT) |
  | — (no per-task span) | `invoke_agent {agent name}` (INTERNAL), one per task |
  | span `agnosai.crew.run`, no `gen_ai.operation.name` | `invoke_workflow {crew name}` (INTERNAL), `gen_ai.operation.name` = `invoke_workflow` |
  | span `gen_ai.execute_tool` | `execute_tool {tool name}` |
  | `gen_ai.operation.name` = `invoke_agent` on the chat call | `chat` |
  | `gen_ai.system` (deprecated upstream) | `gen_ai.provider.name` (still `hoosh`) |
  | `agnosai.tool.name` | `gen_ai.tool.name` |
  | `agnosai.crew.name` | `gen_ai.workflow.name` |
  | — | `error.type`, `agnosai.agent.key`, and `gen_ai.request.model` on `invoke_agent` |
  | every span its own one-span trace | one trace per crew; `parentSpanId` on every child |

- **Library API (F6).** For a Cyrius consumer of `dist/agnosai.cyr` — no known consumer calls any
  of these (agnostic, daimon and thoth checked):
  - `agnosai_genai_inference_span(model, system, agent_name, task_id)` →
    `agnosai_genai_chat_span(model, provider)`; the agent and task belong to the `invoke_agent`
    parent now. `agnosai_genai_crew_span` → `agnosai_genai_workflow_span` (same arguments).
  - Constants: `AGNOSAI_GENAI_SYSTEM` → `AGNOSAI_GENAI_PROVIDER_NAME`, `AGNOSAI_GENAI_CREW_NAME`
    → `AGNOSAI_GENAI_WORKFLOW_NAME`, `AGNOSAI_GENAI_RESPONSE_FINISH_REASON` →
    `AGNOSAI_GENAI_RESPONSE_FINISH_REASONS` (`gen_ai.response.finish_reasons`, the spec's
    plural). The three `AGNOSAI_GENAI_SPAN_*` name constants are replaced by the operations
    `AGNOSAI_GENAI_OP_CHAT` / `_INVOKE_AGENT` / `_INVOKE_WORKFLOW` / `_EXECUTE_TOOL`, and
    `agnosai_genai_span_name` returns the operation; the exported name is
    `agnosai_genai_span_full_name_a`'s.
  - ⚠ A reachable call to a removed function fails the build, but an unreachable one is only a
    warning, so a consumer that re-pins should also check its build log for
    `undefined function 'agnosai_genai_`.
  - The span record grows from 104 to 120 bytes; the export context from 48 to 56.

### Changed

- ⚠ **Parallel and DAG `task_started` / `task_completed`** (B17, `_agnosai_crew_run_wave`). A task's
  `task_started` now goes out as it is dispatched to its worker, and its `task_completed` as its
  worker is joined, in dispatch order. A wave used to announce every task before its first batch ran
  and complete them all after its last, so a five-task parallel crew at concurrency 2 showed five
  tasks in flight; it now shows two. A task the deadline or a cancel stops before dispatch gets
  neither event; it used to get a `task_started` and no `task_completed`. **Event order changes:**
  `s0 s1 c0 c1 s2 …` instead of `s0 … sN … cN`. Both halves diverge from the oracle (ADR 022). The
  oracle announces a whole wave up front (`crew_runner.rs:337-348`). It does report each task as it
  joins (`:400-411`), but in completion order, because `JoinSet::join_next` yields whichever task
  finishes first. The port joins a batch in dispatch order, so a fast task's `task_completed` waits
  behind any slower task dispatched before it in the same batch. It never waits past the end of its
  own batch.
- ⚠ **Parallel and DAG workers send `token` events** (B17), one per LLM-answered task, as the
  sequential path does. They used to pass no sender. A worker gets the sender only when someone is
  subscribed, so an unwatched bus costs the workers nothing. The old comment's "two threads racing
  on one channel" was never true: `agnosai_event_sender_send` holds the bus mutex across its
  fan-out.
- ⚠ **LLM-answered results carry `metadata.agent`** (B17), the assigned agent's key (omitted for an
  unassigned task). The crew profile's `agent_cost_usd` is aggregated from that key, which nothing
  wrote, so it was always empty — in the oracle too. Placeholder and error results keep their
  metadata shapes. `GET /api/v1/dashboard/agents` reads the same key and now lists the agents of
  LLM-answered crews.
- ⚠ **Runner `token` events carry the spec's crew id** (B17). They took it from
  `task.context["crew_id"]`, which the runner never stamps, so every one said `"unknown"`. The id is
  passed down rather than stamped into the context, which `_agnosai_crew_build_request` renders into
  the prompt and hoosh's cache key. `agnosai_execute_task` outside a runner keeps the old fallback.
- ⚠ **A timed-out crew reports the timeout itself** (B17). `agnosai_crew_runner_run` with a deadline
  returns `failed` with no results and no profile, and its `crew_completed` says `status: "failed"`
  and `task_count: 0`. It used to compute `completed` from the partial results — including when
  there were none — and announce that, while the orchestrator stored `failed`. The GenAI crew span
  is ERROR for a timed-out crew (it was OK when the partial results had all completed). Metrics
  still count the tasks that ran. The orchestrator's substitution is kept for its warning and is now
  idempotent.
- ⚠ **The registry stores `running`** while a crew runs (B17). `_agnosai_orch_finish_err` moves the
  registered state `pending → running` as it hands the crew to its runner, and only from `pending`,
  so a cancel that landed first stands. A run that errors before producing a state (a cyclic DAG, a
  DAG deadlock) puts `pending` back, so that arm reads exactly as before rather than `running`
  forever. `AGNOSAI_CREW_RUNNING` was parsed and rendered and never stored. **This adds a backward
  edge a poller can see, `running` → `pending`.** The crew is marked `running` before the runner
  sorts its DAG, and a deadlock reverts only after the earlier waves have run and sent their task
  events. `POST /api/v1/crews` cannot reach either error, because it range-checks and cycle-checks
  its dependency indices. `docs/guides/api-reference.md` documents the edge.

- **`agnosai_score_agent_with_tools` folds through `_agnosai_score_fold`** (F7), the body
  `agnosai_explain_selection_a` folds through too, so an explanation's total is the runner's
  score by construction. The multiply-add order (tool, complexity, GPU, domain, personality) and
  the clamp are unchanged, so every score is bit-identical: the suite compares raw f64 bits.
- **`agnosai_extract_required_tools` delegates to a private allocator form**,
  `_agnosai_extract_required_tools_a(a, task)` (F7). It is private because it has a third answer,
  -1 for an exhausted allocator. A public `_a` form would have to fold that into 0, which means
  "no requirement" and scores every agent full coverage. The bare form still allocates its vec on
  the global bump, 152 B for up to 16 tools. It allocates slightly less than before, because it no
  longer mints its `required_tools` key there on every call.
- **`AGN_JK_AGENT_KEY` moves from `server/routes/dashboard.cyr` to `core/json.cyr`** (F7).
  Scoring is included long before the dashboard and now emits `agent_key` too. Same name, same
  `Str`.

- **The hoosh client's chat pointer takes the task's span context** as a fourth argument (F6):
  `fn(client, request, out_response, parent_sc)`. The live call passes it to
  `agnosai_hoosh_chat_in`, and a suite's stub receives exactly what the live call would. B17
  added the pointer in this same release, so no released contract changes; the
  suites' stubs take the fourth argument.
- **`agnosai_execute_task_in_crew` takes a trailing `parent_sc`**, the crew's span context (F6).
  It is ADR 022's, new in this release; the parent is crew-scoped like the crew id, so
  it joined that signature rather than adding a third task entry point. `agnosai_execute_task`
  passes 0 for both.
- **Span sites build nothing with the exporter off** (F6). The chat, task, workflow and tool sites
  construct their span, draw random bytes and read the clock only while
  `agnosai_telemetry_exporter()` is set. A tool call and a task now allocate exactly what the
  work they wrap allocates; `tests/telemetry_wiring.tcyr` compares each against its bare body.
- **`agnosai_telemetry_init_tracing` is now logging init plus `agnosai_telemetry_init_export`**
  (F6). Same behaviour, including the oracle's text-stderr switch when OTLP is on.
- **`agnosai_telemetry_record_span` records a root under a fresh span context** rather than a
  `uuid_v4` split into trace id and span id (F6, and see *Fixed*).
- **The span kind follows the operation**: CLIENT for `chat`, INTERNAL for the other three (F6).
  It used to follow the name, and the CLIENT name was the chat call's.

### Fixed

- **`agnosai_crew_profile_record_agent_cost` replaced the agent's cost instead of summing it**
  (B17), so an agent was charged only for its last task. It now adds, as the oracle's `+=` does
  (`crew_runner.rs:192`). Latent until `metadata.agent` was written. The key is still cloned on
  every call: `map_set` overwrites the stored key pointer, so writing the sum back under the
  caller's borrowed key would have swapped the owned clone for a borrow.

- **A task domain with an embedded NUL matched its own prefix** (`agnosai_domain_score`). The
  task's domain was copied into a C string (`str_cstr`) and compared by `strlen`, so
  `"quality\u0000x"` matched an agent in `quality`. The two `Str`s are now compared whole with
  `agnosai_str_eq_ci`, as the oracle's `eq_ignore_ascii_case` compares the whole string. The copy
  was also one global allocation per agent scored (see *Performance*).

- **A span's id was the high half of its own trace id** (F6, `telemetry/mod.cyr:640` at 2.1.4).
  `agnosai_telemetry_record_span` split one `agnosai_uuid_v4` into trace id and span id and passed
  the same high half as both, so every exported span was a one-span trace whose span id was
  derivable from its trace id — and carried the uuid's version nibble. Span ids are now drawn
  separately (8 random bytes, forced non-zero), and spans share their crew's trace.
- **Empty attributes were exported as `"stringValue":""`** (F6). ADR 017 said the tool span's
  missing agent name and task id were "omitted rather than faked", but the call sites passed
  `str_from("")` and the encoder emitted both — on every tool span, and on every chat span for the
  same two. An empty string attribute is now absent, like a 0 one; the sites pass 0.

### Added

- **`agnosai_execute_task_in_crew(task, agent, client, event_tx, crew_id, parent_sc)`** (B17) —
  `execute_task` for a task that belongs to a crew. `agnosai_execute_task` keeps its signature
  and delegates with crew id 0 and no parent span (F6 added `parent_sc`).
- **A chat function pointer on the hoosh client** (B17; `AGN_HC_CHAT_FP`; the client grows from 16
  to 24 bytes): `agnosai_hoosh_client_chat_fp` and `agnosai_hoosh_client_with_chat`. The default is
  the live call, `with_chat` is called only by suites, and a pointer of 0 falls back to the live
  call. It makes the crew runner's LLM success arm reachable offline, the pattern `tools/agnos.cyr`
  and `llm/inference_queue.cyr` already use. Nothing is injected in production.

- **orchestrator/scoring — agent-selection explanations (roadmap F7).**
  - `agnosai_explain_selection_a(a, agents, task)` returns a vec, in `a`, of explained entries,
    best first and in exactly `agnosai_rank_agents`'s order. Each entry is 56 bytes: the 16-byte
    scored entry (`agnosai_scored_index` / `agnosai_scored_score` read it unchanged) plus the five
    component scores. Read them with `agnosai_selection_tool_coverage`, `_complexity`, `_gpu`,
    `_domain` and `_personality` (f64 bits). An empty roster gives an empty vec. If any one
    allocation fails, the call answers 0, never a partial explanation.
  - **Entry 0 is the agent `_agnosai_crew_pick_best_agent` assigns.** Both use the same component
    calls, the same `_agnosai_score_fold` and the same total-order comparator, and a test pins it.
  - `agnosai_selection_to_value_a(a, explained, agents, limit)` renders
    `{"winner": {"index", "agent_key"} | null, "candidate_count", "candidates": [{"index",
    "agent_key", "total", "scores": {"tool_coverage", "complexity", "gpu", "domain",
    "personality"}}]}`. Candidates are in rank order. A `limit` of 0 or less renders all of them,
    otherwise the best `limit`, and `candidate_count` always counts the roster. The floats are the
    raw f64s, so the weighted components, summed in that order, give back `total` exactly.
  - `agnosai_selection_scorer_to_value_a(a)` renders `{"weights": {the same five keys},
    "unmeasured": ["personality"]}`.
  - **Personality is reported as its neutral 0.5 and listed as unmeasured**, not as `null`, which
    would make the scores not add up to the total.
  - All three allocate only in `a`; a test checks the global bump's byte count is unchanged.
  - **Recomputed, never recorded.** The crew run keeps no breakdown: that would cost every run
    agents × tasks entries on the never-freed global bump, whether or not anyone asks. A
    recomputation is exact while selection is a pure function of roster and task, as it is today.
    F2's manager delegation, learning-driven selection or a stateful bhava personality would end
    that, and the scoring module's header says the choice must then be recorded on the run.

- **Span context (F6, `telemetry/otlp.cyr`).** `agnosai_otlp_span_context_parse_a` /
  `_parse` (strict W3C Trace Context Level 1 version `00`: 55 bytes, `-` at 2, 35 and 52,
  lowercase hex, non-zero trace and parent ids; anything else answers 0, never an error),
  `agnosai_otlp_span_context_child` (a fresh 8-byte span id under the parent's trace and flags;
  with no parent, a new root with flags `01`), `agnosai_otlp_span_context_format_a` (exactly 55
  lowercase bytes; `format(parse(x))` is `x`), `agnosai_otlp_span_context_new` and accessors for
  the trace halves, span id, flags and `sampled`.
- **`parentSpanId` on the wire (F6).** `agnosai_otlp_ctx_new_child(trace_hi, trace_lo, span_id,
  parent_span_id, start, end, status)` and `agnosai_otlp_ctx_parent_span_id`; the encoder emits
  `"parentSpanId"` right after `"spanId"` for a child and omits the key for a root.
- **Recording under a parent (F6).** `agnosai_telemetry_span_ctx(parent_sc)` (0 with telemetry
  off — no syscall) and `agnosai_telemetry_record_span_in(span, self_sc, parent_sc, start, end,
  status)`. **ParentBased sampling**: a context whose sampled flag is clear is not queued.
- **`agnosai_telemetry_init_export(endpoint, service_name)`** (F6): OTLP export for an in-process
  consumer that owns its logging — sakshi's level and emit hook are left alone. A second call
  starts no second exporter thread; it returns a guard over the running one.
- **The per-task `invoke_agent` span** (F6), INTERNAL, named by the agent, carrying the task id,
  the agent's key as `agnosai.agent.key`, and the model the agent was configured with. The
  placeholder arm is recorded too. ⚠ The key is not `gen_ai.agent.id`: at the pinned commit the
  registry reserves that for a hosted agent's provider id.
- **`error.type`** on every span kind that can fail (F6): `timeout`, `cancelled`, `task_failed`,
  `invalid_dag` (workflow); `task_failed` (agent); `no_response`, sandhi's error-kind name
  lowercased (`connect`, `tls`, `timeout`, `protocol`, ...), the decimal HTTP status,
  `invalid_response` (chat); `no_output`, `tool_error` (tool). ⚠ sandhi spells its kinds in
  capitals; sent as-is a backend would count a chat's `TIMEOUT` and a crew's `timeout` as two
  classes, so the chat span lowercases them.
- **`agnosai_crew_with_trace_parent(spec, tp)` / `agnosai_crew_trace_parent`** (F6). Stores a
  COPY of a 55-byte traceparent (anything else stores 0), because an in-process caller's value
  lives in its request arena and an async crew outlives it. Not serialised: the crew's JSON and
  any persisted spec are unchanged.
- **`traceparent` on three routes** (F6): `POST /api/v1/crews`, `POST /api/v1/a2a/receive` and
  `/mcp` `tools/call` join the header's trace. A malformed header starts a new trace and never
  changes a response. New: `agnosai_route_dispatch_tp_a`, `agnosai_route_create_crew_tp_a`,
  `agnosai_route_a2a_receive_tp_a`, `agnosai_route_mcp_tp_a`; every `_a` form delegates with 0.
- **`_in` forms at the span sites** (F6): `agnosai_hoosh_chat_in(base_url, api_key, request,
  out_response, parent_sc)` and `agnosai_tool_execute_in(t, input, parent_sc)`;
  `agnosai_hoosh_chat` and `agnosai_tool_execute` delegate with 0.
- **genai helpers** (F6): `agnosai_genai_chat_span`, `agnosai_genai_agent_span`,
  `agnosai_genai_workflow_span`, `agnosai_genai_span_set_request_model`,
  `agnosai_genai_span_set_error_type`, `agnosai_genai_span_name_suffix`,
  `agnosai_genai_span_full_name_a`. Every setter, and `agnosai_genai_record_usage`, takes span 0
  and does nothing.

### Tests

- **B17:** `tests/orch_crew_runner.tcyr` answers tasks through a stub gateway: token events in every
  mode and their crew id, per-agent cost summed end to end, a wave's in-flight count, event order in
  a DAG, and a timeout's `crew_completed`. A stub that moves the deadline into the past while
  answering task 1 gives a deterministic mid-run timeout. It also closes ADR 020's admitted gap: the
  output filter on the LLM arm now has a test that fails when it is unwired.
- `tests/orch_orchestrator.tcyr` reads the registry from inside a running crew (`running`), and
  checks `pending → running` moves only from `pending` and that a cyclic DAG is left `pending`.
- `tests/core_crew.tcyr`: the recorder sums per agent and keeps its own key.
- `tests/orch_crew_runner.tcyr` checks that an unwatched bus costs nothing, exactly: a parallel or
  DAG LLM crew, and a sequential placeholder crew, allocate the same bytes with a bus nobody
  subscribes to as with no bus at all. Before this check, removing the wave's worker-sender gate or
  its dispatch-time `task_started` gate failed no test; both mutants survived the first review
  round. The existing `per_quiet < per_listened` comparison could not see a single unguarded site,
  as its own comment said.
- 22 mutants across the six parts and the seam, each killed. Seven more, one per event gate (the
  wave's worker sender, `task_started` and `task_completed`; sequential `task_started` and
  `task_completed`; `crew_started`; `crew_completed`), are each killed by the exact check.
- `tests/orch_crew_runner.tcyr` checks that a task's `task_completed` goes out as its own worker
  is joined, not at the end of its batch. A stub holds the second task of a two-wide batch until it
  sees the first task's `task_completed`, for at most 5 s. A runner that joined the whole batch
  before reporting any of it would still be blocked on that worker, so the wait runs out. The
  in-flight and order checks pass under both shapes, and that mutant survived until review.
- `tests/telemetry_wiring.tcyr` checks that a timed-out crew's GenAI span is ERROR: a run whose
  deadline has already passed closes one span, with status code 2. A mutant that kept it OK
  survived until review.

- `tests/orch_scoring.tcyr` (109 → 235 assertions, F7):
  - **Bite 1.** Every existing value assertion passes unchanged. A domain with an embedded NUL
    now scores 0, and the test first checks the parsed domain really holds the NUL. The allocator
    form extracts the same borrowed entries with nothing on the global bump, and answers -1 (not 0)
    for an arena too small for the vec or for a seventeenth tool's grow. Two checks reach the
    domain compare and find nothing on the global bump: explaining and rendering a roster whose
    agent states a domain, and `score_agent_with_tools` on a domain equal to the task's, so the
    compare walks every byte.
  - **Bite 2.** The explanation matches `rank_agents` entry for entry: same index, and a total
    bit-equal to `rank_agents`' and to `score_agent`'s. The weighted components reproduce each
    total exactly. Personality is exactly 0.5, and 1 - 1/3 is exact. Forty tied agents keep input
    order, past the introsort threshold. The JSON is checked field by field and bit by bit, as are
    `limit` (2, 1, the roster size, one past it, 0 and -1), an empty roster's
    `{"winner":null,"candidate_count":0,"candidates":[]}`, and the scorer's exact serialisation.
  - **Exhaustion.** For seven call shapes, two sweeps cover every allocation: a FAIL arena of
    every size below what the call needs, and an allocator that fails only the n-th allocation,
    for every n. Every case must answer 0. The second sweep exists because a FAIL arena always
    repeats a failure on the very next allocation, which hid three unchecked answers.
- `tests/orch_crew_runner.tcyr` (276 → 283): **an explanation's entry 0 is pointer-equal to
  `_agnosai_crew_pick_best_agent`'s pick**. That holds for the solo, mixed and tied rosters, a
  20-agent varied roster whose winner is not the first agent, and the empty roster (no
  candidates, no pick). agnostic's recomputation relies on this.
- `tests/orch_scoring.tcyr` and `tests/orch_hierarchical.tcyr` include `src/strcase.cyr`, which
  the domain compare now needs.
- **F7 mutants: 32 killed, 3 equivalent.** Bite 1: 10, each killed (the NUL compare, both -1
  answers, the arena form leaking to the global bump, each of the four hoisted keys, and a
  NUL-safe copy of the task's domain put back with `str_clone`). The copy mutant survived the
  suite until review. The zero-allocation check explained a roster with no domains, so
  `domain_score` returned before its compare, and the NUL test checks only the answer. Bite 2:
  22 killed. They include a skipped sort, swapped fold arguments, swapped component stores, every
  `limit` boundary, the winner taken from the wrong entry, and each unchecked allocation answer.
  Five survived their first run, and a new fixture killed each: a GPU-against-domain store swap
  (no fixture told those two apart), the required-tools -1 check, the candidates array's grow,
  and two set checks only the single-failure sweep reaches. Three are equivalent and kept as
  defensive checks: the candidates and `unmeasured` arrays' 0 checks, where the next check
  repeats the failure, and the one-element `unmeasured` push, which cannot grow.

- **F6 suites.**
  - `tests/telemetry_otlp.tcyr`: `traceparent` parsing against the W3C example and an
    agnostic-shaped value with top-bit-set halves, and rejection of 54 and 56 bytes, uppercase
    hex (one digit is enough), versions `ff` and `01`, all-zero trace and parent ids, a missing,
    moved or wrong dash, a non-hex byte or flags byte, 0, the empty Str and an exhausted arena;
    `format(parse(x)) == x`; children keep the trace and flags with a fresh span id; two roots are
    two traces; `parentSpanId` emitted only for a child, as exactly 34 bytes after `spanId`; the
    four composed names agree with `agnosai_genai_span_full_name_a`; the pinned attribute order;
    empty attributes absent; `invoke_agent` INTERNAL, the regression guard. The zero-global-byte
    probe now encodes a child span with a composed name.
  - `tests/telemetry_genai.tcyr`: every key's exact spelling; the families re-partitioned (13
    `gen_ai.`, 3 `agnosai.` plus the inline task count, and `error.type` with neither); the four
    constructors; the workflow span **carries** `gen_ai.operation.name` (the old assertion that it
    did not is reversed, citing ADR 023); each operation names itself by its own subject; the bare
    operation for a 0 or empty subject, and `agnosai_genai_span_name_suffix` on its own; every
    setter on span 0.
  - `tests/telemetry_mod.tcyr`: `init_export` leaves sakshi's level and hook unchanged and a second
    call reuses the exporter; `init_tracing` with OTLP takes the JSON hook off (that mutant
    survived until this check); `record_span_in` under a parsed parent, minted mid-flight, as a
    root whose span id is not its trace id's high half, and not at all for an unsampled parent or
    span 0; `span_ctx` is 0 with telemetry off.
  - `tests/telemetry_wiring.tcyr` (30 → 102): a two-task crew queues **exactly** three spans (was
    `>= 1`), every task the workflow's child in its trace; with a traceparent all three are in the
    caller's trace; flags `00` export nothing; a malformed traceparent starts a new root; parallel
    and DAG workers get their parent through the job; a cyclic DAG is one ERROR span with
    `invalid_dag`; the stub chat call receives the TASK's span context; a failed inference is
    `task_failed` twice; `agnosai_hoosh_chat_in` against a refused port records a CLIENT
    `chat gpt-4o` span under the caller's context with an `error.type`, and so does the client's
    live chat pointer, while `agnosai_hoosh_chat` records a root; a tool that answers 0 is
    `no_output`; timeout and cancel carry their `error.type`; with telemetry off a tool call and a
    task allocate exactly what their bare work allocates. **Fix round 1:** a crew with an ASSIGNED
    agent (`tester` / `Tester`) — every earlier crew here was unassigned, so swapping the agent's
    name and key on the runner's `invoke_agent` span survived every suite (mutant M8) — now asserts
    `invoke_agent Tester`, `gen_ai.agent.name` = `Tester`, `agnosai.agent.key` = `tester` and no
    `gen_ai.agent.id`; the refused chat span's `error.type` VALUE is pinned as `connect`, not just
    its key; and each transport kind lowercases (`timeout`, `tls`).
  - `tests/core_crew.tcyr`: the traceparent is a COPY (overwriting the caller's bytes leaves it),
    54 and 56 bytes and 0 store 0, and neither `to_json` nor a round trip carries it.
  - `tests/server_serve.tcyr`: `traceparent` and `Traceparent` through the real handler on
    `POST /api/v1/crews`, `/mcp` and `/api/v1/a2a/receive`; a malformed header is the same 200
    and a new root; `agnosai_route_dispatch_tp_a` and `agnosai_route_create_crew_tp_a` called
    directly. `tests/server_routes_mcp.tcyr` and `tests/server_routes_a2a.tcyr`: the
    `_tp_a` forms answer what the `_a` forms answer, and their spans join the trace. **Fix round
    1:** the traced crew POST also asserts its task's `invoke_agent Tester` span with
    `gen_ai.agent.name` and `agnosai.agent.key` — the span every real crew emits, end to end from
    the wire (M8 now fails three assertions here) — and an unsampled `-00` header is the same 200
    with no span exported, pinning the trust-boundary behaviour the threat model records.
  - `tests/llm_hoosh.tcyr`: both `callptr`s through the client's chat pointer pass the fourth
    argument (0). With three, the callee read a stale register as its span context and the live
    call forwarded it to `agnosai_hoosh_chat_in`, harmless only because the suite never turns the
    exporter on.
  - `tests/orch_crew_runner.tcyr`: a traced placeholder answers what `agnosai_execute_task` does.
- **F6 mutants: 60, all killed.** Bite 1 (span context and encoder) 10, bite 2 (vocabulary,
  names, kind, attribute order) 11, bite 3 (recording and init) 8, bite 4 (the four sites and the
  threading) 20, bite 5 (spec field and HTTP) 11. Three survived their first run and a new
  assertion killed each: `init_tracing` no longer clearing the JSON hook, the chat span minting
  a root instead of a child, and the live chat pointer dropping its fourth argument. One more
  first compiled away (a removed `if` left a dangling `elif`) and was replaced by a semantic
  mutant, which is killed.

### Docs

- **B17: ADR 022** (new), and the ADR index gains its missing rows for 020 and 021 as well as 022.
  ADR 020 gains a dated note: the LLM arm of its filter wiring is now mutation-covered.
- **Roadmap:** B17 moves to *Recently closed*. F3 keeps the approval wiring, `awaiting_approval`,
  the lifecycle state machine and the per-crew `seq`, and builds on ADR 022's semantics.
- **`docs/guides/api-reference.md`:** `GET /api/v1/crews/{id}` said "returns 404 for all
  requests"; it now describes the statuses (`pending → running → completed | failed |
  cancelled`), and a new *Crew events* section documents the stream's events and their order. It
  also says `task_completed` is in dispatch order within a batch, and that a client subscribing
  mid-run can miss that run's or wave's task events. The runner checks for a subscriber once per
  run or wave, as it did at 2.1.4.
- **`state.md`:** the test-seam table has four rows (the hoosh chat pointer), and the standing
  decisions table names ADR 022.

- **F7:** `docs/architecture/overview.md` said "4-factor" and that personality came "via bhava".
  It now says five factors and that personality is a neutral 0.5 reported as `unmeasured`, and
  adds a section on explaining a selection. `docs/guides/crew-patterns.md` showed the oracle
  rustdoc's stale four-factor 0.40 / 0.30 / 0.15 / 0.15 weights. It now shows the five real
  ones, 0.35 / 0.25 / 0.15 / 0.15 / 0.10, plus an explain snippet.
  `docs/development/comparison-crewai.md` said "4-factor" in two tables and in its section 3
  heading, whose table also carried the stale four weights; all three now say five, and the
  section names the explain call. The Rust build it describes had the same five `WEIGHT_*`
  constants. The roadmap marks F7 done and
  corrects its "personality (`null`)". `scoring.cyr`'s header gains *Explaining a selection*,
  and `state.md` an F7 section and a standing-decisions row.

- **F6:** ADR 023 (new); ADR 017 gains an *Amended by 023* note under its status (its table and
  re-check are left as the record); ADR 022 notes the two signatures 023 widened; the ADR index
  gains 023 and marks 017 amended. `docs/guides/api-reference.md` gains *Trace context*: the four
  spans, which routes honour `traceparent`, that a malformed one is never a 4xx, ParentBased
  sampling, export only with `OTEL_EXPORTER_OTLP_ENDPOINT`, and the crew-name cardinality
  caveat. The roadmap marks F6 done (agnostic's half deferred to its re-pin), lists what B7 still
  owes, records the hoosh filing to make (its own span id and `parentSpanId`, then agnosai's
  outbound header), notes on F1 that its tool loop must pass the task's span context, and updates
  the OpenTelemetry-library note. Module headers: `telemetry/genai.cyr` (the pin and the four
  operations), `telemetry/otlp.cyr` (span context; identity is threaded, not thread-local),
  `telemetry/mod.cyr`, `tools/native.cyr`, `orchestrator/crew_runner.cyr`; the
  `benches/orch.bcyr` and `benches/tools.bcyr` notes that said every run built a span.
- **F6, fix round 1:** `docs/development/threat-model.md` gains surface 7, *Inbound trace
  context*: any caller that reaches the three traced routes (anyone, with auth off, the default)
  chooses the trace its spans join and can switch their export off with sampled flag `0`; both
  are recorded as not mitigated and as an accepted risk, and the trust-boundary diagram gains the
  header. ADR 023 records the same choice (*The inbound context is trusted as-is*), the chat
  span's lowercased transport `error.type` set, the opt-in `delegate` tool's unlinked trace and
  the operator switch as out of scope, and that a three-argument `callptr` through the chat
  pointer hands the callee a stale register. `api-reference.md`'s sampling bullet now says the
  header is trusted as-is. The roadmap's B7 gains item 9 (the `delegate` tool's trace) and item
  10 (the operator switch), and two new rows: **B20**, a second live thread moving a crew's cost
  both ways, and **B21**, two drainers sharing the OTLP ring's doc arena at shutdown.

- **The cut:** ADR 022 and ADR 023 move from Proposed to Accepted, and the ADR index with them;
  ADR 017's amendment note says 2.1.5. The roadmap's B17, F6 and F7 rows, and F3's note, name
  2.1.5 instead of a planned release. README's consumer snippet pins `tag = "2.1.5"`, its
  `dist/agnosai.cyr` line count reads 38,905 (2.1.4: 37,619), and its sample test and coverage
  output are current. `state.md` gets its *Now* table, the 2.1.5 section headings, its *Version*
  section and its last-refreshed line. Roadmap **B22** records four comments, three of them in
  `src/`, that still point at `CHANGELOG [Unreleased]` for work that shipped in 2.0.0. A new
  roadmap section, *Moving the cyrius pin to 6.6.15*, records that 6.6.15 is tagged and folds
  sigil 3.13.9; the pin move is not started. That section names what agnosai reaches at 6.6.14:
  - Native TLS offers x25519 only. 3.13.8's P-256 / P-384 ECDH is new API, which native TLS
    first uses in 6.6.15.
  - ECDSA signing (CVE-68) runs only for a TLS server or for a client with a client
    certificate, and agnosai is neither.
  - The fix for HMAC and HKDF state left in dead stack (CVE-68 part B) does apply: every
    outbound handshake's key schedule runs on them.

  It also records that kavach 3.13.2 and libro 2.10.6 pin sigil 3.13.7 and cyrius 6.6.14, so
  they, and then bote, need releases before the move.
- **Release-prep corrections**, from a read-only check of the cut:
  - `state.md`'s *Toolchain* names the 6.6.14 pin, not 6.6.6.
  - Its *Source* table is regenerated from the tree: 112 files, 39,426 lines, `telemetry/`
    2,270.
  - Its *Dependencies* list names 2.1.5's 45 stdlib modules and pins.
  - Its *Tests* and *Benchmarks* sections lead with 2.1.5's 99 suites and 223 rows, and date
    the older figures.
  - Roadmap B16 records that sigil's repo has moved past the fold.
  - The roadmap's F intro no longer points at a **→ next release** marker that no row carries.
  - The ADR index counts the six rows that are not a plain "Accepted".
  - ADR 017 dates 023's acceptance, 2026-10-04.
  - `api-reference.md`'s `GET /ready` example answers `2.1.5`, not 1.1.0.
  - README and the roadmap stop scheduling the `rust-old/` deletion for "the release after
    2.1.0" as if it were still ahead.
  - *Performance* below names the item gate behind each single full-`cyrius bench` figure, and
    adds the release gate's own figures beside F6's.

### Performance

- **No measured change on the `run_crew_*` rows** (B17). `benches/orch.bcyr` built from 2.1.4 and
  from this tree, run interleaved for three rounds, medians: `run_crew_1_task_sequential`
  99.1 → 99.0 µs, `run_crew_10_tasks_sequential` 399.7 → 405.5 µs (per-round means 399–413 µs
  before and 397–413 µs after), `run_crew_10_tasks_parallel_4` 615.4 → 618.9 µs. Those rows go
  through an orchestrator with no event bus, so they build no event on any path and cannot see the
  wave change. What they price is the extra registry lock for `pending → running`, which is below
  their resolution.
- **No measured change on the path the wave change touched** (B17). New rows in `benches/orch.bcyr`
  run a 10-task parallel crew at concurrency 4 through the runner with a sender attached.
  `crew_runner_10_tasks_parallel_4_watched` has a drained subscriber, and `_quiet` has a bus with
  none. The two placeholder rows were built against 2.1.4 and against this tree and run in eight
  interleaved rounds, at a load average of 7–11 from other sessions. Medians, 2.1.4 → now:
  `_watched` 710.6 → 699.1 µs and `_quiet` 648.0 → 641.3 µs. The events' own cost per run (watched
  minus quiet, 22 events) was 59.2 → 63.1 µs. Round-to-round spread was wider than any of these
  differences. The `_llm_watched` / `_llm_quiet` rows answer through the stub gateway and include
  each worker's `token` event. They have no 2.1.4 counterpart, because the stub needs the new seam.
  In the gate run, `_llm_watched` took 1.727 ms and `_llm_quiet` 1.661 ms. The 66 µs difference
  covers 32 events, 10 of them `token`s. The placeholder pair in the same run differed by 60 µs for
  22 events.
- **The component scorers no longer allocate** (F7 bite 1). The four context keys are hoisted to
  module globals, the "medium" default is `core/task.cyr`'s `AGN_JV_MEDIUM`, and the domain
  compare no longer copies. So `agnosai_score_agent_with_tools` allocates nothing, and a test
  checks that with a domain compare that actually runs. The bare entry points still allocate on
  the global bump, but no longer once per component on top of that:
  - `agnosai_score_agent` extracts `required_tools` into a vec on every call: 152 B when the task
    has the key, 0 when it does not.
  - `agnosai_rank_agents` allocates its vec plus a 16-byte entry per agent, 216 B for four
    agents, and the one extraction on top.

  Measured with a harness of `benches/orch.bcyr`'s scoring rows and `run_crew_10_tasks_sequential`,
  built from the tree before F7 and after it. Five interleaved rounds, medians (ranges are
  per-round means):

  | row | before | after | |
  |---|---|---|---|
  | `score_agent_rich_context` | 1,185 ns | 922 ns | −22% |
  | `score_agent_no_context` | 530 ns | 313 ns | −41% |
  | `score_agent_gpu_required` | 560 ns | 353 ns | −37% |
  | `score_agent_domain_mismatch` | 832 ns | 578 ns | −31% |
  | `rank_agents_varied_100` | 95.3 µs | 75.3 µs | −21% |
  | `rank_agents_varied_300` | 302.2 µs | 238.5 µs | −21% |
  | `rank_agents_varied_1000` | 1,049 µs | 850 µs | −19% |
  | `rank_agents_16` | 11.6 µs | 8.2 µs | −30% |
  | `delegate_16_tasks_16_agents` | 187.8 µs | 127.3 µs | −32% |
  | `run_crew_10_tasks_sequential` | 335.7 µs | 330.1 µs | −1.6% |

  The scoring rows' before and after ranges do not overlap. `run_crew_10_tasks_sequential`'s do
  (334.4–347.4 against 325.7–338.6 µs). In a separate bite-1-only run it measured
  343.9 → 328.0 µs without overlap, so call it at most a few percent. Ranking is a small part of
  a crew run.

  A full `cyrius bench` run during F7's development (not the release gate under *Verified*; the
  later F7-era gate logs read within about 2% of it),
  and it agrees with `bench-history.csv`'s 2.1.4 rows: `score_agent_rich_context` 1,208 → 857 ns, `score_agent_no_context` 534 → 292 ns,
  `score_agent_gpu_required` 580 → 329 ns, `score_agent_domain_mismatch` 870 → 553 ns,
  `rank_agents_varied_100/300/1000` 97.2 / 303.0 / 1,060 → 71.9 / 222.6 / 790 µs,
  `rank_agents_16` 11.9 → 7.6 µs and `delegate_16_tasks_16_agents` 191.3 → 122.2 µs.
- **The fold refactor is free** (F7). `_agnosai_score_fold` adds one call per score. Measured
  against bite 1 alone, five interleaved rounds, every row moved between −3.6% and 0.0%, inside
  its spread, so the plan's fallback (leaving `score_agent_with_tools` unrefactored) was not
  needed.
- **New rows** (F7), `benches/orch.bcyr`: `explain_selection_100` 74.1 µs (100 varied agents and the
  rich task, arena reset per call; `rank_agents_varied_100` is 75.3 µs in the same run) and
  `selection_to_value_100` 56.3 µs (all 100 candidates rendered).

- **The span sites cost nothing with telemetry off** (F6). Measured against a pre-F6 build of the
  same tree (B17 and F7 included; the three files F6 shares with B17 taken from the
  `dist/agnosai.cyr` F7 regenerated, which held them exactly), interleaved rounds, medians:

  | row | before | after | rounds | |
  |---|---|---|---|---|
  | `tool_execute_echo` | 3.67 µs | 0.79 µs | 5 | −78.5%; ranges 3.66–3.68 against 0.78–0.80 |
  | `run_crew_1_task_sequential` | 94.2 µs | 92.0 µs | 3 | −2.4%, ranges apart |
  | `run_crew_10_tasks_sequential` | 375.2 µs | 373.6 µs | 3 | −0.4%, ranges overlap |
  | `run_crew_10_tasks_parallel_4` | 452.3 µs | 447.8 µs | 3 | −1.0%, ranges overlap |
  | `crew_runner_10_tasks_parallel_4_llm_watched` | 1.443 ms | 1.384 ms | 3 | −4.1% |
  | `crew_runner_10_tasks_parallel_4_llm_quiet` | 1.377 ms | 1.333 ms | 3 | −3.2% |

  `tool_execute_echo` was mostly instrumentation: a span record and two `clock_epoch_ns` reads per
  call, discarded with no exporter. The crew rows save one span per crew and nothing per task, so
  they barely move. ⚠ **`crew_runner_10_tasks_parallel_4_quiet` read 405.3 → 482.5 µs in the
  full file and is NOT a regression.** That row's level depends on what ran before it in the
  process: run alone, in either order with `_watched`, both builds measure the same (quiet
  549 / 552 µs before, 552 / 548 after; watched 597 / 596 before, 597 / 600 after, two runs
  each), and its level alone (~550 µs) is not its level in the full file (405–482 µs).
- **With telemetry on, a span's encode is cheaper** (F6, `benches/telemetry.bcyr`, five
  interleaved rounds): `otlp_encode_span` 11.76 → 11.00 µs (−6.5%), `otlp_ring_enqueue`
  15.19 → 13.90 µs (−8.5%), `otlp_ring_drain_16` 56.7 → 47.0 µs (−17%), `otlp_ring_drain_256`
  924 → 772 µs (−16.5%). ⚠ These rows re-baseline: the fixture is now a `chat` span, which carries
  two attributes fewer than the old inference span (the agent and task belong to its
  `invoke_agent` parent), and its name is composed. The escape and URL rows did not move.
- **New rows**: `otlp_encode_span_child` 11.54 µs (the same span with `parentSpanId`; +0.5 µs on
  the root), `otlp_span_context_parse` 303 ns, and `otlp_span_context_child` 501 ns, which
  includes the `getrandom(2)` for the 8-byte span id. A span also stops paying for its export
  context on the global bump: it is built on the recorder's stack.
- **What turning telemetry ON costs a crew** (F6 fix round 1). F6 took a crew from one span to
  1 + N, so two rows now price it: `run_crew_10_tasks_sequential_traced` and
  `run_crew_10_tasks_parallel_4_traced` (`benches/orch.bcyr`; the production exporter from
  `agnosai_telemetry_init_export`, the ring drained after every run). A/B against 2.1.4
  (`git archive HEAD`, the same rows added), one process per row, seven interleaved rounds,
  medians [ranges]. ⚠ The baseline is the same crew with telemetry off **plus one idle thread**:
  the exporter's thread alone moves these rows, sequential +20% and parallel −27% (roadmap B20),
  so against a single-threaded baseline the parallel row would read as telemetry making it faster.

  | 10-task crew | 2.1.4 | now |
  |---|---|---|
  | sequential, off + idle thread | 414.4 µs [402.6–416.4] | 400.0 µs [385.8–401.5] |
  | sequential, `_traced` | 427.4 µs [414.9–480.5] | 628.1 µs [612.6–633.6] |
  | **cost of telemetry on** | **+13 µs, +3.1%** (1 span) | **+228 µs, +57%** (11 spans) |
  | parallel_4, off + idle thread | 471.8 µs [468.9–474.4] | 455.6 µs [454.2–462.5] |
  | parallel_4, `_traced` | 486.1 µs [484.8–490.3] | 592.6 µs [588.0–599.4] |
  | **cost of telemetry on** | **+14 µs, +3.0%** (1 span) | **+137 µs, +30%** (11 spans) |

  About 21 µs a span on the sequential crew: the `getrandom(2)` for its id, two clock reads, the
  encode under the ring mutex and its share of the drain. The parallel crew's four workers
  overlap everything but the lock-held encode. Telemetry off is unchanged (rows above). F6
  fix round 1's item gate ran the full `cyrius bench` once, where an earlier row has already left
  a second thread alive: sequential 380.1 → `_traced` 612.8 µs (+233 µs), parallel_4 456.0 → `_traced`
  668.6 µs (+213 µs; that row's range was 592–696 µs, so the controlled A/B above is the figure
  to quote).
- F6's own full `cyrius bench`, one run before fix round 1, agrees with the A/B:
  `tool_execute_echo` 808 ns (`bench-history.csv`'s 2.1.4 row: 3,834 ns), `otlp_encode_span`
  11.06 µs, `run_crew_*` 96.6 / 399.2 / 456.8 µs, the three new rows 11.61 µs / 307 ns / 507 ns.
  The release gate's run (*Verified*) read `tool_execute_echo` 794 ns, `run_crew_*`
  91.8 / 374.2 / 448.3 µs and the `_traced` pair 603.3 / 660.6 µs.
- **`bench-history.csv` gains 223 rows at 2.1.5**: 2.1.4's 212 benchmarks and the 11 new rows
  above. `./scripts/bench-history.sh` was held through B17, F7 and F6, because it stamps
  `VERSION`, and ran once at the cut: unpinned, at a 1-minute load of 0.1 rising to 1.7 (the
  sweep's own load), 11 files, 0 failed. Read these rows against 2.1.3's, not 2.1.4's. 2.1.4's
  sweep was pinned to one CPU at a load of 3–5, so against it the 212 shared rows read a median
  of −5.7%, and rows the interleaved runs above found unchanged move by up to 62%:
  `otlp_post_url_passthrough` 332 → 127 ns, `run_crew_10_tasks_parallel_4` 775.8 → 457.3 µs.
  Against 2.1.3's unpinned sweep the median is +0.0%, with 175 of 212 within ±5%. The rows this
  release claims are the interleaved A/B tables above, and the sweep agrees with them:
  `tool_execute_echo` 788 ns, `score_agent_rich_context` 859 ns, `rank_agents_16` 7.6 µs,
  `delegate_16_tasks_16_agents` 122.3 µs, `otlp_encode_span` 11.06 µs. `tool_registry_has_50_miss`
  reads 185 ns (2.1.3: 142, 2.1.4: 95). 2.1.4 already recorded that row moving within
  overlapping ranges, and this is one sweep, so nothing is claimed for it either way.

### Verified

- **Suite:** 99 suites and 8,573 assertions pass, 0 failed, with wasmtime 49.0.1 (CI pins
  47.0.3), so the WASM paths ran. The suite builds print 23 `undefined function
  '_agnosai_loader_read'` warnings (roadmap B19), as at the integration gate.
- **Gates**, in CI order, all green: `cyrius lib sync --full` (112 files) → `cyrius deps` (118
  locked, 8 commit pins; `cyrius.lock` byte-identical to 2.1.4's) → the lock's pin check →
  `check-symbols.sh` (2,733 definitions in 112 files; the lib checks on both targets) →
  `check-clean.sh` (fmt 223, lint 124, doc 113 and doctest 1 files; `deps --verify` 118; lib
  snapshot 112) → build → `cyrius test` → `cyrius coverage --min 80` (99%: 102/102 files,
  1,616/1,628 functions) → `cyrius distlib --all --check` (both bundles current: 38,905 and 915
  lines, 45 and 6 leaves) → examples (1) → `cyrius fuzz` (4/4) → `cyrius bench` (11 files, 223
  benchmarks).
- **Version:** `VERSION`, `cyrius.cyml`'s interpolation, `AGNOSAI_VERSION`,
  `tests/server_routes_version_pin.tcyr` and this heading agree on 2.1.5, and release.yml's tag
  check and changelog extraction pass for a `2.1.5` tag. `GET /ready` answers
  `"version":"2.1.5"` from `build/agnosai` and from the aarch64 cross-build (6,423,568 B) on a
  Raspberry Pi 4, and both exit 0 on SIGTERM.

## [2.1.4] — 2026-10-03

kavach **3.13.2** and ai-hwaccel **2.4.1**, both moved to cyrius 6.6.14. With them,
`dist/agnosai.cyr` builds without a warning from any code: the three ai-hwaccel 2.4.0 printed
in agnosai's build and every consumer's are gone, and every dep's own pins now name the folds.
No `src/` change but the `AGNOSAI_VERSION` literal. `rust-old/` is still present: like 2.1.1 to 2.1.3, this patch does not carry
the deletion the 2.1.0 notes schedule.

### Changed

- **`ai-hwaccel` 2.4.0 → 2.4.1.** It renames its three `bayan_json_v_obj_get` calls to
  `_by_cstr` and declares bayan 1.5.11, the fold. Its CLI output is unchanged from 2.4.0.
- **`kavach` 3.13.1 → 3.13.2.** It declares sigil 3.13.7 and pins ai-hwaccel 2.4.1 and samay
  1.1.6. Its 3.13.2 behaviour changes reach agnosai's sandbox through three paths:
  - **WASM** (`src/sandbox/wasm.cyr`, `KavachBackend.WASM` under `policy_basic()`): wasmtime now
    runs under kavach's exec seccomp filter, where 3.13.1 left it unfiltered. A host that cannot
    load seccomp (qemu-user) refuses the run with 125. agnosai's CI runs on x86-64 only.
  - **Process** (`src/sandbox/kavach_bridge.cyr`): the capture closes a full stdout (1 MiB),
    so a payload that writes more is cut off by SIGPIPE (141) where it hung or timed out. A
    result keeps its own stderr when the next exec runs. A payload dies with the kavach process
    capturing it, and starts with SIGPIPE at its default.
  - **OCI**: the config's deadline now bounds the runtime (30 s unless the config sets one), and
    the config's stdin reaches it. OCI already reported the runtime's exit status and stderr.
  - **What does not change here:** an unset `config_stdin` is now an empty stdin, but both
    agnosai paths set it (`kavach_bridge.cyr` passes `""`, `wasm.cyr` the input). TCP port
    counts no longer add to the strength score, and agnosai's policies set none.
- **`cyrius.lock`** holds 118 files and 8 commit pins, kavach and ai-hwaccel at their new tags.
  `lib/kavach.cyr` and `lib/ai-hwaccel.cyr` are byte-identical to the tags' `dist/` bundles,
  and they are the only files of `lib/` that change.

### Docs

- **Roadmap B17:** agnostic 0.1.9's six findings about crew events and status. A parallel
  or DAG wave announces every task before it runs. Workers send no `token` events.
  `agent_cost_usd` is always empty. `token` events carry `crew_id: "unknown"`. A timed-out crew
  can report `completed`. The registry never shows RUNNING. They were recorded only in
  agnostic's roadmap; four are confirmed in the 2.1.3 source.
- **Roadmap B18:** the `lt_aggregate_100k_500workers` regression, until now recorded only in
  `state.md`.
- **Roadmap C (upstream):** two kavach issues are open again, both reaching the sandbox.
  - Its pinned exec cannot run uutils coreutils, Ubuntu's default from 25.10.
  - The `basic` seccomp profile lacks `sendto`, which cyrius 6.6.14's TLS uses.

  The sandhi row adds the filing that its chunked-send calls report success to a client that
  has gone: B8's SSE stream.
- **Roadmap C2:** the condition for deleting `_agnosai_signal_default` is met. cyrius 6.5.7
  added `signal_default` to the stdlib. The code was not changed in this dependency-only
  release.
- **Roadmap B16** names kavach 3.13.2 as the version its gaps are re-checked against; 3.13.2
  rebuilt the WASM backend's capture and stdin, which one of them concerns.
- **Roadmap F, "past parity":** the multi-agent gaps from the 2026-10-03 review of the
  project's directions (`agnostic/docs/development/research/2026-10-03-herdr-and-multi-agent-landscape.md`).
  F1–F9 run from a tool-calling loop in `execute_task` and wiring the built hierarchical,
  approval, durable-state and budget code, through OTel GenAI span names, agent-selection
  explanations, protocol currency and compressed hand-offs. Each item that changes
  oracle-defined behaviour needs its own ADR.

### Performance

- **No measured change.** Every `benches/*.bcyr` was built by 2.1.3 and by 2.1.4 (both on cyrius
  6.6.14; only kavach and ai-hwaccel differ). The two binaries ran interleaved, with the order
  alternating and pinned to one CPU, for 3 rounds of all eleven files. Across the 212 benchmarks
  the median is +0.0%, with 144 within ±5%.
- **`server` read +20.7% in that pass and did not reproduce.** Other sessions had pushed the
  1-minute load to 10–12 during it. 8 more rounds of `server` and `harness`, at a load of 6–9,
  give +0.1%: 30 of 33 within ±3%, all within ±5%, and every range overlapping.
- **Outside `server`:** the pass's largest movers, `orch/pubsub_subscribe_at_cap` (−43%) and
  `tools/tool_registry_has_50_miss` (−28%), have overlapping ranges. Two `llm` routing rows
  separate: `route_research_complex` 13.0 → 9.5 ns and `route_all_21_combinations`
  331 → 287 ns. Neither dependency's code runs there, so this is code layout, and neither is
  claimed.
- **`bench-history.csv` gains 212 rows at 2.1.4.** The sweep was pinned to one CPU at a 1-minute
  load of 3–5. Read those rows against the interleaved run above, not against 2.1.3's, which
  were taken at a load of 0.7–1.3.

### Verified

- **Suite:** 99 suites and 8,065 assertions pass, 0 failed, in a plain shell against kavach
  3.13.2 and ai-hwaccel 2.4.1, with wasmtime 49.0.1.
- **Gates:** `check-symbols.sh` on both targets and `check-clean.sh` (fmt, lint, doc, vet, deny,
  `deps --verify`, the lib snapshot, generated sources). Coverage is 99%: 102/102 files and
  1,576 of 1,589 functions.
- **Sibling-free:** CI's steps ran in a replica with an empty dependency cache. `lib sync --full`
  followed by `deps`, run from an empty `lib/`, reproduced `lib/` and `cyrius.lock` byte for byte.

## [2.1.3] — 2026-10-03

Cyrius **6.6.14**, with `sigil` declared at the 6.6.14 fold and bote at 3.3.16, so every
commit pin in the lock names the code `lib/` holds. agnosai's own code now builds without a
warning on 6.6.14. 2.1.2 printed 161 of them in every build of `dist/agnosai.cyr`,
agnosai's and every consumer's. Two of the 161 were real: file reads that could open a file
other than the path they were given. `rust-old/` is still present: like 2.1.1 and 2.1.2, this
patch does not carry the deletion the 2.1.0 notes schedule.

### Changed

- **Cyrius pin `6.6.12` → `6.6.14`.** The compiler changes are in 6.6.13: a wider `Str` →
  `cstring` diagnostic, `f64_le` / `f64_ge` / `f64_trunc` as builtins, and natural alignment
  for every global. 6.6.14 changes no compiler source. The re-provisioned `lib/` moves bayan
  1.5.9 → 1.5.11, sigil 3.13.5 → 3.13.7 and ganita 1.2.9 → 1.2.11, drops the three f64
  wrappers from `lib/math.cyr`, and carries 6.6.14's TLS fixes (new `lib/tls_hostid.cyr`).
  All 112 snapshot files are byte-identical to `git show 6.6.14:lib/<mod>`.
- **`sigil` 3.13.5 → 3.13.7, the 6.6.14 fold.** `dist/sigil.cyr` at 3.13.7 is
  byte-identical to `git show 6.6.14:lib/sigil.cyr`, so the lock's sigil line now names the
  commit (`2c8edf8`) whose bytes `lib/` holds. With 3.13.5 declared, the build compiled the
  fold's 3.13.7 while the lock named 3.13.5.
- **The `path` overrides on `bote`, `majra` and `tyche` are commented out**, as
  ai-hwaccel's already was. While they were active, a local resolve read the sibling
  checkouts and wrote no commit pin for those three. `../bote`'s own `path = "../libro"`
  also vendored libro 2.10.5, where bote 3.3.15's tag resolves 2.10.4. So neither `lib/` nor
  `cyrius.lock` matched what CI, or any consumer, resolves. The working tree now resolves
  exactly as CI does, with 8 commit pins. The local `lib/libro.cyr` had differed from the
  tag's only in its version header.
- **`bote` 3.3.15 → 3.3.16**, released for this one on cyrius 6.6.14 with libro 2.10.6.
  libro 2.10.5 moved its `deps.patra` to 1.15.1 and 2.10.6 its sigil to 3.13.7, the 6.6.14
  folds. Through bote 3.3.15, libro 2.10.4 made agnosai's lock pin patra 1.14.3 while
  `lib/patra.cyr` held the fold's 1.15.1; the pin now names 1.15.1. `lib/bote-core.cyr`
  differs from 3.3.15's only in its version header and the `_bote_server_version()`
  literal, and `src/` calls no bote-core function. `lib/libro.cyr` differs from 2.10.4's only
  in its version header.
- The other four deps were already at their latest tags: majra 2.9.2, kavach 3.13.1,
  ai-hwaccel 2.4.0 and tyche 1.1.0.
- `dist/agnosai.cyr` and `dist/agnosai-guard.cyr` are regenerated.

### Fixed

- **Two file reads open the path they are given.** `_agnosai_loader_read` and durable
  state's `_agnosai_read_file_exact` handed `str_data(path)` to `file_open`, which reads a C
  string. The loader read sits behind `agnosai_load_from_file`,
  `agnosai_load_preset_from_file`, `agnosai_package_import_from_file` and the WASM module and
  package loaders. A `Str` is not NUL-terminated at its length, because a `str_sub` borrows
  its parent's bytes. So a path cut from a longer one opened the longer one, after `is_dir`
  had checked the right one: loading `str_sub(".../agent.json.bak", 0, n - 4)` read the
  backup. Both reads now pass `str_cstr(path)`. agnosai's own callers build NUL-terminated
  paths, but a consumer passing a substring to the loader reached the bug. New assertions in
  `definitions_loader` and `orch_durable_state` fail on 2.1.2. 6.6.13 warns on the old
  spelling.
- **A key holding a NUL byte is matched whole** by `json_transform` and by output
  validation's `required` check. Both looked a `Str` key up through a C-string copy, which
  ended the key at its first NUL, so `a\u0000b` found `a`'s value. They now call
  `bayan_json_v_obj_get_by_str`, which also drops the copy, a global-allocator allocation per
  call. Output validation still copies a key it reports missing. New assertions in
  `tools_builtin_basic` and `orch_output_validation` fail on 2.1.2.
- **No call to the deprecated `bayan_json_v_obj_get` remains.** bayan 1.5.10 deprecates it,
  and the 6.6.14 fold is 1.5.11. The other 151 sites in `src/`, 173 in `tests/` and 3 in
  `benches/` now call `bayan_json_v_obj_get_by_cstr`. Every key at those sites is a literal,
  a literal-valued global or a `str_cstr` copy, and the old name is a one-line forward to
  `_by_cstr`, so they return the same values. Comments that named the old getter now name the
  new one.
- **The six "assigning non-pointer to typed pointer" warnings are gone.** 6.6.12 printed
  them too. `var x = str_from(..)` types `x` as a `Str`, and the bayan accessor or builder
  assigned to it later returns an untyped `i64`. The four locals involved (`resource.cyr` ×2,
  `scoring.cyr`, `serve.cyr`) are now declared `: i64`. A probe compiled both spellings: the
  only codegen change is that the `i64` local can live in a register instead of a stack slot.

### Performance

- **The release is a wash.** Every `benches/*.bcyr` was built by 2.1.2 on cyrius 6.6.12 and
  by 2.1.3 on 6.6.14, and the two binaries ran interleaved with the order alternating: 3
  rounds for all eleven files, then 5 more for `server` and `orch`. Another session's 7-core
  job had pushed the first pass of those two to a 1-minute load of 4–6. Across all 212
  benchmarks the median is −0.8%, with 142 within ±5%. The quiet re-runs give `server` +1.2%
  (25 of 33 within ±3%; the largest, `route_resolve_probe`, is 127 → 134 ns) and `orch` +0.6%
  (70 of 79 within ±3%). The first pass's `server` +6.1% and `orch` −5.0% did not reproduce,
  so neither is claimed. Among the quiet first-pass files the largest movers were
  `replay_buffer_push_1000cap_full` −12.8% and `hw_inventory_from_hwaccel_8gpu_cpu` +6.4%,
  from 3 rounds each and not re-run.
- `bench-history.csv` gains its first rows since 2.0.6: 212 at version 2.1.3, taken at a
  1-minute load of 0.7–1.3. Against 2.0.6's rows, eight releases and two toolchain lines
  back, nothing is attributable to 2.1.3. `lt_aggregate_100k_500workers`, open since 2.0.6 as
  a ~3.6x regression, reads 88.2 → 45.4 ms, still about twice its 2026-08 band.

### Known — in dependencies, unchanged here

- ai-hwaccel 2.4.0, its latest tag, calls the deprecated getter three times in its own bundle
  and declares bayan 1.5.6, where the fold is 1.5.11. Any build that includes it, this one or
  a consumer's, still prints those three warnings.
- kavach 3.13.1 declares sigil 3.12.18. agnosai's own `[deps.sigil]` wins (closest-wins), so
  that pin is never resolved.

## [2.1.2] — 2026-10-01

The toolchain and every direct dependency move to their latest releases, so a consumer
that links `dist/agnosai.cyr` no longer has to pin agnosai's own deps ahead of agnosai
to get current versions. No `src/` change beyond the `AGNOSAI_VERSION` literal.
`rust-old/` is still present: like 2.1.1, this patch does not carry the deletion the
2.1.0 notes schedule.

### Changed

- **Cyrius pin `6.6.6` → `6.6.12`.** 6.6.11's enum-qualifier check is what 2.1.1 fixed
  ahead of time; 6.6.12 builds this tree and its dist unchanged.
- **`sigil` 3.12.18 → 3.13.5 — the 6.6.12 fold.** The declared tag tracks the fold of
  the pinned toolchain (rule 1 of the 2.0.10 notes): `dist/sigil.cyr` at 3.13.5 is
  byte-identical to `git show 6.6.12:lib/sigil.cyr`, so the copy `cyrius deps` keeps
  and the one it skips are the same bytes.
- **`bote` 3.3.13 → 3.3.15** (3.3.14 is libro 2.10.4 + cyrius 6.6.10, 3.3.15 a CI fix;
  neither changes bote source) and **`majra` 2.9.1 → 2.9.2** (toolchain only).
  `kavach` 3.13.1, `ai-hwaccel` 2.4.0 and `tyche` 1.1.0 were already the latest.
  libro arrives through bote at 2.10.4.
- `dist/agnosai.cyr` and `dist/agnosai-guard.cyr` are regenerated; only the version
  header and the `AGNOSAI_VERSION` literal differ. The sidecars are 6.6.12 distlib's:
  `agnosai.deps` drops `sys` (sigil's bundle includes it itself since 3.13.3) and
  `agnosai-guard.deps` drops `io` and `assert` — 45 and 6 leaves.

### Fixed

- **`check-lib-symbols.py` (Rules 4 and 5) evaluates preprocessor conditionals, once
  per shipped target.** sigil 3.13.5 gives eight errno names their BSD values under
  `#ifdef CYRIUS_TARGET_MACOS` and their Linux values under `#ifndef` — `ENOSYS`,
  `ENOTEMPTY`, `ENODATA`, `EOVERFLOW`, `EOPNOTSUPP`, `EADDRINUSE`, `ECONNREFUSED`,
  `ETIMEDOUT`. The gate read both arms as live and failed Rule 4 against kavach, which
  declares the Linux values: a false positive on every target this repo builds.
  Allow-listing the names would also have hidden a real future divergence, so each
  `[release]` target (x86_64-linux, aarch64-linux) is now checked on the lines it
  compiles. String state is carried across lines as the compiler does it, so a line
  inside a multi-line string that starts `#ifdef` stays data. Mutation-checked: a
  changed kavach `ENOSYS` fails on both targets, a divergent constant or `fn` under
  `#ifdef CYRIUS_ARCH_AARCH64` fails on aarch64 only, the same under
  `CYRIUS_TARGET_MACOS` passes, and a fake directive inside a string blinds nothing.
- **The same script now finds dep sidecars under `$CYRIUS_HOME/deps`.** It read only
  `~/.cyrius/deps`, so in the empty-cache replica that certifies a bump it found no
  sidecar and quietly checked a smaller compile set than it reported.

## [2.1.1] — 2026-09-30

### Fixed

- **kavach's backend enum is named by its own name, `KavachBackend`.** kavach renamed
  `enum Backend` to `KavachBackend`, but seven code sites here still spelled `Backend.NOOP` /
  `.WASM` / `.PROCESS` / `.OCI`: `agnosai_kavach_map_backend`, `agnosai_wasm_available`,
  `agnosai_wasm_execute` and `tests/sandbox_kavach_bridge.tcyr`. Up to cyrius 6.6.10 the
  compiler ignored the qualifier of `X.NAME`, so the stale spelling still compiled. cyrius
  6.6.11 checks it and refuses each site with `'Backend' is not an enum`, so 2.1.0 and every
  consumer of its `dist/agnosai.cyr` fail to build on 6.6.11. `dist/agnosai.cyr` is regenerated
  and carries the fix. On the pinned 6.6.6 the fixed source builds the same binary as the old
  one; nothing changes at runtime. The cyrius pin stays **6.6.6**.

## [2.1.0] — 2026-09-26

`rust-old/` is **scheduled for deletion in the release after this one.** This release is the
audit that decided it: every item and every `#[test]` in the Rust tree was read against the
Cyrius tree. Every `.rs` file has a Cyrius counterpart and nothing outside `rust-old/` depends
on it. The easy findings are fixed below, and each has a test that fails on the old code. The
rest is roadmap B4–B16, with the deletion checklist beside them; every Rust spec stays reachable
as `git show 2.1.0:rust-old/…`.

### Security

- **JSON routes answer 415 to a body that is not declared JSON.** `POST /api/v1/crews`,
  `/api/v1/agents/definitions`, `/api/v1/approvals`, `/api/v1/a2a/receive` and `/mcp` never read
  `Content-Type`. With auth off — the default — a cross-site `text/plain` POST, which needs no
  CORS preflight, could start a crew. `application/json` and `+json` subtypes pass, parameters
  and case are ignored, and a bodiless POST such as `cancel` needs no type. The check runs after
  auth, so a bad token is still 401 first. New: `agnosai_content_type_is_json`,
  `agnosai_route_dispatch_ct_a` (the old dispatch entry points treat the body as JSON, as before).
- **Sandboxed process and OCI tools get an empty stdin, not the server's.** kavach reads a null
  `config_stdin` as "inherit the parent's", so every tool read agnosai's own stdin — a terminal
  or a supervisor's pipe — and one reading to EOF blocked on it.
- **An IPC write to a departed peer no longer kills the process.** It was a plain `write(2)`, so
  a closed peer raised SIGPIPE, whose default action is to terminate. It is now
  `sendto(MSG_NOSIGNAL)` (falling back to `write` for a non-socket), and reads and writes retry
  `EINTR`. Under the old code the new test dies with exit 141.
- WASM execution ignores SIGPIPE, as the spawn path already did.

### Fixed

- **A query string no longer makes a route 404.** Routing compared the whole request target, so
  `GET /health?probe=1` was a 404; the query is now cut off before routing.
- **HEAD works on every GET route** — 200 with GET's headers and `Content-Length`, no body.
  It was 405, which fails load balancers that health-check with `HEAD /health`.
- **RFC 3339 timestamps apply their zone offset.** `02:00:00+02:00` parsed as `02:00:00Z`,
  silently wrong by the offset; a malformed zone or trailing junk is now rejected.
- **pub/sub and audit timestamps are wall-clock time.** Both stamped `clock_now_ns`
  (CLOCK_MONOTONIC — time since boot) into fields documented as epoch time.
- **The load tester bounds its requests.** A target that accepted and never answered hung a
  worker forever; each request now has a 30 s budget. Pages over sandhi's 256 KiB default were
  counted as failures; the cap is now 16 MiB. The per-request header set went on the no-free
  global allocator — up to 100k a run — and now uses the worker's scratch arena. Completion
  logs the throughput its comment promised.
- **AGNOS tools report their own failure.** The detail went through one process-wide global, so
  concurrent calls — up to 100 server workers — could swap each other's errors. It is now a
  per-call out-parameter of the transport. Parse failures carry bayan's message, and path
  segments are percent-encoded, so a `note_id` of `my note` asks for `/api/notes/my%20note`
  instead of failing.
- **UUID ids accept the simple, braced and `urn:uuid:` spellings** as well as the hyphenated one,
  and all of them look up the same entity.
- **MCP requires `"jsonrpc": "2.0"`**, as JSON-RPC 2.0 does; a request without it is 422.
- **Re-requesting a pending approval replaces it cleanly.** It listed the task twice, and the
  superseded waiter, at its timeout, deleted the newer registration. It now rejects at once and
  leaves the new one alone.
- **Leaks.** The rate-limit stats accessors dropped a 32-byte majra snapshot on every call, and
  the pressure sweep calls them. The relay stats accessors dropped a 48-byte one. Every WASM
  module load left a staged copy in `/tmp` — 56 had built up on the dev box — and
  `agnosai_wasm_module_free` now removes it.

### Added

- `agnosai_relay_message_release` — delivered relay messages have been refcounted since majra
  2.9.0, and a subscriber had no way to drop its reference.
- `agnosai_wasm_module_free`, and an error rather than a crash if a freed module is executed.
- `.dockerignore` — `COPY . .` was sending `rust-old/`, ~13 GB with its cargo `target/`, as
  build context.
- `examples/wasm-tools/hello-tool/`, the Rust tool-SDK example that
  `docs/guides/adding-wasm-tools.md` already linked to, copied out of `rust-old/`.
- `docs/guides/getting-started.md` rewritten for the Cyrius build (it was the scaffold stub),
  and `docs/development/performance.md` rewritten for `cyrius bench` (it described
  `cargo bench`).

### Changed

- Comments corrected where the dependency or the code had moved on: the relay timestamp and
  capacity (fixed in majra 2.6.5), `pq_enqueue`'s clamp (majra 2.6.2), the stated reason bhava is
  not ported (it is a missing Cyrius port, roadmap B5), the fleet hub banner, and the WASM
  manager note.
- `tests/server_auth_vectors.cyr` records the commit that holds the test signing key, which
  lives only under `rust-old/`.
- Tests: fleet behaviours the Rust suite asserted and no Cyrius suite did — capability matches
  on two nodes and a second capability, Suspect nodes excluded, unregistering one of two, a
  Draining node never placed, allocation moving to another device, device filters by type,
  checkpoint values and the active run's identity, broadcast targets.

## [2.0.10] — 2026-09-26

### Changed

- **Toolchain `6.6.2` → `6.6.6`, and all six dependency pins.** A dependency that is folded
  into the cyrius stdlib is pinned to exactly the version the new toolchain folds — never to a
  newer tag that has not been folded yet. sigil's repo is at 3.13.2; 6.6.6 folds **3.12.18**,
  so that is the pin (and `dist/sigil.cyr` at 3.12.18 is byte-identical to 6.6.6's
  `lib/sigil.cyr`).

  | dep | was | now | |
  |---|---|---|---|
  | cyrius | 6.6.2 | **6.6.6** | |
  | sigil | 3.12.16 | **3.12.18** | = the 6.6.6 fold |
  | bote | 3.3.8 | **3.3.13** | |
  | majra | 2.7.2 | **2.9.1** | |
  | kavach | 3.12.5 | **3.13.1** | |
  | ai-hwaccel | 2.3.22 | **2.4.0** | `path` commented out — see below |
  | tyche | 1.0.1 | **1.1.0** | |

  Arriving with the toolchain rather than declared: sandhi 1.9.16 → 1.9.17, sakshi 2.5.1 →
  2.5.2, patra 1.14.1 → 1.14.3, bayan 1.5.5 → 1.5.6, sankoch 2.7.14 → 2.8.0; transitively
  through bote, libro 2.10.0 → 2.10.3.

  **Verified rather than assumed:** every vendored bundle hashes identical to its pinned tag's
  `dist/` (all eight: the six above plus libro and patra); `lib/` matches the 6.6.6 snapshot
  111/111; the installed snapshot matches the cyrius `6.6.6` tag 111/111; and a resolve that
  takes every dependency from `git` + `tag` into an empty `lib/` — what CI does — produces
  the same 117 file hashes as the local one. The local `../patra` checkout is at 1.15.0, which
  6.6.6 has not folded; the resolver refused it ("refusing to overwrite stdlib leaf 'patra'")
  and kept the fold's 1.14.3.

- **`[deps.ai-hwaccel]`'s `path` is commented out.** `../ai-hwaccel` sits one commit past its
  2.4.0 tag — a docs cleanup that changes only comments in `dist/ai-hwaccel.cyr` — and a local
  `path` beats the tag, so a local build would have compiled untagged bytes while CI compiled
  2.4.0. It now resolves from `git` + `tag` like sigil and kavach. Uncomment it once the sibling
  is back on a tag. (The same override had been compiling 2.3.23's bytes against the 2.3.22 pin,
  and tyche 1.0.2's against 1.0.1 — both banner-only differences.)

- **Sandboxed tools run under a stricter kavach.** Both fail closed and both apply to the
  process/OCI backends through `policy_basic()` and to cx guests: from kavach 3.12.8 a 32-bit or
  x32 syscall under a kavach seccomp filter kills the process, and from 3.12.9 `clone` with any
  `CLONE_NEW*` flag and the new mount API are killed and `clone3` returns `ENOSYS` — a tool that
  creates namespaces (a nested container runtime, `bwrap`, `unshare`) now dies with SIGSYS. cx
  guests no longer inherit agnosai's descriptors ≥ 3, and `sandbox_exec` no longer skips its
  output scan on a stale flag.

- **ai-hwaccel 2.4.0 changes what `agnosai_hw_inventory_detect` reports** — a GPU listed by both
  Vulkan and CUDA/ROCm/Metal appears once, a software Vulkan device (lavapipe) is no longer a
  GPU, and integrated-GPU memory is real and shared. Nothing in this tree calls it; it is
  exported for consumers of `dist/agnosai.cyr`.

- **Durable state keeps an operator's file mode.** cyrius 6.6.6's `file_write_atomic` carries an
  existing file's permission bits across the replace. Measured with a write → chmod 0600 →
  rewrite → restart → read-back probe on both toolchains: 6.6.2 re-widened the snapshot to 0644
  on the next save; 6.6.6 keeps 0600. The default path is unchanged (file 644, state directory
  755, read-back intact).

- **`ipc_bind` no longer deletes whatever is at the socket path** (majra 2.8.1). A regular file
  is refused, not unlinked, and so is a socket a live server is still accepting on — a second
  instance can no longer silently take over a running server's clients. Only a provably stale
  socket (one that refuses a connect) is removed. agnosai keeps this; `tests/orch_ipc.tcyr` now
  pins both refusals and checks that the file and the live socket survive (47 → 52 assertions).
  ⚠ `file_exists` cannot see a Unix socket — it `open`s the path, which fails with ENXIO — so
  the test checks presence with `xstat`.

- **The rate-limit key cap is now bounded by time, not by count, under a strict rate.** majra
  2.8.1's `ratelimit_evict_stale` skips any bucket that has not refilled to burst, so agnosai's
  zero-threshold pressure sweep no longer evicts a key sprayed within the last 1/rate seconds.
  Measured with a 200,000-fresh-key spray through agnosai's limiter: at the default 100 req/s
  the peak held at **4,352** (as on majra 2.7.2); at 1 req/s it reached **72,447** (4,352 on
  2.7.2). Memory stays bounded — by one refill interval of keys. majra's sweep is also ~115×
  cheaper under that spray (it no longer allocates, and compacts tombstones). majra has no call
  that evicts regardless of fill; one is requested in majra's
  `docs/development/issues/2026-09-26-agnosai-ratelimit-no-way-to-enforce-a-key-cap.md`, with a
  repro run on both tags. Roadmap **B4** adopts it when it ships; `src/server/rate_limit.cyr`
  and ADR 021 state the current bound.

- **Child processes the dependencies spawn now die with agnosai.** 6.6.6's `lib/process.cyr`
  sets `PR_SET_PDEATHSIG = SIGKILL` in every child it forks for kavach, ai-hwaccel and sigil
  (the background-spawn verb, whose contract is to outlive its caller, excepted).

- **Benchmark min/max mean something different from this release on.** 6.6.6's `lib/bench.cyr`
  takes min/max only from windows at least 100× the clock's worst-case error (otherwise they
  report the mean) and accounts in picoseconds, so averages move by up to ~1 ns. Compare
  2.0.10+ rows' min/max with earlier rows' only with that in mind.

- **CLAUDE.md no longer makes Rust parity a correctness bar.** `rust-old/` is history, not a
  spec: when the Cyrius code or a dependency does it better, the better code stays, and a
  Rust flaw is never copied forward. The `# Parity oracle:` header in 97 `src/` files is now
  `# Origin:` — a pointer to where a module came from, nothing more.

### Fixed

- **agnosai's Unix-socket IPC now works on aarch64.** majra 2.7.2 issued a raw x86 `fchmod`
  (91), which aarch64 Linux runs as `capset(2)`; the bind failed closed and IPC could not bind
  on that arch at all. majra 2.9.1 uses the per-arch `sys_fchmod`. Verified under
  `qemu-aarch64`: `tests/orch_ipc.tcyr` fails "binding a Unix socket succeeds" and then SIGSEGVs
  on the 6.6.2 baseline, and passes 47/0 on this release; `orch_durable_state` passes on both.
- **Three comment lines the 6.6.5 cyrlint reads as untracked deferrals** now carry `#skip-lint`:
  6.6.5's cyrlint joins a phrase wrapped across comment lines and folds case, so it matched
  prose the 6.6.2 linter never saw. All three are prose, not deferrals —
  `src/server/auth.cyr:425` (the wait-for-a-third-instance rule), `src/tools/mod.cyr:39`
  (quotes retired text), `benches/core.bcyr:384`.
- **`src/fleet/cost_planning.cyr`'s note on the frame budget** described the pre-6.6.5
  `oversized array local` note, which carried no file:line, and cited `parse_decl.cyr:89`. It
  now cites `:122` and describes 6.6.5's located `warning:`; the 122,864 / 122,872-byte boundary
  was re-verified on 6.6.6.
- **The aarch64 syscall peer is re-vendored**: `lib/syscalls_aarch64_linux.cyr` now carries
  `SYS_UNLINKAT = 263` (6.6.2's was 35), matching 6.6.6's translation row — an un-re-vendored
  peer would run `nanosleep` for `sys_unlink` on aarch64.

### Removed

- **All seven entries in the lib-collision allowlists** — every collision they deferred is
  fixed upstream at the pinned versions. kavach 3.12.9 prefixed its vendored error layer
  (`kavach_syserr_*`), `attestation_result_new` (`kavach_attestation_result_new`) and
  `InjectionMethod` (`KAVACH_INJECT_*`, which retires the `STDIN` aliasing), and dropped the
  unused `agnosys_*` helpers; majra renamed `_sub_new` → `_majra_sub_new`.
  `scripts/check-symbols.sh` now reports 0 divergent and 1 identical duplicate, down from 5
  divergent and 12 identical at 2.0.9, and the build's 19 duplicate-fn warnings are gone. (The
  `_sub_new` entry was already stale: majra renamed it in 2.7.1, which 2.0.8's pin bump took.)
  With the entries deleted, Rules 4 and 5 guard those names again. The one remaining duplicate
  is `uname_release`, byte-identical in `lib/sigil.cyr` and the newly pulled `lib/sys.cyr`, with
  `UTS_RELEASE` agreeing on every target; nothing here calls it.

## [2.0.9] — 2026-09-12

### Fixed

- **`SYS_DUP2` is x86_64-only — the aarch64 cross-build could never compile.**
  `src/sandbox/spawn.cyr` wired the child's stdio with three raw
  `syscall(SYS_DUP2, fd, n)` calls. aarch64 Linux has **no `dup2` syscall at all**
  (only `dup3`), so `SYS_DUP2` is undefined there and the cross-build failed with:

      error:lib/agnosai.cyr:19584:25: undefined variable 'SYS_DUP2' (missing include or enum?)

  Now calls the stdlib wrapper `sys_dup2(oldfd, newfd)`, which exists on both
  targets and translates to `dup3(oldfd, newfd, 0)` on aarch64. Surfaced by
  **agnostic**, whose `Cross-build aarch64` step compiles the vendored bundle —
  the x86_64 build never touched this path, so it shipped green.


## [2.0.8] — 2026-09-11

### Changed

- **Toolchain `6.5.35` → `6.6.2`, plus five dependency pins.** 6.6.0 made
  `Result` / `Option` / `Either` a two-register `(tag, payload)` value and deleted
  the `payload()` accessor.

  | dep | was | now |
  |---|---|---|
  | cyrius | 6.5.35 | **6.6.2** |
  | sigil | 3.12.9 | **3.12.16** |
  | bote | 3.3.7 | **3.3.8** |
  | majra | 2.7.0 | **2.7.2** |
  | kavach | 3.12.2 | **3.12.5** |
  | ai-hwaccel | 2.3.18 | **2.3.22** |

  The bote bump is load-bearing rather than routine: bote ≤ 3.3.7 pinned majra
  2.7.0, whose `_sub_new(chan, filter_fn)` collides with libro's
  `_sub_new(pattern)` at a different arity — a silent "last definition wins"
  warning through 6.5.36 and a **hard error** from 6.5.37 on.

- **Three value-form binds in `src/orchestrator/ipc.cyr`.** `agnosai_ipc_bind`,
  `agnosai_ipc_accept` and `agnosai_ipc_connect` each bound majra's `Result` with a
  single `var` and called the one-argument `result_unwrap`. Both halves are now
  bound and `result_unwrap(tag, val)` takes the pair. Behaviour is unchanged —
  the guards already tested `is_err_result` correctly.

### Note — every `callptr` dispatch audited, none affected

⚠ **A clean build is not evidence for this class.** `callptr` targets a runtime
function pointer, so the compiler cannot see that a callee returns a pair; a
`Result` through `callptr` is silently truncated to its tag with **no diagnostic**.
agnosai compiles with zero errors, which says nothing either way.

All ten `callptr` sites were traced to their full fp target sets and every target's
return form read from source — `inference_queue.cyr:367`, `retry.cyr:178`,
`discovery.cyr:105`, `native.cyr:381`/`414`, `remote_registry.cyr:199`,
`agnos.cyr:223`/`227`, `loader.cyr:600`, `load_testing.cyr:259`. **No reachable
target is pair-returning.** The reason is structural, not luck: agnosai's transport
contract is out-param based — return `0` on success and write the payload through
`&out` — so no payload ever travels in a return register.

⚠ **Latent hazard worth knowing before anyone touches it.** `agnosai_hoosh_chat`
(`src/llm/hoosh.cyr:671`) is `: i64` with five error paths encoded as error `Str`s,
which makes it the natural candidate to become `: Result` some day. If it does,
`_agnosai_crew_infer_fp` would tail-forward a pair out of a `: i64` fn,
`retry.cyr:178`'s `callptr` would bind the tag alone, and `agnosai_is_retryable(1)`
would classify every error as non-retryable — retry dying silently, with nothing to
see. Changing that signature means revisiting that `callptr`.


## [2.0.7] - 2026-08-24

### Added

- **`[lib.guard]` — a lean trust-boundary profile**, published for downstream consumers that want
  agnosai's safety leaves without the orchestration engine. `cyrius distlib guard` →
  `dist/agnosai-guard.cyr`, **915 lines**, four modules: `src/units.cyr` + `src/strcase.cyr` +
  `src/server/output_filter.cyr` + `src/server/prompt_guard.cyr`.

  The two leaves are the two directions across a trust boundary: **output_filter** scans what LEAVES
  (secrets and PII on the way out) and **prompt_guard** scans what ARRIVES (injection heuristics over
  untrusted prose, plus a system-prompt wrapper). `strcase.cyr` is present only because prompt_guard needs
  its case-insensitive contains.

  Requested by **thoth**, which needs secret/PII redaction before model output reaches its feed, its
  `/save` exports and its persisted conversation store — and which cannot reasonably vendor the 37,595-line
  full fold to get ~500 lines of pure scanning. The alternative on the table was thoth hand-extracting the
  two files, which is a fork by another name: it goes stale silently and the next fix here never reaches
  it. A profile keeps one source of truth, the same reason sit publishes `[lib.read]` and sankoch publishes
  `[lib.zlib]`.

  **Closure verified by BUILDING it, not by reading it** — and the first attempt was wrong, which is the
  point worth recording. `output_filter.cyr` calls only stdlib (str/vec/sakshi/alloc), `_uc_decode_utf8`
  (which lives in the cyrius **stdlib** at `lib/unicode/`, not here), and two helpers. Inspection said both
  helpers were in `units.cyr`; the consumer's build then failed with
  `undefined function '_agnosai_to_ascii_lower'`, because that one actually sat in **`src/llm/retry.cyr`** —
  behind the LLM layer, whose absence is the entire point of the profile. Closing the profile by adding
  `retry.cyr` would have dragged in the engine surface (and its `rng_uniform` dep on tyche) and defeated it.

### Changed

- **`_agnosai_to_ascii_lower` moved `src/llm/retry.cyr` → `src/units.cyr`.** It is a generic ASCII helper
  with no LLM content, sitting beside its sibling `_agnosai_is_digit`, and `src/server/output_filter.cyr`
  calls it too. Cyrius has ONE flat namespace regardless of file, so **every existing caller is unaffected**
  and `dist/agnosai.cyr` is byte-equivalent apart from the moved definition. With the move, `[lib.guard]`
  closes on two modules as intended and a consumer builds clean. `dist/agnosai-guard.deps` therefore names only stdlib leaves
  (alloc, io, str, string, vec, unicode, sakshi) and **none of the six `[deps.X]` git bundles the full
  fold needs**. That is the point of the profile: `dist/agnosai.cyr` cannot currently be vendored
  standalone, because `dist/agnosai.deps` omits those bundles (`kavach_*`, `ratelimit_*`, `sha256`,
  `dispatcher_*`, `accel_*`, `rng_uniform` are used in the fold and defined nowhere in it). This profile
  has no such gap.

  No source change: both modules ship exactly as they are, so the full `[lib]` fold is unaffected.

## [2.0.6] — 2026-08-23

### Changed — Cyrius pin 6.5.34 → 6.5.35, bote 3.3.3 → 3.3.7, majra 2.6.7 → 2.7.0

Primarily a dependency-and-toolchain release. The only `src/` change is the
version-drift fix below; no `tests/` file changed, and the suite is the same
work — 98 suites, 7,940 assertions, 0 failed, identical to 2.0.5.

`libro` **2.8.10 → 2.8.12** arrives transitively through bote. The other four
direct deps were already at the newest upstream tag and did not move: `sigil`
**3.12.9**, `kavach` **3.12.2**, `ai-hwaccel` **2.3.18**, `tyche` **1.0.1**.
⚠ The GitHub tags endpoint does **not** return tags in version order — reading
its first row is how a "latest" gets picked wrong (`3.9.x` sorts above `3.12.x`
alphabetically). Every pin here was chosen from a `sort -V` of the full tag
list, and cross-checked against each sibling's `VERSION`: all eight repos have
`VERSION` == local tag == remote tag, so nothing is prepared-but-untagged — the
trap that bit the 2026-08-12 four-repo sweep.

### Performance — the pin bump is pure codegen, and it is measurable here

⭐ **`git diff --stat 6.5.34 6.5.35 -- lib/` is EMPTY.** The folded stdlib is
byte-identical across the two pins, so this bump moves the code generator and
nothing else — which makes a clean A/B possible: same `src/`, same `lib/`, two
compilers. Measured on this binary via a `CYRIUS_HOME` shim:

| | 6.5.34 | 6.5.35 |
|---|---|---|
| `build/agnosai` | 5,156,712 B | **5,119,848 B** (−36,864, −0.71%) |
| frame (`%rbp`-relative) accesses | 163,654 | **154,077** (−5.9%) |

6.5.35's linear-scan picker can finally time-share a register: intervals now
expire under loop-aware liveness, and the lifetime cap that made expiry pointless
is gone. The −5.9% here is an independent consumer measurement of the −4.9%
cyrius reports on `cycc` itself.

⚠ **No runtime win is claimed, and that is deliberate.** Cyrius measured one at
best-of-7 and it **collapsed to ±2% at best-of-25** — noise. Smaller binaries
using more registers is the honest result; anything more would need a benchmark
that shows it.

### Fixed — `/ready` and the MCP handshake announced **1.1.0**

`AGNOSAI_VERSION` (`src/server/routes/mod.cyr`) was still the Rust oracle's
**1.1.0** while `VERSION` had read 2.x since **2026-08-14** — so every `/ready`
response and the MCP `initialize` `serverInfo` reported a version that had not
been current for **six releases**. Now `2.0.6`, confirmed on the wire against a
running binary rather than inferred from the rebuild:

```
GET /ready       {"status":"ready","version":"2.0.6"}
POST /mcp init   "serverInfo":{"name":"agnosai","version":"2.0.6"}
```

(`/health` returns `{"status":"ok"}` and carries no version field — only
`agnosai_route_ready` and `agnosai_mcp_*` read the constant.)

The stale rationale is what preserved it: the comment said 1.1.0 was deliberate
"because VERSION bumps only once parity lands", which was true only while VERSION
*was* 1.1.0. The binding rule in the same comment — *"Must track the root VERSION
file"* — is the one that survived.

⚠ **The three tests covering this field cannot catch it, by construction.**
`server_routes_health.tcyr` (x2) and `server_routes_mcp.tcyr` assert the response
against `AGNOSAI_VERSION` — the symbol, not the file — so they are self-referential
and stay green at any value. **Both halves of the missing guard are added below.**

### Verified rather than assumed

- **bote's four releases reach consumers, not this binary.** `src/` calls
  **zero** of bote-core's functions — deliberate, and documented at
  [`src/server/routes/mcp.cyr`](src/server/routes/mcp.cyr): the oracle uses bote's
  protocol types *as types only* and declines its `Dispatcher`, so agnosai
  transcribes the wire shapes. The bundle grew **236 → 249** functions and the
  binary executes none of them. What did land — the WebSocket idle-deadline fix
  (3.3.7), `content.cyr` joining the core profile (3.3.6), the `bote_`-prefixed
  cancellation family (3.3.5) — is for whoever links `dist/agnosai.cyr`.
- **All 24 majra entry points this repo uses are signature-identical** across
  2.6.7 → 2.7.0 (`cpq_*`, `ipc_*`, `relay_*`, `ratelimit_*`, `incoming_*`,
  `queue_item_*`). 2.7.0 grew five internal struct layouts; agnosai reads exactly
  **one** majra struct by raw offset — `ratelimit_stats`'s 32-byte result at
  0/8/16/24, in `src/server/rate_limit.cyr` — and that function is **byte-identical**
  between the two tags. None of the new `pubsub_*`, heartbeat or parallel-DAG
  surface is reachable from here.
- **Every vendored bundle hash-matches its pinned tag** (all seven), so the local
  build — where `path = "../NAME"` wins — and CI, which has no sibling checkouts
  and resolves `git` + `tag`, compile identical bytes. `majra` and `ai-hwaccel`
  both sit one docs-only commit past their tag, which is exactly when this stops
  being true by accident.
- **`cyrius.lock` moves exactly three hashes** — `bote-core`, `libro`, `majra`,
  the three bundles that actually changed. The two commit-pinned deps (sigil,
  kavach) are untouched and all 108 stdlib entries are unchanged, which is an
  independent confirmation that the 6.5.34 → 6.5.35 fold is byte-identical. Each
  new hash matches the corresponding `git show <tag>:dist/…`.
- **`patra` stays at 1.13.10 and the pin/overlay agreement holds.** 6.5.35 folds
  1.13.10 and libro 2.8.12 declares 1.13.10, so `check-clean.sh`'s lib-snapshot
  rule — which allows **no** file to differ — passes 108/108.

### Added — two gates for the two blind spots this release walked into

Both are **mutation-verified**: each turns red when the defect it guards is
reintroduced, and green again when it is not.

**1. `AGNOSAI_VERSION` can no longer drift** — `tests/server_routes_version_pin.tcyr`
(new, 4 assertions) reads the root `VERSION` **file** and compares the constant
against it, plus a well-formedness check so a truncated read cannot pass by
matching an equally broken constant. `scripts/version-bump.sh` gains the matching
pre-flight refusal, so a bump that would ship a wrong `/ready` fails **before
anything is written** — preserving the script's checked-before-written property.

⭐ **The mutation demonstrates the blind spot rather than asserting it.** Restoring
the real historical value (`1.1.0`) makes the new suite fail — while
`server_routes_health` and `server_routes_mcp` run **2 passed, 0 failed** on the
identical mutation. That is the structural gap, measured.

**2. A divergent `fn` shared by two deps now fails the build** —
`scripts/check-lib-symbols.py` grows **Rule 5**, with `scripts/lib-fn-allow.txt`
as its deferral list. Rule 4 covers `var` and enum members on the reasoning that
cycc *warns* for a duplicate `fn`; it does warn, and **nothing gated on the
warning**. The shape mirrors Rule 4: duplication is not the defect, **divergence**
is — bodies are compared with comments and whitespace normalised, so upstream
reindentation is not a false positive. Current state: **6,047 fn names, 12
identical duplicates (silently benign), 6 divergent** (all allowlisted with a
verified reason).

⚠ **Writing the gate found a second dangerous collision, worse than `_sub_new`.**
`attestation_result_new` is `(passed) -> fl_alloc(16)` in sigil and
`(backend) -> alloc(48)` in kavach — two unrelated constructors sharing a name,
kavach's winning. A sigil caller would pass a bool where a backend id is expected
and read kavach's `trust` **integer as a vec pointer**, on an attestation path.
Safe here only because it is **dead in this compile set**: neither library calls it
internally and `src/` never mentions attestation, both verified by grep. Owed
upstream — one of the two must prefix the name. The other four kavach↔sigil
divergences are the same vendored `agnosys` layer with prefix-renamed constants
whose enums agree numerically on every shared variant (verified), so they are
nominal rather than semantic — ⚠ but that agreement is **incidental, not
contractual**, and the allowlist says so.

### Fixed — documentation

- **README's "Usage as a Library" was the opposite of true.** It said
  `cyrius.cyml` "has no `[lib]` stanza", that "there is no `dist/` bundle", and
  that "a `[deps.agnosai]` block would not resolve" — while the manifest carries a
  **111**-module `[lib]` stanza and `dist/agnosai.cyr` has shipped since the
  `dist lib` commit. It steered consumers away from the very bundle this release
  restamps. Rewritten with the working `[deps.agnosai]` block, the `.deps` sidecar
  (45 stdlib leaves), and why `src/main.cyr` is deliberately excluded. A duplicated
  "resolution is single-pass" sentence went with it.
- **README's sample gate output was stale**: `99 passed` → **98**, and coverage
  `1561/1561 (100%)` → **1578/1585 (99%)**.

### ⚠ Inherited from libro, for consumers with a persisted chain

libro 2.8.11 and 2.8.12 each changed the entry-hash preimage, and 2.8.12 also
changed the Merkle construction (RFC 9162 domain tags; an odd trailing node is
**promoted** rather than self-paired) and the tree-head signature, which now
covers `tree_size`, `timestamp` and `algorithm` instead of the root alone.
**A chain written by libro ≤ 2.8.10 will not verify under 2.8.12**, and neither
will proofs or anchors over it.

**Nothing in agnosai migrates.** `src/` has no `libro_*` / `chain_*` / `merkle_*`
/ `anchor_*` call site at all: [`src/orchestrator/audit.cyr`](src/orchestrator/audit.cyr)
is agnosai's own hash chain, keyed per-process from `random_bytes` and
deliberately never snapshotted by `agnosai_durable_state`. But the migration does
reach **anyone serving a durable audit trail behind bote's `libro_*` tools through
`dist/agnosai.cyr`** — re-export and re-anchor before upgrading.

### ⚠ Found, NOT fixed — a ~3.6x regression this release only *revealed*

The benchmark sweep had not been run since **2026-08-13** — 10 days and 5
releases. Running it here surfaced three real regressions that **predate this
release** and that nothing reported, because nothing ran:

| benchmark | 08-1x avg | 2.0.6 | |
|---|---|---|---|
| `lt_aggregate_100k_500workers` | ~24 ms | **88.2 ms** | ~3.6x |
| `durable_load_miss` | ~2.6 us | **4.50 us** | +73% |
| `durable_load_hit` | ~4.2 us | **6.45 us** | +54% |
| `run_crew_10_tasks_parallel_4` | ~497 us | 572 us | +15% |

⭐ **The pin bump is NOT the cause, and that was measured rather than assumed.**
Same source, two compilers, via the `CYRIUS_HOME` shim:

| | 6.5.35 | 6.5.34 |
|---|---|---|
| `lt_aggregate_100k_500workers` | 88.536 ms | 88.928 ms |
| `durable_load_hit` | 6.414 us | 6.463 us |
| `durable_load_miss` | 4.456 us | 4.630 us |

Identical within noise — 6.5.35 marginally *faster*. Nor is it the source under
the benchmark: `src/tools/builtin/load_testing.cyr` and `benches/tools.bcyr` both
differ from the 08-13 baseline by **reindentation plus one divide-by-zero guard**,
so `_b_workers(500, 200, 3, …)` measures identical work.

`lt_aggregate`'s full recorded history says what shape this is: **~80-88 ms**
through 2026-07-31, **~26 ms** from 2026-08-03, **~23-25 ms** by 08-11 — and
**88.2 ms** today. Today's figure is the *pre-optimisation* value, so an
improvement that landed 2026-08-03 has been defeated somewhere in the 40 commits
since. It reproduces at ±0.6% across three runs; it is not noise.

⚠ **`fleet_reach_barrier_3nodes` is NOT one of them**, and an earlier reading here
said it was. Against the 08-1x *average* (2.03 us) today's 2.04 us is unchanged;
the apparent +38% came from differencing a single 08-13 row that was an outlier
low. **Bound against a period band, never one row** — the same lesson this
CHANGELOG recorded at 2.0.5 about the "99 suites / 8,038 assertions" comparator.

**Not fixed here** — attributing it means bisecting 40 commits, which is its own
piece of work and does not belong in a dependency bump.

### Known — the `lib/`↔`lib/` `fn` collisions themselves

Six `fn` names are defined by two dependencies with **different bodies**. All six
are now behind Rule 5's allowlist with a verified reason, so a *seventh* fails the
build; these are the standing deferrals, each owed a prefix upstream:

| name | libraries | why it is safe here |
|---|---|---|
| `_sub_new` | majra, libro | different arity **and** size (`fl_alloc(40)` vs `alloc(24)`); libro's wins; agnosai calls none of majra's `pubsub_*`, its only caller |
| `attestation_result_new` | sigil, kavach | 16 B vs 48 B, unrelated constructors; **dead in this unit** — no caller in either library or in `src/` |
| `wrap_syscall` | sigil, kavach | same body, library-specific error constructor |
| `syserr_print` | sigil, kavach | same body, `SIGIL_ERR_*` vs `KAVACH_ERR_*` arms |
| `agnosys_run_capture` | sigil, kavach | same body, library-specific error construction |
| `agnosys_run_checked` | sigil, kavach | same body, library-specific error construction |

The bottom four are safe because the two `SysErrorKind` enums agree numerically on
every shared variant (`SYSCALL_FAILED=1`, `INVALID_ARGUMENT=2`,
`PERMISSION_DENIED=3`, `WOULD_BLOCK=4`, `MODULE_NOT_LOADED=5`, `NOT_SUPPORTED=6`),
verified 2026-08-23. ⚠ **That agreement is incidental, not contractual** — if
either library reorders its enum these become live defects, and nothing but the
allowlist note will say so.

A further **12** duplicates are byte-identical after normalisation (kavach and
sigil vendoring the same `agnosys` helpers); Rule 5 counts them and stays silent,
because last-definition-wins is genuinely harmless there.

## [2.0.5] — 2026-08-22

### Changed — bote 3.3.2 → 3.3.3, libro 2.8.8 → 2.8.10, patra 1.13.9 → 1.13.10

Carries a **process-killing defect fix** up the chain. AgnosAI is the middle link
in `agnostic → agnosai → bote → libro → patra`, and none of it reaches the
product tier any other way.

**libro 2.8.9 — `PatraStore` read from another thread killed the process.**
`patrastore_open` prepared its `SELECT` and `COUNT` statements once and cached
the handles in the store; patra's SQL parse scratch is **per-thread**
(`patra_init`: *"Install this (main/foreign) thread's TLS block so the per-thread
SQL parse scratch (sql.cyr) resolves."*). A statement parsed on the opening
thread and executed on another dereferenced TLS that was not there — no
diagnostic, no error return, no unwind. Found by Agnostic, which serves a durable
audit trail from a sandhi worker pool: the first HTTP request to one endpoint
took the whole server down while every other route kept working.

AgnosAI does not read a PatraStore off-thread itself, so nothing here changes
behaviour — but any consumer that does is exposed, and Agnostic is one.

**libro 2.8.10 — declares the patra it is built against.** 2.8.9 still said
`[deps.patra] = 1.13.9`. ⚠ `cyrius deps` applies a declared dep's copy *on top of*
the `lib sync --full` snapshot on every resolve, so that tag would **downgrade**
`lib/patra.cyr` for everything downstream the moment the cyrius stdlib folds
1.13.10 — the same transitive downgrade bote 3.3.2 had to unpick.

**patra 1.13.10 — `patra_init` no longer clobbers the host's log level.** Its last
line was an unconditional `sakshi_set_level(SK_WARN)`, process-global, so any host
that had configured its own level silently lost every INFO line the moment it
opened a database. It suppressed nothing of patra's own: patra's entire sakshi
surface is one `sakshi_error`, which passes at WARN regardless.

### Changed — Cyrius pin 6.5.32 → 6.5.34

⚠ **This is what turns CI green, and it is inseparable from the libro bump above.**
`main` had been **red since `5e025a7`**, failing the *Cleanliness check* step on one
line:

```
lib: patra.cyr differs from the 6.5.32 snapshot
```

patra is folded into the Cyrius stdlib, so `lib/patra.cyr` comes from the pinned
snapshot — but `cyrius deps` applies a *declared* dep's copy on top of that snapshot
on every resolve, and libro 2.8.10 declares `[deps.patra] = 1.13.10`. Against a
6.5.32 pin, which folds **1.13.9**, that overlay put a file in `lib/` that did not
match the snapshot, and `check-clean.sh`'s lib-snapshot rule allows **no** file to
differ — deliberately:

> **No file is allowed to differ.** An allowance for `sakshi.cyr` lived here from
> 2026-08-05 to 2026-08-07 and is gone: the tree built 2.4.7 while the pin shipped
> 2.4.8, silently reverting the `i64::MIN` decimal fix.

**Cyrius 6.5.34 folds patra 1.13.10**, so the pin and the overlay now agree and
`lib/` matches the snapshot with **zero files differing** — verified byte-for-byte
against `git show 6.5.34:lib/patra.cyr`. Re-certified end to end on 6.5.34: `cycc`
differs between patch releases even when `lib/` does not, so the build and the whole
suite were re-run rather than assumed.

⚠ **Read this as a sequencing rule, not a one-off.** Taking a patra version through a
transitive `[deps.patra]` obliges a Cyrius pin that folds the same version. The
delivery path is `patra tag → fold into the cyrius stdlib → cyrius release → consumer
pin bump`, and a consumer sitting between steps 2 and 4 fails this gate every time.
The two halves are one change; splitting them is what produced a red `main`.

### Changed — kavach 3.11.15 → 3.12.2

⚠ **An earlier draft of this entry said `[deps.kavach]` "deliberately stays at
3.11.15".** That was true when written and is no longer: the reason given was that
*"the sibling tree is at an untagged 3.12.x under active development"*, and 3.12.2
is now tagged and pushed. The reason expired, so the pin moved. What has **not**
changed is the discipline it was protecting — `path = "../kavach"` stays deleted
from the block, so `tag` is the only resolution source and a local checkout can
never vendor work-in-progress into the lock.

Three additive releases, none of whose new API AgnosAI calls:

- **3.12.0** — `config_env`: a caller-supplied payload environment (`config_env`,
  `kv_envp_from_vec`, `confine_capture_input_env`). Honoured by the process
  backend, `sandbox_spawn`, and the OCI spec's `process.env`.
- **3.12.1** — the command blocklist made a rootfs'd sandbox unable to run a
  shell, so most images could not start.
- **3.12.2** — `config_workdir` was decorative: its only reader was the WASM
  backend's `--dir` preopen, so every process- and OCI-backend caller ran at `/`.

**No source change was needed, and that is measured rather than assumed.**
AgnosAI's kavach surface across `src/sandbox/*.cyr` is `config_new`,
`config_backend`, `config_timeout_ms`, `config_network`, `config_policy_seccomp`,
`config_agent_id` and `config_externalization` — none of the new API.
`SandboxConfig` grew **112 → 120 bytes** with `env` *appended*, so no existing
field offset moves, and this repo reads the struct only through kavach's own
accessors regardless.

⚠ **The `BACKEND_COUNT` class was re-checked BEFORE the bump, not after.** That
defect (2.0.4) was a `lib/`↔`lib/` duplicate `var` — silent under Cyrius's flat
symbol table and invisible to `check-symbols.sh`, which scans `src/` only. Every
top-level `fn`/`var`/`enum`/enum-member across this repo's **real** compile set
(`[deps].stdlib` + each dist's `.deps` sidecar + every dep dist) was diffed with
3.11.15 swapped for 3.12.2: kavach adds **8 names** and introduces **zero** new
cross-file collisions — 84 before, the same 84 after. The build agrees — the
duplicate-`fn` warning count is **20 before and 20 after**, the same 20 names,
with **0 undefined-function warnings**.

⚠ **A live value-divergent duplicate was found while doing that. It is NOT fixed
here, and it is worse than a name clash.** `STDIN` is `var STDIN = 0;` in
`lib/io.cyr` (the POSIX fd) and `STDIN = 2` in kavach's `enum InjectionMethod`;
last-definition-wins resolves it silently, and the compiler warns for neither a
`var` nor an enum member.

**Measured in this repo's exact dependency set, not inferred:** `io.cyr` wins, so
`InjectionMethod.STDIN` becomes **0** — and `ENV_VAR` is **also 0**. The two
members are **indistinguishable in the emitted binary**, so both guards in kavach's
`credential.cyr` fire on both kinds of reference: a secret the caller asked to be
delivered on **stdin** takes the ENV_VAR branch and is exported into the sandbox's
**environment** instead. A probe asserting
`InjectionMethod.STDIN == InjectionMethod.ENV_VAR` exits 1 against these dists.

**Nothing here is exposed today** — `grep -rn 'secretref\|SecretRef\|credential_\|inject_via' src/`
returns **zero** hits in this repo and in Agnostic, so no call site reaches it. It is
recorded rather than quietly carried, because the wrongness is already compiled in
and the next caller of `secretref_stdin()` inherits it.

⚠ **kavach's own 713-assertion suite cannot catch this.** Which definition wins
depends on the *consumer's* include ordering, so the defect exists only in
downstream binaries. Filed upstream with a repro
(`kavach/docs/development/issues/2026-08-22-injectionmethod-stdin-aliases-env-var.md`)
rather than worked around here — a consumer-side rename fixes nothing, because both
definitions live in `lib/`.

The lock commit-pins kavach at `37f55c26` (tag `3.12.2`).

## [2.0.4] — 2026-08-20

### Changed — kavach 3.11.14 → 3.11.15, ai-hwaccel 2.3.17 → 2.3.18, Cyrius pin 6.5.31 → 6.5.32

Picks up a **memory-safety fix in the dependency pair**, found while linking AgnosAI in-process into
agnostic.

Both libraries defined `var BACKEND_COUNT` — 10 in kavach, 18 in ai-hwaccel. Cyrius has one flat
symbol table with last-definition-wins and is **silent** on a duplicate `var`, so in this binary the
constant resolved to **18**. kavach uses it as the bounds check in `_backend_fp` over a **10-slot**
table (`_backend_table[320]` at `BACKEND_SLOT_SIZE = 32`), so the guard admitted ids 0–17 and
`_backend_slot(17)` read 224 bytes past the end — then `backend_dispatch_exec` `fncall2`s the
result. kavach's own comment says the check exists to stop exactly that: *"an out-of-range id would
otherwise index `_backend_table[320]` out of bounds and load a wild function pointer."*

Measured in this repo, not inferred: a probe returning the constant as its exit code printed **18**
before the bump and **10** after. `AIHW_BACKEND_COUNT` correctly reads 18.

Nothing caught it. The compiler warns on a duplicate `fn` and is silent for `var`; every
`check-symbols.sh` in the ecosystem — including this repo's — scans `src/` only, so a `lib/`↔`lib/`
collision between two dependencies is invisible. This build had zero undefined-function warnings
throughout.

### Not changed — no source edits were needed

The upstream fix also renamed `enum Backend` → `KavachBackend` / `AiHwBackend`. This repo calls
`Backend.WASM`, `Backend.NOOP`, `Backend.PROCESS` and `Backend.OCI` at 8 sites in
`src/sandbox/{wasm,kavach_bridge}.cyr` and needs **none of them touched**, because in Cyrius an enum
**qualifier is cosmetic** — `Backend.WASM` and `KavachBackend.WASM` both resolve to the member
`WASM`, with the type name playing no part in resolution. Verified: all four values assert correct
against the new dists.

⚠ The corollary is worth carrying: since only member names resolve, renaming an enum *type* does not
protect its *members*. kavach's `PROCESS`, `WASM`, `OCI`, `NOOP` remain generic and unprefixed. They
collide with nothing in the current fold, but that is luck rather than design.

⚠ Also still present, and known: kavach and sigil share the whole `syserr_*` family
(`syserr_pack`, `syserr_new`, `syserr_kind`, `syserr_errno`, `syserr_message`, `result_print_err`,
`is_syscall_err`, `wrap_syscall`) plus several `agnosys_*` helpers, and ai-hwaccel redefines
`path_exists` against kavach's. These warn at build time — they are `fn`, not `var` — so they are
visible rather than silent. Deferred deliberately.

The pin bump also clears real drift: the manifest said 6.5.31 while the installed toolchain was
6.5.32, so `lib sync --full` and `deps` were provisioning from a version the manifest did not name.

## [2.0.3] — 2026-08-20

### Changed — Cyrius pin 6.5.30 → 6.5.31, bote 3.3.1 → 3.3.2, majra 2.6.6 → 2.6.7

Also closes the toolchain drift that broke the 2.0.2 CI run: with the pin at
6.5.31 it now equals the installed wrapper, so `cyrius lib sync --full` and
`cyrius deps` provision from the same version the manifest names. That mismatch
— pin 6.5.27 against a 6.5.30 wrapper — is what wrote a lock CI could not
reproduce.

### Removed — the defensive `[deps.patra]` shim

2.0.2 carried `[deps.patra] tag = "1.13.9"` purely to stop a lagging transitive
sibling downgrading the folded patra. That is now fixed at the source, so the
shim is gone (20 lines, including its explanatory comment):

- **libro 2.8.8** moved its `[deps.patra]` 1.13.8 → 1.13.9
- **bote 3.3.2** took libro 2.8.8 (and majra 2.6.3 → 2.6.6, cyrius 6.5.20 → 6.5.31)
- **majra 2.6.7** moved its `[deps.sigil]` 3.12.7 → 3.12.9
- **agnosai** takes bote 3.3.2 and majra 2.6.7 here

Verified in a sibling-free tree with git-tag resolution — the only shape that
exercises the bug, since `path = "../patra"` masks it on any developer machine.
With the shim removed: `lib sync --full` lands patra **1.13.9** and `cyrius deps`
leaves it at **1.13.9** (it previously rewrote it to 1.13.0), resolving libro
2.8.8 and bote 3.3.2 from tags, 8 commit-pinned.

Gates in that same sibling-free tree: `check-symbols.sh` green (2,639
definitions / 112 files), `check-clean.sh` **OK** across all eight sub-gates,
build OK.

### Verified — every folded-module pin in the dependency closure

The patra defect was found by accident, so the closure was swept
systematically: every `[deps.X]` where X is a module the toolchain folds,
compared against what the pinned toolchain actually ships
(`head -3 ~/.cyrius/versions/6.5.31/lib/<X>.cyr`). Five such declarations exist
across agnosai / bote / libro / majra / kavach, and all five now match:

| repo | folded dep | tag | 6.5.31 folds |
|---|---|---|---|
| agnosai | sigil | 3.12.9 | 3.12.9 |
| libro | sigil | 3.12.9 | 3.12.9 |
| libro | patra | 1.13.9 | 1.13.9 |
| majra | sigil | 3.12.9 | 3.12.9 |
| kavach | sigil | 3.12.9 | 3.12.9 |

majra's sigil pin was the last mismatch. It was never observed downgrading
anything — agnosai and libro both pin 3.12.9 directly, so one of them always won
— but that is resolution *order*, not correctness, and it is the exact shape
that broke this repo's CI through patra.

⚠ **If a future toolchain bump moves the folded patra again**, the failure
returns via whichever sibling lags — the invariant is that every
`[deps.patra]` in the chain equals what the pinned toolchain folds. Check with
`head -3 ~/.cyrius/versions/<pin>/lib/patra.cyr`.

## [2.0.2] — 2026-08-20

### Added — `[lib]` stanza + `dist/agnosai.cyr` library bundle

AgnosAI is now consumable as a normal Cyrius dependency, not only as a binary. `cyrius.cyml` gains a
`[lib]` stanza and `cyrius distlib` emits `dist/agnosai.cyr` (37,252 lines) plus the
`dist/agnosai.deps` sidecar (45 stdlib leaves). Downstream consumers declare it the way AgnosAI
declares majra and kavach:

```toml
[deps.agnosai]
git = "https://github.com/MacCracken/agnosai.git"
path = "../agnosai"
tag = "2.0.2"
modules = ["dist/agnosai.cyr"]
```

The driver is Agnostic 2.0.1, which is being ported Python → Cyrius against `python-port/` as its
oracle — the same exercise this repo ran against `rust-old/`. Embedding is the only way to reach
`agnosai_orchestrator_submit_crew` (async crews returning a crew id immediately), the fleet stack,
the learning stack and `durable_state`: none of those has an HTTP route, and `POST /api/v1/crews` is
synchronous with its SSE channel torn down at crew finish, so live progress is unreachable over the
wire. `README.md`'s "AgnosAI is a binary, not a `[deps.agnosai]` package" note is now obsolete.

Three things the module list has to get right, all verified:

- **Order is `src/main.cyr`'s include order fully expanded through the nine `mod.cyr` hubs** —
  Cyrius resolves forward references in a single pass, so a leaf listed after its consumer breaks
  the build. Each hub is listed *after* its own leaves; no hub defines anything before its first
  `include` (checked for all nine), so its trailing definitions must land last. Only
  `telemetry/mod.cyr` (36 defs), `sandbox/mod.cyr` and `server/routes/mod.cyr` (22 defs, no
  includes) carry any.
- **`src/main.cyr` is deliberately absent.** Its last two lines —
  `var _agnosai_exit_code = main(); _agnosai_exit_process(_agnosai_exit_code);` — are top-level
  statements that run at include time, so a consumer linking them would start a server on include.
  Its own header has said so since the port. Verified absent from the bundle: the only occurrence of
  either symbol is inside a comment.
- **The hubs' own `include` lines are harmless.** `cyrius distlib` strips every `include` directive
  (both `lib/` and `src/`) from each bundled module and records the `lib/` leaves in the sidecar
  instead — `cbt/commands.cyr:3145-3149`. The bundle contains zero `include` lines. That is what
  makes listing a hub alongside its leaves safe, rather than requiring the hubs to be flattened by
  hand.

111 modules declared, 111 emitted, bundle self-check green. Verified end to end from a consumer
project that links the bundle and reaches three separate corners of it — `agnosai_percentile_i64`
(`src/order.cyr`), `agnosai_uuid_v4`/`_version` (`src/id.cyr`) and
`agnosai_orchestrator_new`/`_crew_count` (`src/orchestrator/orchestrator.cyr`) — building and exiting
42.

⚠ **Consumers must NOT also declare `unicode` in their own `[deps].stdlib`.** The sidecar lists it
(AgnosAI calls `unicode_category`), and `unicode` is the only stdlib module that is a package
*directory* rather than a single file. Declaring it in both places makes `cbt` emit an unexpanded
`include "lib/unicode.cyr"` and the consumer build fails with `cannot open include file:
lib/unicode.cyr`. Filed upstream at
`cyrius/docs/development/issues/2026-08-19-agnostic-sidecar-package-dir-double-declare.md` with a
two-line repro; until it lands, omit the declaration and let the sidecar supply it.

⚠ **`AGNOSAI_VERSION` at `src/server/routes/mod.cyr:44` still reads `"1.1.0"`** and is untouched
here — it is the one place the number is duplicated, and it feeds `/ready` and MCP `initialize`. Its
comment calls the value deliberate ("the number always names something that actually shipped"), but
that rationale predates 2.0.0/2.0.1 actually shipping, so by the comment's own rule it is now stale
and both endpoints under-report. Left as a separate decision rather than bundled into this release.

### Fixed (pre-release) — `cyrius.lock` was written by a newer toolchain than the pin

Caught in CI before 2.0.2 was released. The `[lib]` commit carried a `cyrius.lock` whose 108 stdlib hashes are **6.5.30**'s while `cyrius.cyml` still
pinned **6.5.27**. CI installs the pin, provisions `lib/` from the 6.5.27 snapshot, and then
disagrees with the lock — the stdlib never lands in scope and the build dies with the whole floor
missing: `ARENA_FULL_SPILL`, `SK_*`, `SYS_WRITE`, `ACCEL_*`, the `Str` type, and 162 reachable
undefined functions across sandhi / bayan / sigil / majra.

Proof, for `lib/patra.cyr`:

| | sha256 |
|---|---|
| 6.5.27 snapshot | `39bbf19f1a7b3eab4c5e21d5df23897882d57a7e4ef4d483125c89eec03bf07e` |
| 6.5.30 snapshot | `4e0b1bcfba2fcca2bca2bfc12af9be0e090e9e980ecf73f5e3c6a9eb1d3f9113` |
| lock as committed | `4e0b1bcfba2fcca2bca2bfc12af9be0e090e9e980ecf73f5e3c6a9eb1d3f9113` |

Eleven modules moved in that lock diff — `dynlib`, `fdlopen`, `libro`, `async`, `freelist`,
`sandhi`, `patra`, `tls_native_keysched`, `sankoch`, `tls_native_hs12`, `tls_native_hs13`.

**Cause.** The dist-target work ran `cyrius lib sync --full` and `cyrius deps` on a machine whose
toolchain had been upgraded to 6.5.30 while the manifest still pinned 6.5.27. Both commands
provision from the *installed* toolchain, not the pin, so `lib/` and the lock were rewritten at
6.5.30 and committed. Local builds stayed green throughout precisely because the polluted `lib/`
matched the polluted lock — the mismatch is only observable where the pin is honoured, i.e. CI.

⚠ **The CLI warns about exactly this and the warning was read past.** `cyrius --version` prints
`manifest-pin: 6.5.27 (drift — wrapper is 6.5.30)` whenever the installed toolchain differs from
the pin. Treat that line as blocking before any `lib sync` / `deps` / commit.

**Fix.** Pin moved 6.5.27 → 6.5.30 so pin and lock agree, then `cyrius lib sync --full`,
`cyrius deps`, `cyrius distlib`. Verified: all 108 stdlib lock entries byte-match the 6.5.30
snapshot, `cyrius deps --verify` 114 verified / 0 failed, `check-symbols.sh` green (2,639
definitions across 112 files), `cyrius distlib --check` reports current, build green.

The 6.5.30 pin also picks up seven stdlib folds (sakshi 2.4.11, patra 1.13.9, yukti 2.3.8,
niyama 1.0.7, mabda 4.1.0, ganita 1.1.4, yantra 1.0.3).

### Fixed (pre-release) — transitive `libro` downgraded the folded `patra` in CI

`check-clean.sh` reported `lib: patra.cyr differs from the <pin> snapshot` and the build then lost
patra's surface. The chain is **agnosai → bote → libro 2.8.7**, whose `[deps.patra] tag = "1.13.8"`
resolves on top of the `lib sync --full` snapshot on every resolve. Measured in a sibling-free
worktree: `lib sync --full` lands patra **1.13.9**, then `cyrius deps` rewrites it to **1.13.0**.

On a machine with a `../patra` checkout the `path` wins and the downgrade never happens, which is
why this is invisible locally and fatal in CI. `deps --verify` does not catch it either — the lock
is regenerated *from* the downgraded file, so it agrees with itself.

Fixed with a defensive `[deps.patra] tag = "1.13.9"` in this repo, matching what 6.5.30 folds —
the same shape as the `[deps.sakshi]` fix already recorded in `check-clean.sh`. Verified: patra
stays at 1.13.9 across `lib sync --full` → `cyrius deps` in a sibling-free tree.

⏳ **This pin is a shim, not the cure.** The plan is to bump `libro` and `bote` off patra 1.13.8,
move all three to cyrius 6.5.31, and then drop this block again.

### Fixed (pre-release) — `gen-presets.sh --check` reported "stale" unconditionally

The script did `cyrius fmt "$tmp" > "$tmp.fmt"` and read `$tmp.fmt` back. `cyrius fmt` formats the
file **in place** and prints nothing on stdout — that is its contract, not a defect — so
`$tmp.fmt` was always empty. `--check` therefore compared the real 434-line
`src/definitions/presets_data.cyr` against nothing and always said "stale", and the write path
would have replaced the committed file with a 1-line stub.

Fixed by formatting in place and reading `$tmp` back. The committed generated file was never
actually stale: it is byte-identical after the fix, and `--check` now reports "up to date".

### Fixed (pre-release) — 178 files failing `cyrius fmt --check`

Pre-existing and unrelated to the pin: **75 of 112 `src/` files failed identically under 6.5.27 and
6.5.30**, so this is not formatter drift introduced by the bump. It went unnoticed because
`release.yml` — the tag-triggered workflow that shipped 2.0.1 — runs install → `lib sync` → `deps`
→ build and has **no cleanliness, symbol, or test step**; only `ci.yml` runs `check-clean.sh`.

Swept with `cyrius fmt` across the same file set the gate checks (`src/**.cyr`, `tests/**.tcyr`,
`benches/**.bcyr`, `examples/**.cyr`). The change is continuation-line indentation only —
`git diff -w` over those trees is empty. `dist/agnosai.cyr` regenerated to match (unchanged at
37,252 lines).

Gate now reports: `cleanliness check OK — fmt, lint, doc, vet, deny, deps --verify, lib snapshot,
generated sources all clean`, `check-symbols.sh` green (2,639 definitions / 112 files), build green.

## [2.0.1] — 2026-08-18

### Changed — Cyrius pin 6.5.21 → 6.5.27

Part of the ecosystem-wide ML/AI-arc toolchain realign. `cyrius lib sync --full` re-vendored the
version-matched stdlib snapshot; suite **7940/7940 across 98 suites**, unchanged.

⚠ **The pin move is what broke `scripts/check-clean.sh`**, exactly as the sigil section below
predicts. The 6.5.21 fold shipped sigil **3.12.7**, which is why `[deps.sigil] tag = "3.12.7"`
matched it; 6.5.27's fold ships **3.12.9**, and since `cyrius deps` overlays a declared dep's copy
onto the fold on every resolve, the old tag put a stale `lib/sigil.cyr` back over the synced one:
`lib: sigil.cyr differs from the 6.5.27 snapshot`. Fixed by moving the tag to 3.12.9 — now
byte-identical to the snapshot, 107 of 108 folded files match.

⛔ **The thin-sigil selection described below is NOT in `cyrius.cyml`.** `[deps.sigil]` still reads
`modules = ["dist/sigil.cyr"]`. Every other change in this release landed — the manifest is 66 lines
with zero comments, `scripts/lock-refresh.sh`, `scripts/hooks/pre-commit` and the *Lockfile is
honest* CI step are all gone — but the module selection is not, so the tag remains coupled to the
toolchain fold and **this failure will recur on the next pin bump**. The tag bump is a workaround,
which is precisely what that section set out to avoid. One likely reason it was never applied: the
eight modules it names are **not sufficient** — agnosai also calls `sha256_hex`, which lives in
`src/hex.cyr`. The working set is nine: `crypto_scratch`, `mul64`, `bignum`, `bigint_ext`, `sha_ni`,
`sha256`, `hex`, `hmac`, `rsa` — matching the pattern libro and kybernet already use.

- **`[deps.kavach]` `3.11.13` -> `3.11.14`** and **`[deps.tyche]` `1.0.0` -> `1.0.1`** (tyche's frozen
  1.x surface), alongside the sigil bump above.
- **`[deps.ai-hwaccel]` `2.3.16` -> `2.3.17`.**

### Changed — kavach 3.11.12 → 3.11.14, sigil 3.12.7 → 3.12.9, tyche 1.0.0 → 1.0.1

**sigil 3.12.9 is the one with teeth here.** It moves the RSA sign, blind and
CRT workspace off shared `cbank()` lanes into function-scope locals, and makes
secret zeroization per-CALL rather than per-lane. `agnosai_serve` verifies RS256
bearer tokens under `sandhi_server_run_pooled`, whose workers are **real OS
threads**, so on the old pin two concurrent verifies could alias a lane — and
the per-lane wipe could zero a sibling's in-flight secret mid-sign.

**kavach 3.11.13** renames its fourteen bare `err_*` constructors to
`kavach_err_*`. agnosai calls none of them — verified across `src/` and
`tests/` for `err_*`, `syserr_*`, `wrap_syscall`, `is_syscall_err` and
`result_print_err` — so it is a clean bump.

### Changed — sigil is a THIN dependency, not the whole library

`[deps.sigil]` took `dist/sigil.cyr` — **1,084 KB and 1,163 functions** — for
the three symbols agnosai actually calls: `rsa_pkcs1v15_verify_sha256` and
`rsa_pubkey_from_der` (RS256, `src/server/auth.cyr`) and `hmac_sha256`. It now
takes eight source modules (~165 KB): `crypto_scratch`, `mul64`, `bignum`,
`bigint_ext`, `sha_ni`, `sha256`, `hmac`, `rsa`.

This is the pattern the tree already used and agnosai alone ignored — libro and
kybernet both select thin sigil sub-bundles, and the manifest even carried a
note that a consumer taking `dist/sigil.cyr` builds with
`warning: large static data (10794336 bytes)`.

It also removes a CI failure at the root rather than working around it.
`sigil.cyr` is the one dep file that is **also** in the cyrius stdlib fold, and
`check-clean.sh` requires every folded file to byte-match the snapshot. While
this dep pulled `dist/sigil.cyr`, `cyrius deps` overlaid the tag's copy onto the
fold's, so any tag but the fold's 3.12.7 produced
`lib: sigil.cyr differs from the 6.5.21 snapshot`. Selecting source modules
means `deps` never writes `lib/sigil.cyr` at all: the fold keeps it, the gate is
satisfied, and the tag moves independently of the toolchain — so 3.12.9's
thread-safety fix lands for real.

### Removed — the cyrius.lock pre-commit dance

CI's *Lockfile is honest* step diffed the committed lock against its own clean
resolution and failed on any difference. That required a developer to
hand-produce a byte-equal lock while every local `cyrius deps` / `build` /
`tests` rewrote it with zero commit pins — two requirements in direct conflict.
The lock landed wrong **five times**, and `scripts/lock-refresh.sh` plus a
`scripts/hooks/pre-commit` guard had grown to paper over it.

All three are gone. **CI resolves the lock and publishes it as an artifact.**
The protections that carried real signal are untouched: `cyrius deps` fails on
an unresolvable tag, `deps --verify` confirms the lock matches `lib/`, and the
lib-snapshot diff catches a dep downgrading a folded module.

### Changed — `cyrius.cyml` is configuration again

200 lines, 132 of them comments, down to 76 with none. The rationale lives in
this file and `docs/development/`.

### Fixed — `durable_state` segfaulted reading a snapshot path that is a directory

**orchestrator/durable_state** — `_agnosai_read_file_exact` classified a
directory as `-EISDIR` only *after* `xlseek(fd, 0, 2)` returned a negative,
documented as the measured behaviour: "opening a directory succeeds, the seek
then fails `-EINVAL`". That measurement was taken on a **tmpfs `/tmp`** and does
not generalise. On **ext4, `lseek(SEEK_END)` on a directory fd succeeds and
returns i64 MAX** (9223372036854775807), so the check never fired,
`alloc(size + 1)` overflowed to a negative request and returned 0, and
`store8(buf + size, 0)` wrote at offset 2^63-1 — SIGSEGV.

The check is now hoisted **before the open**, which is the placement
`definitions/loader.cyr` already used and documented (its comment named this
function as the one that did not). The allocation is checked before it is
written through, so a failed `alloc` reports `-ENOMEM` instead of a wild store.

⚠ **This only ever crashed on CI**, whose `/tmp` is ext4 while a dev box's is
tmpfs. `tests/orch_durable_state.tcyr` passed 300 consecutive local runs — clean
and with leftover state — because tmpfs takes the `-EINVAL` path. Pointing the
suite's root at an ext4 path reproduced it on the first attempt: old code
exit 139 (signal 11), fixed code 82 passed / 0 failed.

### Fixed — a >=2 GiB definition file crashed the whole-file reader

**definitions/loader** — the *reachable* instance of the class above, and the
one the first sweep missed. `_agnosai_loader_read` wrote through
`alloc(size + 1)` without checking it. `alloc` fails closed above `ALLOC_MAX`
(2 GiB) and returns 0, so `store8(buf + size, 0)` wrote at address `size` —
unmapped — for a SIGSEGV. **No privilege needed**: any regular file of
2147483648 bytes or more, and `agnosai_load_from_file` reads *before* it checks
the extension, so the filename need not even look loadable. The same line
faulted for an ordinary-sized file whenever the backing mmap failed. This is the
third of the tree's three whole-file readers; the other two were hardened first
and this one was missed in that same commit, while its comment block was open.

### Hardened — allocation guards in `definitions/packaging`

`_agnosai_pkg_read_member` now rejects a negative `zip_entry_size` and checks
its allocation, and `agnosai_package_export` checks the buffer it hands to
`zip_writer_init`, which validates `dst_cap` but never null-checks `dst`.

⚠ **Correction to an earlier draft of this entry**, which claimed the negative
arm was a live heap-corruption bug on a caller-supplied path. It is not: both
call sites take their index from `_agnosai_pkg_find_last`, which returns either
-1 — rejected before the call — or an index already bounded by `zip_count(z)`,
the same field `_zip_ent` bounds against, so `zip_entry_size` cannot answer -1
there. The guard is defensive. The mechanism was also mis-stated: `alloc(0)`
returns 0, so an unguarded -1 would store at address -1, not one byte before a
buffer. The out-of-memory detail no longer renders through
`_agnosai_pkg_zip_detail` either — that printed "sankoch error 12", which is
`ERR_UNSAFE_PATH`, the code this module emits for a real zip-slip refusal.

### Fixed — the CI per-suite bisect reported every failure as "exit 0"

`code=$?` inside `if ! cmd; then` is always 0 — `!` inverts the status and the
branch runs when the inversion is 0, so `$?` reported the inversion rather than
the program. That discarded the distinction between 139 (SIGSEGV), 124 (the
`timeout`) and 1 (a failed assertion), which are three different
investigations. `|| code=$?` reads the real status and signals are now named.

## [2.0.0] — 2026-08-14

### Changed — rate limiting is mounted by default ([ADR 021](docs/adr/021-rate-limit-mounted-by-default.md))

**A deliberate wire divergence from the oracle**, which ports
`rate_limit_middleware` and never installs it. `agnosai_serve` now mounts a
limiter at **100 req/s per client key, burst 200**, tunable with
`AGNOSAI_RATE_LIMIT` and `AGNOSAI_RATE_LIMIT_BURST`; **`AGNOSAI_RATE_LIMIT=0`
disables it and restores the oracle's exact wire**. The reasoning, the numbers,
and what per-key limiting does *not* defend against are in the ADR.

⚠ **Two defects had to be fixed first — mounting on top of either would have
been worse than not mounting at all.** Both are below.

### Fixed — the rate limiter refused nothing at all

`agnosai_rate_limit_check` passed its `key` to majra's `ratelimit_check` as a
`Str`. majra keys its bucket map on a **cstr**: `KeyTypeCstr` hashes with
`hash_str` and compares with `streq`, both reading bytes straight from the
pointer. Handed a `Str` VALUE, both read the Str **header** instead — whose
first eight bytes are the data pointer — so identical content at two addresses
hashed two different ways.

Since the key is derived per request, **every request minted its own bucket with
a full burst and no request was ever refused.** Measured through the handler:
three identical requests produced **3 active keys and 0 rejections**; after the
fix, 1 key and the third request 429s.

The key is now converted with `_agnosai_rl_cstr_a`, built through the **request
arena** rather than the stdlib's `str_cstr`, which allocates on the no-free
global bump and would leak on every request. Safe because **majra 2.6.4 owns its
copy of the key** — the other half of this fix, released upstream.

Proven rather than asserted: two `Str`s with identical content at different
addresses hash to `-5808573365828332785` and `-5808599754107409849` under
`hash_str`, to the same `790097504932053221` over their actual bytes, and
`streq` on the `Str` values returns `0`.

### Fixed — every client shared one rate-limit bucket

`agnosai_serve_handler` called
`agnosai_rate_limit_client_key(str_from(""), 0, str_from(""), 0)` — both
"header present" flags hardcoded to `0` — so the key was **always the
`"unknown"` fallback** whatever headers arrived. The oracle reaches that value
only when neither header is present; the port made it the only outcome, so one
noisy client could 429 everyone, `/health` included. The handler now reads
`X-Forwarded-For` and `X-Real-IP` through `sandhi_server_find_header{,_a}` and
passes them, matching the oracle's `extract_client_key`.

⚠ **A helper-level test cannot catch this** — an earlier suite asserted
`agnosai_rate_limit_client_key` and bucket independence directly, and a mutation
reverting the handler passed the whole suite. The regression drives
`agnosai_serve_handler` over a pipe with two different `X-Forwarded-For` values,
which is the real path.

### Fixed — the mounted-by-default limiter had no bound on memory

Found by an adversarial review of the mount itself, and every one of these was
inert while the middleware was unmounted.

- ⚠ **Nothing ever swept.** `agnosai_rate_limit_evict_stale` had exactly one
  caller in the tree and it was a test, so every distinct key a client presented
  was retained for the life of the process — majra keeps a permanent copy of the
  key plus a bucket plus a map slot, and the key comes from an unauthenticated,
  client-settable header. A sweep now runs amortised, one walk per 256 checks.
  The sweep counter is an `atomic_fetch_add` against a modulus, not a
  `load`/`store` pair: every request thread runs it on the shared limiter, so a
  plain read-modify-write loses counts and delays the sweep by an unbounded
  amount exactly when load is highest. ⚠ **Not mutation-covered** — the suite is
  single-threaded, where the racy and atomic forms are indistinguishable, so
  reverting it passes all 260 assertions. Recorded as reasoning, not as a
  verified claim.
- ⚠ **Idle eviction alone does not bound cardinality.** A client presenting a
  fresh key on every request keeps every bucket well inside the 300 s window, so
  the sweep dutifully finds nothing while the map grows without limit. Above
  `AGNOSAI_RL_MAX_KEYS` (4096) the sweep now escalates to a 1 s threshold and
  then to 0.
- ⚠ **The key had no length cap.** `X-Forwarded-For` is copied whole and the
  request ceiling is 10 MiB, so one request could hand majra a megabyte-long key
  it then copies permanently — and anything over 4 KiB takes the freelist's
  large path and mmaps a VMA that is never unmapped, an unauthenticated route to
  exhausting `vm.max_map_count`. Keys are now truncated to
  `AGNOSAI_RL_MAX_KEY_BYTES` (64), enough for a textual IPv6 address with a zone.
- **`agnosai_rate_limit_client_key` leaked on every request.** `str_sub` and
  `str_from` are `default_alloc()` wrappers — the global **no-free** bump — so
  each call stranded 16 to 32 bytes permanently, and a *refused* request builds
  its key before the 429, so the attacker set the leak rate rather than the
  configured limit. Added `agnosai_rate_limit_client_key_a` and the `_a` helper
  variants beneath it; the handler passes its request arena.

### Fixed — `/health`, `/ready` and `/metrics` are exempt from the limiter

⚠ **Mounting by default without this is a self-inflicted outage.** A kubelet
sends neither proxy header, so its probe keys as the shared `"unknown"` bucket;
an unauthenticated flood of `GET /health` drains that bucket, the liveness probe
starts taking 429, and the orchestrator kills the pod — a crash loop manufactured
by the control meant to prevent one. The exemption is resolved through the router
rather than by comparing path literals, so it cannot drift from
`agnosai_route_needs_auth`.

### Fixed — `AGNOSAI_RATE_LIMIT` was parsed by the u16 **port** parser

`agnosai_serve_parse_port` returns its -1 sentinel above 65535, so an operator
setting `AGNOSAI_RATE_LIMIT=200000` — asking for effectively no limit — silently
got the 100 req/s default and 429s on almost all legitimate traffic, `/health`
included, with nothing logged. Same for `AGNOSAI_RATE_LIMIT_BURST`. Replaced with
a strict parser that rejects empty, non-digit and overflowing input.

⚠ **`str_to_int` would have been worse, not better**: it skips non-digits rather
than rejecting them and answers **0** on garbage — and `0` is the value that
*disables* rate limiting, so a typo would have quietly turned the control off.

The rate-limit defaults and their env parsing moved from `src/main.cyr` to
`src/server/rate_limit.cyr` (`agnosai_rate_limit_env_x1000` /
`agnosai_rate_limit_env_burst`), where they belong and where a test can reach
them — `src/main.cyr` cannot be included by a `.tcyr`.

### Fixed — the `AGNOSAI_RATE_LIMIT=0` audit line was truncated

`sakshi_warn(..., 44)` against a 46-byte message, so the single log record that a
security control had been switched off read `...by AGNOSAI_RATE_LIMIT` — naming
the variable but dropping the `=0` that identifies the setting responsible.

### Fixed — a function-level parity audit of every module against `rust-old/`

An eight-group sweep comparing each oracle symbol to its port raised 30 candidate
remainders; 18 were refuted on inspection and **20 of the surviving 22 are fixed
here**, each with a mutation that reproduces the original defect. The two left
open are named at the end.

**The limiter, the callback and the deadline — behaviour that was simply absent:**

- **`POST` to an A2A callback URL sent NO BODY.** `agnosai_guarded_fetch`
  hardcoded sandhi's body arguments to `0, 0`, so `AGN_CB_BODY` was written and
  never read: the delegating system was woken by an empty POST and had to
  re-poll for the result the callback exists to deliver. It also carried the
  *request* where the oracle sends the *response* (`a2a.rs:157`). Added
  `agnosai_guarded_fetch_body`; the payload is now rendered at dispatch time,
  because the response value tree lives in the request arena and that arena is
  reset before a detached thread could read it.
  ⚠ **A seam was required to test it at all** — the SSRF gate refuses loopback,
  so no local listener can observe the wire, and reverting the body to `0, 0`
  passed the entire suite. `_agnosai_serve_callback_fp` is the same injectable
  transport `agnosai_fetch_package_via` already uses.
- **A Parallel crew never observed its deadline.** The cooperative check sat on
  the sequential and DAG loop heads only, so a crew past `budget.max_duration_secs`
  ran to completion and reported its results as if it had finished in time.
  ⚠ **Adding the check crashed the server before the test caught it**: the wave
  loop builds every job up front, so breaking early left a tail with
  `AGN_CJ_RESULT == 0` and the collection loop dereferenced it. Both halves are
  mutation-covered, one of them by the segfault.
- **`CrewProfile.sandbox_strength` was computed nowhere.** The field, its setter
  and its serialization were all ported and covered by `tests/core_crew.tcyr`,
  and nothing outside a test ever called the setter — so every profile omitted a
  number the oracle emits. Now scored from `SandboxPolicy::process()` (60).

**Silent wrong answers:**

- **An uppercase UUID 404'd a crew that exists.** Four wire sites validated with
  `agnosai_uuid_is_valid` (which accepts uppercase) and then used the RAW segment
  as a `map_get` key on a Str-keyed map, where ids are minted lowercase. On
  `submit_approval` that meant **200 with `delivered: false`** on a
  human-in-the-loop gate. `_agnosai_uuid_key_a` gives `Path<Uuid>` semantics —
  parse, then look up by value — and allocates nothing for an already-lowercase
  key.
- **`redact` stopped after 1000 replacements** of a prefix, leaving occurrence
  1001 onward verbatim with nothing logged; and it bounded the token with four
  ASCII bytes where the oracle uses `char::is_whitespace`, so a key followed by a
  form feed or NBSP made it swallow the rest of the response.
- **`tool_input_get_int` passed negatives through.** The oracle's `as_u64` is
  unsigned, so any negative is `None`; `-1` only looked right because it collides
  with `AGNOSAI_NO_LIMIT`. It reached the wire as `"max_tokens": -5`.
- **`from_value` was lenient where serde is strict** — `Task.description`,
  `TaskResult.{output,status}` and three `CrewProfile` fields carry no
  `#[serde(default)]`. Defaulting `status` to Pending was the worst of them: a
  completed result came back reporting itself unfinished.
- **The relay handed majra `str_data` where a cstr is required.** `str_cat`,
  `str_sub` and `str_new` do not append a terminator, so a node id, target or
  topic built rather than written as a literal ran off the end of its buffer.
  Same class as the majra 2.6.4 ratelimit key bug; literals happen to be
  terminated, which is why every test passed.
- **`f64_max` propagated NaN** where Rust's documented contract is "ignoring
  NaN", poisoning `max_next_q` and every Q value derived from it.
- **The interner handed out `u32::MAX`** — the oracle's `checked_add` panics
  before the mint returns, so 4294967294 is the largest usable id.
- **`load_all_from_dir` chose the error by extension before reading**, so
  `/nonexistent.txt` gave `InvalidDefinition` where the oracle gives `Io`. The
  port argued this was better and cheaper; it is a divergence without an ADR, and
  conforming is cheaper than justifying a saved `open` on an error path.
- **`concurrent_users: 0` ran a real one-worker load test.** The oracle applies
  only `.min(500)`; zero is legal and answers "no requests completed". The port
  raised it to 1 and sent traffic the caller asked it not to send.

**Records that were never written:** the A2A over-length and metadata-limit
rejections, the crew-execution error, the `error` key on crew validation warnings
(taken as a parameter and never emitted), the WASM package-scan completion count,
and `endpoint`/`service_name` on the OTLP init line.

**Tests for behaviour that had none:**

- **A concurrent `ToolRegistry` test.** The oracle got no-lost-updates from
  `DashMap`; the port replaced it with a mutex the module header calls mandatory,
  and nothing drove the registry from two threads. ⚠ **The oracle's own shape
  cannot detect a lost update** — 20 writers over two names converge whether or
  not the map is guarded, and commenting out every `mutex_lock` left it green.
  Rewritten with disjoint key ranges: the mutation now yields **850, 783 and 969
  of 1000** across three runs.
- **WASM stdout capture and stdin delivery**, the module's core contract per
  ADR 019 and the one claim its tests did not check — `config_stdin` could have
  been dropped entirely with the suite green. Both now run through a hand-encoded
  184-byte WASI module that echoes stdin to stdout.
- ⚠ **The NaN test needed its NaN LAST.** `f64_max(a, b)` returns `b` whenever
  `f64_gt(a, b)` is false, and every comparison against NaN is false — so with
  the NaN first the next finite value overwrites it and the bug hides.

### Performance — B2's tail, and why it was smaller than advertised

`crew_runner` was carried as "63 bayan calls, the largest un-threaded allocator
surface left". Classified by **lifetime** rather than counted: 16 build event
payloads a subscriber reads after the emit, 14 build task-result metadata, 6
build the profile — all retained, none movable. **Exactly 4 are transient.** That
site is now pooled: **2,504 -> 2,280 B per `build_request` with three context
keys (-8.9%)**, no-context path unchanged at 1,744 B.

⚠ The first measurement of this showed no change and was meaningless: with no LLM
client `agnosai_execute_task` takes the placeholder arm and never calls
`build_request`.

### Fixed — `lib/` had been stale against the pinned snapshot

⚠ **agnosai was building against sandhi 1.9.9 all session.** `lib/sandhi.cyr`
still carried 1.9.9 while the pinned 6.5.20 snapshot had been refreshed to
**1.9.10** — the null-`body_ptr` fix released earlier the same day and folded
upstream. `cyrius lib sync --full` had never been re-run after that fold, and
`check-clean`'s lib-snapshot gate only compared again once a dep pin changed.

It masked nothing (both call sites guard the null independently), but every
suite result and allocation measurement taken before this ran against the old
sandhi. **The three-step is `lib sync --full` -> `deps` -> `build`, and verifying
`lib/` AFTER a build is the only reading that counts** — bumping a dep pin and
running `deps` alone does not refresh the snapshot.

### Fixed — five defects a second adversarial review found in the FIRST round's fixes

⚠ **Three of these were introduced while fixing something else**, which is the
part worth carrying forward: a fix is a change, and a change earns the same
review as the code it replaces.

- **CRITICAL — `concurrent_users: 0` killed the whole server.** Removing the
  lower clamp to match the oracle's bare `.min(500)` was only half the change:
  **the oracle's floor lives at the DIVIDE**, `MAX_TOTAL_REQUESTS /
  concurrent_users.max(1)` (`load_testing.rs:135`). Without it,
  `100000 / 0` reaches an i64 `idiv` and raises **SIGFPE**, which is not
  per-thread recoverable — an unauthenticated `POST /mcp` with one field takes
  down all 100 workers. Mutation exits **136**. The clamp assertions could never
  have caught it; the test now drives `agnosai_load_test_run` with 0.
- **CRITICAL — the crew-context arena could wipe the process heap.**
  `_agnosai_crew_ctx_arena` fell back to `default_alloc()` when the pool could
  not hand one out, and the caller then passed that to
  `agnosai_arena_pool_release` — whose `reset_via` is `_bump_reset` ->
  `alloc_reset()`, which **zeroes and rewinds the entire global heap** while
  every other pooled worker still holds pointers into it. Degradation under
  memory pressure became whole-process memory corruption. Acquire failure now
  means "no arena": the tree falls back to the global bump and is never
  released. ⚠ **Not test-covered** — with the pool built eagerly, acquire
  returns 0 only on mmap failure, so the path is OOM-only. The fix is
  structural, and that is recorded as reasoning rather than as a verified claim.
- **HIGH — the arena pool was built lazily from worker threads.**
  `src/arena_pool.cyr`'s own header says: *"Build the pool EAGERLY on the main
  thread. A lazy `if (pool == 0)` double constructs when two spawned threads
  race it."* This code did exactly that, and
  `_agnosai_crew_run_parallel` spawns a worker per task, so the race is a crew's
  first wave rather than a corner. Now a module-scope initializer, matching
  `_AGNOSAI_AUDIT_POOL`.
- **MEDIUM — the security-audit error kind was a process global.**
  `_agnosai_audit_last_err` was written and read across two HTTP chains with a
  15 s budget each, from `run_pooled` worker threads — a seconds-wide race in
  which one audit zeroes another's kind (reverting to the generic message) or
  supplies its own, reporting "TLS handshake failed" for a connect failure and
  leaking one request's outcome into another's response. Replaced with
  `agnosai_run_security_audit_err(url, out_kind)` and a stack local.

### Fixed — a flaky test that only failed in the full sweep

The A2A callback test waited on the detached thread with a fixed spin count
(`spins < 20000`). That passed whenever the suite ran alone and **failed in the
99-suite sweep**, reading a body the thread had not written yet — a busy spin
also starves the thread it is waiting for. Now a `sleep_ms` loop with a
two-second wall-clock bound, asserting the bound was not hit so a genuine hang
still fails. ⚠ 8 synthetic spinners did not reproduce it; the fix stands on
iterations not being a duration, not on a repro.

### Changed

- **`[deps.kavach]` 3.11.11 -> 3.11.12** — closes the *memory* half of ADR 019's
  residual, the last thing that ADR carried as open. This port was already
  bounded (`agnosai_wasm_execute` has sent a memory policy since 2026-08-11),
  but a kavach caller on `policy_basic()` got **no ceiling at all** — verified
  against wasmtime 47, where a module declaring 128 MiB instantiates freely and
  is refused under 64 MiB. kavach now always emits one, defaulting to the same
  64 MiB `DEFAULT_MAX_MEMORY_BYTES` the oracle's `WasmSandbox` uses.
- **`[deps.majra]` 2.6.5 -> 2.6.6** — the same review found that honouring the
  relay capacity (2.6.5, filed from here) turned a latent divergence into a live
  deadlock: both fan-out paths pushed with the blocking `chan_send`, where
  Rust's `broadcast::send` never blocks. A depth-2 relay wedged its sender on
  the third send, permanently, since majra has no unsubscribe. ⚠ The 2.6.5 test
  missed it because it filled the ring with `chan_try_send` **directly on the
  channel**, routing around the blocking call.

### Fixed — two error paths that could only say "it failed"

Both needed the reason plumbed out of an API that discarded it, which is why
they were held back from the first pass rather than patched as text.

- **The A2A error field never said anything.** The oracle sends the
  orchestrator's own error to the delegating system (`a2a.rs:182` is
  `error: Some(e.to_string())`); the port answered a fixed "crew execution
  failed" — which is the literal `crews.rs:236` uses for a *different* route.
  ⚠ **The reason already existed and was thrown away**: `_agnosai_orch_finish`
  builds a `run_err` for `agnosai_crew_runner_run` — the cyclic-DAG arm the
  oracle's `?` propagates — and then returned a bare 0. New
  `agnosai_orchestrator_run_crew_err`; the bare form delegates with `out_err`
  of 0, which means "don't care".
- **Every security-audit transport failure read "request failed".** The oracle
  reports the underlying error (`security_audit.rs:132-136` maps reqwest's with
  `.map_err(|e| e.to_string())`), so an operator sees DNS, TLS, connect or
  timeout. `agnosai_guarded_fetch` computed `sandhi_http_err_kind` and dropped
  it; `agnosai_guarded_fetch_full` surfaces it and the tool names the cause.

  ⚠ **The first test for this was vacuous** — it asserted the reason TABLE,
  which is pure, so dropping the `store64` that fills it left all six assertions
  green. The test now drives the real path against an RFC 2606 `.invalid` host,
  which fails with `SANDHI_ERR_DISCOVERY` (kind 8). Same shape as the
  `_agnosai_rl_parse_count` lesson: **testing a helper does not test the
  wiring.**

- ~~The WASM fuel budget~~ ✅ **closed** by kavach 3.11.11 — see the dep bump
  above. ADR 019's Residual no longer describes an open gap.

### Changed — toolchain pinned to cyrius 6.5.21

Was 6.5.20. `lib/` re-synced from the 6.5.21 snapshot (107 files) and verified
after a build; `cyrius --version` and the manifest pin agree, so the drift the
wrapper had been reporting is gone.

### Performance — the limiter's cost on the default request path, measured

⚠ **`benches/server.bcyr` included `src/server/rate_limit.cyr` and benchmarked
nothing from it**, so mounting the limiter by default put a cost on every
request that no row covered — and a bench sweep showing "no regressions" was
never evidence about this change. Four rows added:

| row | measured |
|---|---|
| `rate_limit_check_hot` | **1.511 µs** (min 1.508, max 1.517) — steady state, bucket already minted |
| `rate_limit_check_new_key` | **2.189 µs** — first request from a key: mints a bucket and majra's permanent key copy |
| `rate_limit_client_key_global` | **190 ns** — key derivation on the global bump |
| `rate_limit_client_key_arena` | **174 ns** — the same through the request arena |
| `rate_limit_sweep_1k_live` | **7.227 µs** over 1,000 live keys with nothing stale |

Two things worth reading off these:

- ⚠ **The check is dominated by a single clock read, not by the bucket.**
  `time_now_ns` is unavoidable for a lazy-refill token bucket, and this box
  measures a clock read at **1.211 µs** (`clock_epoch_secs_baseline` = 1.210 µs,
  and the harness reports the same figure as its own timer floor). So ~80% of
  `rate_limit_check_hot` is the clock; the mutex, map lookup, arithmetic and
  counters together are the remaining ~300 ns. Optimising the bucket would move
  almost nothing.
- **The arena fix is faster as well as leak-free** — 174 ns against 190 ns, so
  routing the key through the request arena costs nothing and saves the 16-to-32
  bytes per request the global-bump form stranded permanently.
- **The sweep amortises to ~28 ns per check** (7.227 µs / `AGNOSAI_RL_SWEEP_EVERY`
  = 256), and roughly 113 ns per check at the `AGNOSAI_RL_MAX_KEYS` ceiling.

### Changed

- **`[deps.kavach]` 3.11.10 -> 3.11.11** — adds `config_fuel`, so
  `agnosai_wasm_sandbox_fuel` finally advertises a limit the runtime enforces.
  kavach derived its own budget from the timeout (`timeout_ms * 1e6` = **3e10 at
  the default 30 s, 30x** the oracle's `store.set_fuel(1e9)`), and the two
  cannot be conflated without capping wall time at one second. Filed from here;
  `agnosai_wasm_execute` now sends the configured budget, and
  `agnosai_wasm_sandbox_set_fuel` is the port-local setter the oracle does not
  need (it builds the struct directly).
- **`[deps.majra]` 2.6.4 -> 2.6.5** — closes both relay divergences this port
  had been carrying as "owed to majra": `capacity` was accepted and discarded
  (`relay_subscribe` hardcoded `chan_new(256)`), and the message timestamp was
  `CLOCK_MONOTONIC` where the oracle stamps `DateTime<Utc>` — meaningless once
  the message leaves the emitting process. `tests/fleet_relay.tcyr` had a block
  deliberately asserting the *broken* behaviour so a reader saw it as known
  rather than accidental; those two assertions now assert the oracle's.
- **`[deps.majra]` 2.6.3 -> 2.6.4** — carries the limiter's half of the key fix:
  it now owns its copy of the bucket key instead of borrowing the caller's,
  eviction returns both key and bucket to the freelist instead of leaking them,
  and the sweep itself no longer leaks its own scratch vecs on the global bump —
  which matters now that agnosai calls it on a timer rather than never.

### Added

- Four decisions closed, all five now settled: **D1** (mount `rate_limit`) —
  **yes**, per ADR 021; **D3** (memoize `builtin_presets()`) — **no**, the route
  is cold and the oracle's shape stands, so no ADR is owed.

### Added — `src/arena_pool.cyr`, a bounded pool of reusable arenas

Port-local; no oracle counterpart is possible, since Rust frees on drop and
`rust-old/` never had to think about arena ownership.

**The defect.** `arena_allocator(n)` is `alloc(56)` + `alloc(n + 16)` +
`allocator_new`'s `alloc(40)`, all on the **no-free global bump**, and
`reset_via` -> `arena_reset` only rewinds three pointers — the chunk is never
returned and the next call builds a new one. Three sites did that per operation:

| site | was | now |
|---|---|---|
| `tools/agnos.cyr` — **every outbound HTTP request** | **5,242,992 B** | **0** |
| `tools/remote_registry.cyr` — per package fetch | 12 MiB + 112 B | pooled, 2 slots |
| `tools/builtin/security_audit.cyr` — per audit | 2.5 MiB + 112 B | pooled, 4 slots |

Measured on the agnos path: **0 bytes per exchange** against **5,242,992**
before, over 32 cycles, with 8 arenas minted and **0 fallbacks**.

**The design**, and why not the alternatives — an escape analysis over all five
per-operation sites found **nothing escapes any of them** (each already
deep-copies before its `reset_via`), so this is an ownership problem, not a
lifetime one, and the lifetime fixes do not apply:

- **A thread-local arena is unavailable**: `thread_local_get` faults on the main
  thread and `thread_local_init` on a worker orphans the block `thread_create`
  installed, taking sandhi's request-arena slot with it (`audit.cyr:386`).
- **sandhi's request arena is worse, not better.** It is 64 KiB with
  `ARENA_FULL_SPILL`, and sandhi allocates its receive buffer eagerly at the full
  cap, so pointing agnos at it converts 5 MiB of untouched VA into ~4 MiB of
  RSS-charged **permanent** bump per call. It is also reset by sandhi between
  requests, which would rewind live state at the sites that reset mid-operation.
- **One shared arena under a mutex** would serialize outbound HTTP across all
  pool workers.

So: a `chan_new(slots)` prefilled with growable arenas; acquire is
`chan_try_recv`, release is `reset_via` + `chan_try_send`. The channel is already
mutex-guarded, so the pool adds no synchronisation of its own.

⚠ **Acquire never blocks** — an empty pool mints a fallback. `chan_recv` blocks
and there is no `mutex_trylock`, so blocking would hang a sandhi worker, and
`load_testing` holds *two* arenas per worker, which is a two-resource deadlock.

⚠ **No ownership marker.** Release just tries to send; a full channel means the
arena is surplus and is dropped. Pooled and fallback arenas are interchangeable,
so the channel's capacity is what bounds the pool.

⚠ **Arenas are growable, not fixed** — they converge on each site's true
high-water mark and then allocate nothing. A fixed arena must either waste its
ceiling or return 0 on an oversized request, and the latter is exactly where the
null-body class of defect came from.

⚠ **`security_audit` resets its arena MID-operation**, between the GET and the
CORS probe. Those stay plain `reset_via`; only terminal ones release to the pool.

⚠ **Pools are built eagerly at module scope.** A lazy `if (pool == 0)` double
constructs when two worker threads race it, and the loser's arenas leak.

`tests/arena_pool.tcyr` — **33 assertions**, four mutations all killed: acquire
that never reuses, release that drops instead of parking, release that skips the
reset, and an exhausted pool that returns 0 instead of falling back. The
load-bearing one is `alloc_used()` delta **== 0** over 64 cycles; a pool that
quietly minted per acquire would pass every functional assertion and fix nothing.

⚠ An earlier draft asserted arena **identity** after release on a 4-slot pool and
failed — the channel is **FIFO, not LIFO**, so a released arena goes to the tail.
Identity is now checked against a one-slot pool, where the orderings coincide.

**All five sites are pooled** as of the follow-up below.

### Added — the last two arena sites are pooled

⚠ **My earlier note that these two "cannot reach a request-path pool" was wrong,
and worth correcting rather than quietly deleting.** The pool is a process-global
whose channel is mutex-guarded — nothing about it is request-scoped, so a
detached callback thread or a load-test worker can acquire and release exactly
like a sandhi worker. The caution cost a round trip and produced nothing.

| site | was | now |
|---|---|---|
| `server/serve.cyr` — per a2a callback | 64 KiB + 112 B | pooled, 4 slots |
| `tools/builtin/load_testing.cyr` — **twice PER USER** | `max_requests*40 + 65536` and 1 MiB | pooled, two pools, 16 slots each |

`load_testing` was the only site whose cost scaled with a caller-supplied number:
`users` workers x two arenas, none returned. It gets **two** pools because the
two arenas have different roles, and the persistent one's size varies with the
user count (`max_requests = 100000 / users`, so ~4 MiB at one user and ~73 KiB at
500). A pool cannot pick one number for that — and does not need to, because
pooled arenas are **growable** and converge on what each run actually uses. The
now-dead size computation is removed; the constants stay as documentation of
where that convergence lands.

⚠ **Two resources per holder cannot deadlock here** because acquire never blocks:
a worker that finds either pool empty mints a fallback instead of waiting. That
is the property the non-blocking design was chosen for.

⚠ `load_testing`'s per-request scratch reset (`:251`) stays a plain `reset_via` —
only the terminal releases after aggregation return arenas to the pools.

### Fixed — the a2a callback thread leaked its entire stack mapping

`agnosai_serve_dispatch_callback` called `thread_create` and **discarded the
handle**. `thread_join` is the only caller of `munmap_stack`, so nothing ever
released the mapping. `mmap_stack` maps `THREAD_STACK_SIZE + THREAD_GUARD_SIZE`
= **2,101,248 bytes** and mprotects the guard page, splitting it into **2 VMAs**
— per callback, permanently, plus a 4 KiB TLS block and a 24-byte handle on the
no-free bump that `thread_join` would not have reclaimed either.

Measured on this tree before the fix: **20 unjoined threads left +40 VMAs** that
persisted after the threads had exited; **20 detached left +0**.

Now `thread_create_detached`, which has the child unmap its own stack in the
trampoline tail and carves the TLS from the top of that same mapping so one
`munmap` frees both. It also **reports failure** instead of returning 1
unconditionally for a dispatch that never started.

⚠ **The identical fix already shipped in `orchestrator/submit_crew`** — see its
header and the upstream filing that produced `thread_create_detached` in cyrius
6.5.8. This site was simply missed. Audited the rest: `crew_runner:1066` and
`load_testing:471` keep their handles and join; `inference_queue:437` is already
detached; `agnosai_serve_install_signals` spawns one thread for process lifetime,
not per operation.

⚠ **The call site is not offline-reachable, so no assertion covers it** — the
gate refuses loopback and private ranges by design, and a public host means DNS
and a 30 s connect timeout that leaves the stack mapped while any assertion
looks. `tests/server_serve.tcyr` pins the *primitive* instead
(`_t_detached_threads_free_their_stacks`), and says so. An earlier version of
that test used a loopback URL and was **vacuous**: the gate refused it before any
thread spawned, so reverting the fix passed the whole suite. The replacement is
mutation-verified.

### Fixed — a null-pointer read on large AGNOS / remote-registry responses

sandhi could return **`SANDHI_OK` with a null body pointer** and a positive
`body_len`. `_sandhi_resp_frame_a` (`lib/sandhi.cyr:3345`) assigned
`_sandhi_resp_body_copy_a`'s result into `body_ptr` **without checking**, and
that copy answers 0 when the arena cannot fit it. Two agnosai call sites then
read from address 0:

- `src/tools/agnos.cyr` — `bayan_json_v_parse_buf(0, len)`;
  `bayan_json_v_parse_ctx_a` (`lib/bayan.cyr:3773`) has no null-buf guard.
- `src/tools/remote_registry.cyr` — `str_from_buf(0, len)` is `alloc` + `memcpy`
  (`lib/str.cyr:609`), copying **from** address 0.

⚠ **It needs no memory pressure to fire.** sandhi allocates its receive buffer
eagerly at the full `max_response_bytes` cap (`lib/sandhi.cyr:4644`) before a
byte arrives, so the slack left for the body copy is the arena minus that cap:
**~1 MiB** for agnos (4 MiB cap, 5 MiB arena) and **~2 MiB** for remote_registry
(10 MiB cap, 12 MiB arena). Any body above those took the null path. Neither
arena sets a spill policy, so `ARENA_FULL_NULL` makes the failed alloc a 0.

Both sites now check `sandhi_http_body(r) == 0` with a positive length and fail
closed — agnos reports `AGNOSAI_AGNOS_BAD_JSON` with the detail
`"response body could not be buffered"`, remote_registry a download failure.

⚠ **The guards stay even after the upstream fix.** agnosai must not depend on a
transport's internal invariant to avoid a segfault.

**Fixed at the root in sandhi 1.9.10**, released and tagged alongside this —
framing now returns `SANDHI_ERR_INTERNAL` rather than reporting OK, matching the
guards that function already applies to `outp_cell` / `outl_cell`. ⚠ **agnosai
does not have that fix yet**: `lib/sandhi.cyr` is `SANDHI_VERSION = "1.9.9"`
because sandhi is folded into the cyrius stdlib rather than taken as a git dep,
so it arrives in the **next cyrius release** — 6.5.20 predates it. Until then the
local guards are the whole protection, and they stay afterwards regardless.

⚠ **Not reachable from the shipped binary today** — and the sweep that found it
claimed otherwise, via `_agnosai_mcp_tools_call`. Checked:
`agnosai_register_{mneme,synapse,delta}_builtins` have **zero callers in `src/`**;
`main.cyr:351-353` registers only basic, load_testing and security_audit, so no
agnos-backed tool is ever in the registry. Latent, and live the moment one is.

### Removed

- **A redundant whole-package copy in `remote_registry`.** `str_from_buf` already
  allocates on the global bump and memcpies, so the `str_clone` that followed it
  duplicated the entire download — ~2N bumped for an N-byte package, the first
  N+16 orphaned immediately on a no-free allocator.

### Performance — three allocation defects found by the P(-1) sweep

- **`agnosai_prompt_scan_input`: 560 B per CLEAN scan → 0.** It ran 35 `str_from`
  calls on the clean path — 31 literal needles, plus four message `Str`s built
  eagerly at the top whether or not anything matched. The oracle allocates
  **none**: `rust-old/src/server/prompt_guard.rs:30` is a
  `const INJECTION_PATTERNS: &[(&str, &str)]` static table.

  Needles now go through `agnosai_str_contains_ci_cstr` (`src/strcase.cyr:96`,
  which exists for exactly this and whose comment says so), and a message is
  built only on the branch returning it — 16 B on a detection, 0 otherwise. This
  runs on every task description, expected output and context blob, so the old
  cost was per-request. Mutation-verified both ways.

- **`_agnosai_path_matches_at` captured on every pattern TRIED, not on the match.**
  It ran `str_sub_a` the moment it reached a `*` segment and only afterwards
  compared the remaining segments, so `/api/v1/crews/*` tried against
  `/api/v1/crews/abc/cancel` captured `"abc"` and then failed. The capture is now
  deferred to a confirmed full match: **64 B → 48 B per parameterised resolve**
  (−25%), which is exactly one `Str` header saved.

  ⚠ **`tests/server_router.tcyr:453` asserted a property the matcher violated**,
  under a `< 192` bound that stayed green up to eleven captures. It now asserts
  `deep hit + exactly one Str`, both measured in the same run. `str_sub_a`
  **borrows** rather than copying — verified, a 1-char and a 46-char parameter
  cost identically — so one capture is 16 B regardless of path length.

- ⚠ **`orchestrator/audit.cyr` was a FALSE POSITIVE** and needed no change. Its
  `_agnosai_audit_sign_a` is already fully threaded, and the two bare
  `str_builder_putc` calls are documented as safe at the site: 64 hex chars into
  the 64-byte inline buffer is an exact fit. **Measured 88 B/sign, entirely the
  deliberate `str_clone`** that exists because the signature outlives the scratch
  arena; `putc` contributes zero. The 5 bare adds + 1 bare build the sweep counted
  are all in `_agnosai_audit_failure`, an error path whose result must outlive any
  request arena and which `agnosai_audit_verify` — no `_a` form, no caller in
  `src/` — reaches only on a corrupted chain.

### Fixed — the crew execution timeout was computed and never applied

`agnosai_orchestrator_timeout_secs` resolved the budget's `max_duration_secs` or
the oracle's 3600 s default, and had **zero call sites in `src/`** — its only
mention was a comment in `main.cyr`. The oracle wraps the run in
`tokio::time::timeout` and, on expiry, logs `crew execution timed out` and
returns `CrewState { status: Failed, results: vec![], profile: None }`
(`rust-old/src/orchestrator/orchestrator.rs:197-214`).

`POST /api/v1/crews` runs the crew inline, so a wedged crew held one of the 100
pool workers **forever** — no `Failed` state, no sakshi event, no audit record.

- `_agnosai_orch_finish` now stamps a monotonic deadline before the run, and the
  runner checks it at the two loop heads that already check cancellation. On
  expiry the orchestrator substitutes the oracle's bare `Failed` state, so
  **partial results are DISCARDED** rather than read as a finished crew.
- ⚠ **The deadline is COOPERATIVE, and this is a real divergence.** The oracle's
  `tokio::time::timeout` drops the whole future and aborts work in flight;
  Cyrius cannot abort a thread mid-syscall, so the check cannot fire until the
  current task returns. **A single task that hangs forever still holds the
  worker** — `src/llm/hoosh.cyr` sets no per-request timeout, so a wedged gateway
  connection is exactly that case. Closing it needs a request timeout on the LLM
  transport and is its own bite. Documented at the call site, not glossed.
- ⚠ **`agnosai_orchestrator_timeout_secs` gained a NULL-budget guard**, and it is
  load-bearing: three suites construct `agnosai_orchestrator_new(0)`, which was
  harmless only because nothing called the accessor. Wiring it put an unguarded
  `load64(0 + …)` on every crew run. `main.cyr`'s claim that a 0 "would fault the
  moment a crew runs" was **false when written** — nothing dereferenced it — and
  is corrected in place.

### Added — `output_filter` is wired into task output ([ADR 020](docs/adr/020-output-filter-wired-into-task-output.md))

⚠ **A deliberate divergence, not a bug fix.** `src/server/output_filter.cyr` —
20 functions, its own passing assertions — had no caller. **Neither does the
oracle's**: `rust-old/src/server/mod.rs:11` is `pub mod output_filter;` and that
is the module's only mention in the entire Rust tree. The port was at parity.

What made it worth changing is the asymmetry: `prompt_guard`, the *inbound* half
of the same defence, **is** wired in the oracle
(`rust-old/src/orchestrator/crew_runner.rs:651`) and at four sites here. agnosai
sanitised everything going into a model and inspected nothing coming out.

- **Scanning is unconditional on model output** — every finding is logged at
  `SK_WARN` with task id, category and pattern.

  ⚠ **But NOT on the no-LLM placeholder path, and that split is measured.**
  `agnosai_output_scan` costs **16.7 µs** against a ~40 µs/task crew path;
  scanning the placeholder unconditionally measured **+90%** on
  `run_crew_10_tasks_sequential` (394 → 749 µs) and +43% at one task. The
  placeholder echoes the task description — request input `prompt_guard` has
  already sanitised — so there is no model output there to protect. It is
  filtered only when redaction is enabled.
- **Redaction is OFF by default**, behind `AGNOSAI_OUTPUT_REDACT=1`.
  `agnosai_output_redact` rewrites the response, so a task legitimately returning
  an email address or a key-shaped token would have its answer mangled with no
  way for the caller to tell. Silently corrupting correct output is the worse
  failure. The gate is a settable flag seeded from the environment at startup
  rather than a per-call `getenv`, because a test process has no `setenv` and an
  undrivable gate is how the module went un-called in the first place.
- **Measured cost: +3.4% at one task, +1.0% at ten** (`run_crew_1_task_sequential`
  94.5 → 97.8 µs, `run_crew_10_tasks_sequential` 394.4 → 398.4 µs,
  `run_crew_10_tasks_parallel_4` flat) — and most of that residual is the crew
  timeout landing in the same release, not the filter.
- ⚠ **The LLM arm of the wiring is not mutation-covered**: reverting
  `agnosai_execute_task` to the raw response passes the whole suite, because that
  arm needs a live gateway — the same limitation `_agnosai_otlp_post` carries.
  The placeholder arm is covered (unwiring it fails two assertions).

### Fixed — OTLP export was silently non-functional, and leaked every span it encoded

Three defects in `src/telemetry/otlp.cyr`, found by the 2026-08-12 P(-1) sweep.
⚠ **There is no oracle counterpart to any of this**: `rust-old/src/telemetry/mod.rs:50`
hands the whole transport to `hoosh::telemetry::init_otel`, and ADR 003 keeps hoosh
a remote seam rather than linking it — so this file is port-original and its bar is
the OTLP/HTTP spec, not a Rust line.

- **The exporter POSTed to the collector ROOT, so nothing was ever ingested.**
  `_agnosai_otlp_post` sent `str_cstr(endpoint)` raw. `agnosai_otlp_path` — which
  exists solely to append the spec's `/v1/traces` — **had zero production
  callers**, only five assertions in `tests/telemetry_otlp.tcyr`. The documented
  deployment (`OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318`, the sidecar
  form this module's own header describes) received `POST /` and 404'd.
  `_agnosai_otlp_post_url` now appends the path when the endpoint carries none
  and passes a path-bearing endpoint through untouched, so a
  `..._TRACES_ENDPOINT` is not doubled into `/v1/traces/v1/traces`.

- **`OTEL_EXPORTER_OTLP_HEADERS` was unread, so no hosted collector was
  reachable.** Honeycomb, Grafana Cloud and Datadog all authenticate through it.
  Now parsed per the spec (`key=value` pairs, comma-separated, whitespace
  trimmed). ⚠ An over-long key or value is **skipped, never truncated** — these
  carry API tokens, and a truncated token fails at the collector as a 401 that
  reads like a credential problem rather than a parser one.

- **Both 256 KiB ring arenas held only builder headers; every span fragment and
  batch document went to the no-free global bump.** A `str_builder` does not
  remember its allocator — the header is 24 bytes (`lib/str.cyr:428`) — so
  `str_builder_new_a(arena)` charged the arena 88 bytes and the module's **29
  bare `str_builder_add*` and 4 bare `str_builder_build`** calls all grew through
  `default_alloc()`. `lib/str.cyr:433` states the contract; this module never
  honoured it. The encoder, escaper, hex writer and batch builder are now
  threaded end to end.

  `str_builder_putc` and `str_builder_add_json_str` have **no `_a` form**
  upstream, so `_agnosai_otlp_putc_a` and `_agnosai_otlp_json_str_a` are
  port-local stand-ins. The escaper is byte-for-byte the stdlib's — the suites
  assert the wire, and all four telemetry suites passed unchanged.

### Performance

- **OTLP export: ~2,736 bytes per span on the no-free global bump → 0.** Measured
  across a full enqueue+drain cycle at 1, 10, 32, 64, 128 and **256** spans (the
  ring's whole capacity): **0 bytes** at every rate, against ~1,496 B/span
  before. The residual 16 B in an earlier reading was the probe's own `str_from`,
  not the module's.

  **Time cost of the threading, measured A/B on the same tree** (the new
  `benches/telemetry.bcyr`, 20,000 iterations each):

  | shape | before | after | |
  |---|---|---|---|
  | `ring_enqueue` + periodic drain — **the production path** | 16.805 µs | **15.712 µs** | **−6.5%** |
  | `agnosai_otlp_span_json` — global form, encoder tests only | 11.964 µs | 13.112 µs | +9.6% |

  The production path got **faster**: arena bump allocation beats the global
  allocator by more than the vtable indirection costs. The convenience wrapper
  got ~10% slower because it now dispatches through an allocator handle where it
  used to call `default_alloc()` directly — it is on no production path, and
  paying there to make the ring both leak-free and faster is the right trade.

  `AGNOSAI_OTLP_ARENA_BYTES` 256 KiB → **768 KiB**, sized from
  `AGNOSAI_OTLP_RING_MAX` rather than from final document size. ⚠ A span fragment
  of ~700 bytes costs **2,736 bytes of arena** — `str_builder` doubles from a
  64-byte inline buffer and an arena has no free, so every abandoned intermediate
  stays. At 256 KiB the arena held ~95 spans and then spilled, and
  `ARENA_FULL_SPILL` spills to the global bump — reintroducing the leak at
  exactly the load that matters. Measured: 180,928 bytes spilled in one cycle at
  128 spans on the old size. The cost is virtual, not resident (anonymous
  overcommitted mmap; only touched pages count).

### Added

- **`tests/telemetry_otlp.tcyr` gains an allocator assertion — it had none**,
  which is why the un-threaded builders shipped. 115 → **122 assertions**:
  zero-global-bytes over a 64-span cycle, the same over a **full ring** (so an
  undersized arena cannot silently reintroduce the spill), and four
  `_agnosai_otlp_post_url` cases.

  ⚠ **Mutation-verified, and the first version of the comment overclaimed.**
  Four mutations killed it — `str_builder_build_a` → `build` on either arena,
  the escaper reverted to the stdlib's, and `str_from_a` → `str_from`. One
  **survived**: reverting a single short `str_builder_add_cstr_a`, because
  `_sb_grow` only allocates when capacity is exceeded, so an append into an
  already-grown buffer never reaches the allocator. The test says so rather than
  claiming to catch everything.

### Changed

- **Toolchain pinned to cyrius 6.5.20** (was 6.5.19). Full three-step, `lib/`
  diffed against the 6.5.20 snapshot **after the sync and again after a build**:
  zero drift, `cyrius deps --verify` **113 verified / 0 failed**, duplicate-fn
  warning count unchanged at **35**. Gate on the bumped tree: **97 suites**,
  coverage **1561/1561 (100%)**, `check-clean.sh` green (fmt 219, lint 122,
  doc 112, doctest 1).

  ⚠ **6.5.20's stdlib snapshot is byte-identical to 6.5.19's** — `diff -rq`
  across both `lib/` trees reports **0 differing files**. This is a pure
  compiler release, so the bump buys code generation, not modules. What it
  fixes:

  - **P1 — a `switch` / `match` case body could only be left safely by
    `return`.** A body that fell through after storing to a local produced a
    **wrong answer with no diagnostic**, or a segfault; broken on every target.
    Cause was the v5.6.27 regalloc NOP-harvest compactor, which repairs jump
    disp32s and fixup CPs but never knew the switch jump table existed —
    entries came out `16, 30, 47, 64` where correct is `16, 26, 39, 52`, off by
    exactly +4 per preceding case body. `case 0` alone worked, and bodies of
    `{ return N; }` never saw it: no local store, no NOP, no shift.

    **agnosai's own source is not exposed** — zero statement-position
    `switch` / `match` across `src/`, `tests/` and `benches/`. Three sites in
    the *vendored* surface carry the trigger shape: `lib/sakshi.cyr:1101`
    (`_sk_level_str`, ten arms, every one a `store64` pair with fallthrough —
    it formats every sakshi log line), `lib/kavach.cyr:795` and
    `lib/sigil.cyr:221` (both `syserr_print`, arms declaring locals, no `_ =>`
    default). ⚠ **Whether any of the three actually miscompiled under 6.5.19 is
    undetermined** — a minimal repro compiles correctly on 6.5.18, .19 and .20
    alike, because the defect needs enough register pressure for the picker to
    leave harvestable NOPs. The 97-suite baseline was green on 6.5.19, which is
    evidence against a live functional break but not proof, since the failure
    mode is a silent wrong answer.
  - `#derive` no longer inflates line numbering, removing one file-map entry
    per derive against the 1024 cap. agnosai authors **zero** `#derive`
    directives, but 93 real ones expand upstream of it across `lib/kavach.cyr`
    (35), `lib/libro.cyr` (27), `lib/ai-hwaccel.cyr` (16) and `lib/sigil.cyr`
    (15).

- **`[deps.bote]` → 3.3.1, `[deps.majra]` → 2.6.3**, both released as part of
  this chain rather than consumed from an existing tag.

### Fixed

- **The four-level dependency defect is CLOSED at every root, not absorbed by a
  counter-pin.** agnosai's own `[deps.sakshi]` was already gone; what landed now
  is the rest of the chain:

  ```
  agnosai -> bote -> [deps.libro] -> [deps.patra] -> [deps.sakshi] 2.4.2
              ✅ 3.3.1    ✅ 2.8.5      ✅ 1.13.0        ✅ gone
  ```

  In order, each verified before the next: **patra 1.13.0** (zero `[deps.*]`),
  **cyrius re-folds it**, **libro 2.8.5** (`[deps.patra]` 1.12.12 → 1.13.0),
  **bote 3.3.1** (defensive `[deps.sakshi]` 2.4.10 deleted). Re-confirmed here
  **after a build**: `lib/sakshi.cyr` holds at **2.4.10**, `lib/patra.cyr` at
  1.13.0, `lib/sigil.cyr` at 3.12.7.

- **A second stale-sakshi path, never previously identified.** libro fed the
  overlay through **two** pins, not one: **sigil 3.12.1's own manifest declared
  `[deps.sakshi]` at 2.4.3**, alongside patra 1.12.12's 2.4.2. libro 2.8.5 moves
  sigil to 3.12.7 (zero `[deps.*]`), which also closes the **3.12.5 PKCS#1 v1.5**
  and **3.12.6 RSA-PSS** authentication bypasses libro had been pinned behind.

### Security

- **RS256 JWT verification was an authentication bypass under load. Fixed by
  serialising the sigil call; the real fix belongs upstream.**

  > ⚠ **SUPERSEDED — read this box before acting on the entry below.** This is
  > the *original discovery* entry, and `[Unreleased]` is ordered newest-first,
  > so everything correcting it sits **lower in this same section**. Two of its
  > instructions are now wrong:
  >
  > - **`_agnosai_auth_rsa_verify_locked` NO LONGER EXISTS.** The mutex was
  >   deleted under the cyrius 6.5.14 / sigil 3.12.6 bump, after staging the
  >   removal across four sigil releases on the pinned-lane harness (3.12.2:
  >   888 forged accepted of 400,000; 3.12.5: 2000/2000 valid, 0 forged).
  >   `_agnosai_auth_validate_jwt` calls `rsa_pkcs1v15_verify_sha256` directly.
  >   "Do not remove that lock" is therefore an instruction about code that is
  >   gone — do not re-add it on the strength of this paragraph.
  > - **The upstream fix landed.** Re-verified against the cyrius 6.5.19 fold
  >   (sigil 3.12.7): every buffer on the RS256 verify path is function-scope,
  >   hence per-call and per-thread — `rsa_pkcs1v15_verify_sha256` (hbuf/dbuf),
  >   `_rsa_pkcs1v15_check` (embuf/expbuf — *both operands of the compare this
  >   entry names as the whole decision*), `_rsa_recover_em` (nbuf/sbuf/mbuf),
  >   and `bn_mont_modexp_pub`, which took stack locals at 3.12.4. The banked
  >   globals `_rsa_em` / `_rsa_expected` no longer appear in `lib/sigil.cyr`.
  >
  > What is still accurate and still load-bearing: the mechanism, the
  > measurements, the `cbank()` lane analysis, and
  > `tests/server_auth_lane_race.tcyr` as the standing regression guard — it
  > caught every intermediate stage, so it demonstrably detects a relapse.
  >
  > ⚠ Still **open**, and NOT resolved by any of the above: the closing
  > paragraph's wider claim. sigil's PSS lanes were localised in 3.12.6, but a
  > brace-depth scan still finds file-scope banked state elsewhere — `sha256`
  > itself keeps a `cbank()`-banked message schedule (`&W + cbank() * 512`),
  > which is fail-closed for a verify (a corrupted digest mismatches) but is the
  > same structural pattern. Not probed.

  `_agnosai_auth_validate_jwt` now calls `_agnosai_auth_rsa_verify_locked`
  (`src/server/auth.cyr`), which holds a process-global mutex across
  `rsa_pkcs1v15_verify_sha256`. **Do not remove that lock as an optimisation** —
  its header states why, at length, and `tests/server_auth_lane_race.tcyr` fails
  if it goes.

  **The mechanism.** sigil's RSA verify workspace is a set of *file-scope*
  globals indexed by a per-thread lane, and `_rsa_pkcs1v15_check`
  (`lib/sigil.cyr:17887`) ends

  ```
  return ct_eq_bytes(rem, rexp, n_len);
  ```

  where `rem = &_rsa_em + bk*512` and `rexp = &_rsa_expected + bk*512` — **both
  operands of the security decision live in the same shared object**, and the
  comment at `:17780-17789` states the workspace is never wiped per lane.
  `ct_eq_bytes` (`lib/ct.cyr:45-53`) is a plain OR-accumulating compare with no
  structural gate, and `_rsa_recover_em` (`:17847-17872`) performs no PKCS#1
  validation, so that one comparison is the entire decision. A colliding thread
  that leaves a *consistent* valid pair in the lane makes the next thread's
  compare succeed on bytes that were never its own.

  **Lanes collide structurally, and it is not a concurrency threshold.**
  `cbank()` (`lib/sigil.cyr:4403-4418`) assigns
  `(atomic_fetch_add(&_crypto_next_bank, 1) % 63) + 1` — 63 lanes — and **never
  releases one**; there is no decrement anywhere in sigil. The bound is 63
  *lifetime* crypto-touching threads. agnosai has 100 pool workers
  (`server/serve.cyr:117` → `:529` → `lib/sandhi.cyr:14270`/`:14321`), plus a
  detached thread per orchestrator job, plus up to 500 in
  `tools/builtin/load_testing.cyr`.

  **Measured before the fix** — 100 threads × 8000 iterations against a real
  RSA-2048 vector, forged signature = valid signature with one byte flipped so
  the digest, and therefore `rexp`, is identical:

  | | |
  |---|---|
  | forged signatures **accepted** | **888 of 400,000** (~1 in 450) |
  | valid signatures **rejected** | **281,965 of 400,000** (70%) |

  Reproduced independently three times (888 / 1674 / 314) by agents that were
  each trying to *refute* it.

  ⚠ **Pinning every thread to one lane shows zero false accepts and near-total
  false rejects. That is not evidence of fail-closed.** Extreme contention
  corrupts the lane so continuously that no clean snapshot survives to match
  against. The bypass lives in the *realistic* regime — 100 threads over 63
  lanes gives low-multiplicity pair collisions, which is what produces it.
  Anyone re-testing by hammering a single lane will wrongly conclude it is safe.

  **Exposure**: RS256 mode only. `agnosai_auth_config_with_jwt`
  (`auth.cyr:79-85`) sets `ENABLED=1` itself, so **`AGNOSAI_JWT_PUBLIC_KEY`
  alone turns auth on** — `AGNOSAI_AUTH_ENABLED` is not required, which is worth
  knowing because it widens who is affected. Shared-secret mode never reaches
  the RSA path; auth-disabled never reaches it.

  **Capping `AGNOSAI_SERVE_WORKERS` at 63 was considered and rejected**: lanes
  are held for a thread's life so unbounded detached threads wrap anyway, and
  that constant is also sandhi's connection ceiling, so it would surrender 37%
  of concurrent connections for no guarantee.

  Cost of the lock: ~0.85 ms per verify under contention, an
  authenticated-request ceiling around ~1.2k/s on this path only.

  **Owed upstream to sigil**: hold the verify workspace in function-scope
  locals. Verified viable — it needs 1,536 bytes against a **122,880-byte**
  per-fn stack budget (`cyrius/src/frontend/parse_decl.cyr:89`, bisected at
  122,864 B stays / 122,872 B relocates), and sigil's own "function-scope arrays
  are static globals" premise (`:17779`) is **stale**: probed at four recursion
  depths with distinct addresses and 200,000 concurrent passes, zero corruption.

  ⚠ **Wider than JWT, and not yet addressed.** A brace-depth scan finds **62
  file-scope banked globals** in sigil, including the shared bignum engine
  (`_bn_mont_*`, `_bn_exp_*`, `_bn_inv_*`) — so two aliased threads corrupt each
  other even running *different* primitives — and the PSS/ECDSA/Ed25519 lanes
  that `lib/tls_native_hs13.cyr:257-284` routes TLS 1.3 CertificateVerify
  through. agnosai makes outbound HTTPS from `tools/agnos.cyr:244`,
  `tools/remote_registry.cyr:156`, `guarded_fetch.cyr` and up to 500 concurrent
  threads in `load_testing.cyr`, so **TLS peer authentication rides the same
  mechanism**. Structurally identical, not probed.

### Added

- **M12 bite 1 — `llm/inference_queue` is ported, and it was NOT out of scope.**
  The last unported module under `src/`. **18 mutation probes, 18 kills**;
  `tests/llm_inference_queue.tcyr` is **69 assertions**.

  ⚠ **`src/llm/mod.cyr` said this file "defers with that feature", and that was
  wrong twice over.** Wrong on the standing rule — the port is all of
  `rust-old/`, and a cargo feature gate is not a scope boundary — and already
  contradicted by its own sibling: `llm/router` ports its two
  `#[cfg(feature = "hwaccel")]` functions and says so in its header. `[deps.majra]`
  is declared and vendored either way. The note is corrected in place.

  Three forced substitutions, all from the absence of an async runtime, all in
  the module header:

  - **`enqueue` is synchronous**, so `pending()` is 1 the instant it returns.
    The oracle wraps `queue.enqueue(item)` in a `tokio::spawn`, which is why its
    own test sleeps 10 ms before asserting `pending() == 1`. The port's
    guarantee is strictly stronger, so the suite asserts it with **no sleep** —
    that assertion is what pins the substitution.
  - **`spawn_worker` returns a stop handle, not a `JoinHandle`.** `abort()` has
    no equivalent for a detached OS thread. The handle also publishes an
    `EXITED` flag on the way out, because `_stopped` only reads back what
    `_stop` wrote — a worker that ignored the flag entirely passed until the
    thread's own acknowledgement was observable.
  - **The reply is a `chan_new(1)`**, a oneshot that does not consume itself.

  ⚠ **`enqueue` holds a mutex the oracle does not need**, and it is not
  belt-and-braces. majra's `queue_item_new` allocates with `fl_alloc`, which is
  **not thread-safe** — `lib/freelist.cyr` pops the global `_fl_heads` lists
  with plain loads and stores, where `alloc` has a process-wide CAS spinlock
  (`lib/alloc.cyr:28`). The item is built by the *caller*, so `cpq_enqueue`'s
  own mutex does not cover it. That is majra 2.6.1's `relay_receive` bug one
  layer up. The lock fixes agnosai's self-race, not the process-wide hazard.

  ⚠ **`agnosai_map_priority` is a five-arm ladder and must not become
  arithmetic.** The two enums are exact inverses today — agnosai's Background is
  0, majra's is 4 — so `4 - p` passes every assertion and breaks silently the
  first time either side inserts a level. The suite asserts the inversion
  numerically as well as through the mapping, and a `4 - p` mutant is killed by
  the out-of-range case. The ladder is also the bounds check: majra's
  `pq_enqueue` clamps `>= NUM_PRIORITIES` but **not** negatives, so a -1 would
  reach `load64(pq + pri * 8)` and read before the queue.

  ⚠ **The transport is a function pointer, and a survivor is why.** A mutant
  that passed 0 to `settle` instead of the response **survived every
  assertion**, because with no gateway listening only the failure arm is
  reachable and the response is unused there. `agnosai_inference_queue_run_item_with`
  takes the chat call as a `callptr` target, the way `tools/agnos.cyr` does for
  the same reason; nothing is injected in production.

- **M12 bite 2 — `tests/server_routes_sse.tcyr`, a suite that did not exist.**
  All 863 oracle test functions were screened against the Cyrius suites. Two
  flagged, and both were real:

  ⚠ **`src/server/routes/sse.cyr` was the ONE `routes/*` module with no test
  file.** Not a naming artifact: `tests/server_sse.tcyr` covers
  `src/server/sse.cyr`, the event **bus**, and `tests/server_router.tcyr` only
  pins that `GET /api/v1/crews/{id}/stream` reaches `AGN_ROUTE_CREW_STREAM`.
  Nothing asserted anything the handler writes. **31 assertions.**

  The handler streams to a raw fd rather than returning a response object, so it
  is driven against a capture **file** — `sandhi_server_send_chunked_start` and
  `send_chunk` only `write(2)`, so the file holds exactly the bytes a client
  would read. The active-crew case needs the handler on its own thread, and the
  handoff waits for the sender's **receiver count** to reach 2 rather than
  sleeping: a sleep races in the direction that hides the bug, because tearing
  the crew down early sends the handler down the unknown-crew path where every
  assertion still has something to match on the wrong frame.

  Past the oracle: the error frame's wire shape, that `has` is asked **before**
  `subscribe` so probing a nonexistent crew leaves no bus entry behind, and that
  an **uppercase** uuid reaches a crew registered in lowercase instead of
  reporting "crew not found" for a crew that is running.

  ⚠ **`multiple_crews_tracked_independently` had no counterpart either.** Every
  other assertion in `tests/orch_orchestrator.tcyr` runs one crew, so a registry
  with a single slot passed the whole suite. Added; that suite is now **55
  assertions**.

- **M12 bite 3c — the scoring benchmarks, and they confirm an O(n²) sort.**
  All seven `rust-old/benches/scoring.rs` ids are now in `benches/orch.bcyr`.
  The oracle sorts with `sort_by` (pdqsort, O(n log n),
  `rust-old/src/orchestrator/scoring.rs:212`); the port hand-rolls an insertion
  sort (`src/orchestrator/scoring.cyr:294-303`).

  | agents | measured | |
  |---|---|---|
  | 100 | **127.8 µs** | sort ≈ 33% |
  | 300 | **626.0 µs** | predicted 637.8 — **within 2%** |
  | 1000 | **5093.0 µs** | sort ≈ 83% |

  Fitting `a·n + b·n²` to the 100 and 1000 points gives a = 0.863 µs (scoring)
  and b = 0.00421 µs (sort). The 300-agent row is an **independent** point that
  tests that fit rather than being used to build it — two points can be fitted by
  a quadratic but not tested against one. Crossover at **n ≈ 205**.

  ⚠ **A performance note, not a DoS vector — the previous entry said otherwise
  and was wrong.** `AGNOSAI_CREW_MAX_AGENTS` is **100**, enforced at
  `src/server/routes/crews.cyr:353`, so nothing reachable over HTTP passes n=100,
  where the sort is a third of a 128 µs call. The crossover is beyond the cap.
  Only a direct library caller is unbounded. I had repeated the gap analysis's
  "attacker-influenceable agent count" without checking for a cap.

  ⚠ The agents must be **varied**. Identical agents tie on every score, and a
  stable insertion sort walks a tied list in O(n) because the shift loop breaks
  on the first comparison — which is exactly why `rank_agents_16`, 16 identical
  agents, never showed this in two weeks of history.

  **Left open deliberately:** whether to replace the sort. It is a real
  complexity divergence, so CLAUDE.md wants a fix or an ADR — but at the enforced
  cap it costs ~42 µs, and the honest answer may be an ADR recording the bound.

- **M12 bite 3b — the 83 bench gaps are closed.** Six agents, one per
  `benches/*.bcyr`, each compiling and running its own file; every result then
  handed to a separate agent told to assume it was wrong. **All 9 files compile;
  `bench-history.csv` goes 106 → 190 rows.**

  The six adversarial reports are kept verbatim in
  [`docs/audit/m12-bench-audit-2026-08-10.md`](docs/audit/m12-bench-audit-2026-08-10.md)
  with triage. **Several shipped comments are known-wrong and are listed there
  rather than fixed** — read a file's section before editing its rows.

  Two acted on, and the pair is the point:

  - **FIXED — four fleet placement shapes never reached the sort.**
    `vec_sort_by` (`lib/vec.cyr:340-352`) runs an O(n) already-ordered pre-check
    and returns before `_vec_introsort`. Their comments claimed they guarded the
    score-only-comparator divergence at `src/fleet/placement.cyr:20-23` — with
    which every adjacent compare returns 0, the pre-check still short-circuits,
    and the timing is identical. Structurally blind to the one regression named.

    ⚠ **Reordering the input does not fix it**, which the first attempt did:
    `AGN_PR_INDEX` comes from the scan position (`placement.cyr:283`) and
    survivors are pushed in scan order, so output indices are ascending *by
    construction*. A stride shuffle measured **11.763µs** against **11.722µs** —
    no difference, because there was none to measure. Varying the *scores* over a
    four-tier VRAM sawtooth prices it: **19.53µs against 11.80µs.**

  - **REJECTED — `clock_epoch_secs = 1.318µs` is real.** A verifier called it
    unsourced and implausible, reasoning from `lib/bench.cyr:6`'s documented
    `clock_gettime: ~120ns` and from `uuid_v4_generate` costing 501ns while
    making a real `getrandom`. Measured independently at 2,000,000 iterations:
    **1.315µs**. The implementing agent was right and the verifier — in the
    confident, well-cited style that reads as reliable — was wrong.

    ⚠ **It is `lib/bench.cyr`'s constant that does not hold here**, by 11×,
    because Cyrius issues a raw `syscall(228, …)` rather than taking the vDSO
    path. That constant is what every benchmark in the ecosystem implicitly
    subtracts. The figure is now a measured row (`clock_epoch_secs_baseline`) so
    the arithmetic is falsifiable from the CSV rather than asserted in prose.

  Six of fleet's 19 gaps — the `scoring.rs` set — shipped nowhere; closed
  2026-08-11, see the next entry.

- **The remaining bench gap is mapped, by a seven-way parallel analysis with an
  adversarial audit on each.** Every oracle criterion id classified against the
  tree: **83 real gaps, 10 already covered**, targeting `core`, `orch`, `tools`,
  `server`, and two new files (`fleet.bcyr`, `definitions.bcyr`).

  ⚠ **The audits corrected the analyses in every single group**, and that is the
  part worth keeping: a fabricated "~4,500 string comparisons" figure, a wrong
  allocator model behind three iteration counts (`vec_new_a` preallocates 16
  slots — there is no 1→2→4→8 growth), a `sakshi` log-level trap that does not
  exist (`SK_INFO=3 < SK_DEBUG=4`, so the guard already returns), and the compile
  blocker above. **The raw analyses are not safe to follow verbatim.**

  ⚠ **One claim from the audits did NOT survive my own check, and the roadmap
  records the correction rather than the claim.** An agent reported
  `agnosai_scheduler_load_dag` sorting all DAG keys as a *parity divergence*
  needing a fix or an ADR. Reading `agnosai_scheduler_kahn_sort` shows it sorts
  the zero-in-degree seed itself and sorts each successor list inside its loop —
  both faithful to the oracle — so the caller's key order affects nothing and the
  output is identical either way. It is **redundant work, not a divergence**:
  a per-load insertion sort over every key whose result the next sort discards,
  ~n²/4 comparisons on a 500-task DAG against the oracle's ~0. Left unfixed
  deliberately until the scheduler benchmarks exist, so the deletion can be shown
  rather than argued.

- **M12 bite 3 — `benches/llm.bcyr`, and `benches/` had nothing for `src/llm/`
  at all.** Six `.bcyr` files and not one touched the LLM group, so the routing
  matrix every crew task crosses had no number. All three of
  `rust-old/benches/llm_router.rs`'s criterion groups are reproduced, plus the
  inference queue.

  **The benchmark immediately found a defect in a dependency.** majra's
  `pq_dequeue` pops with `vec_remove(tier, 0)`, which shifts the whole tail — so
  one pop is O(n) in the tier depth and a full drain is **O(n²)**. Measured, mean
  cost of one pop while draining a tier of that depth:

  | tier depth | per pop | ratio |
  |---|---|---|
  | 2,000 | 2.00 µs | — |
  | 4,000 | 4.02 µs | **2.01×** |
  | 8,000 | 7.92 µs | **1.97×** |
  | 16,000 | 15.56 µs | **1.96×** |

  Doubling the depth doubles the per-pop cost, which rules out cache effects. At
  200,000 queued the mean pop was **198.7 µs** and the drain took ~40 s of
  memmove. This is the design case rather than a pathological one — the queue
  exists so background work is *allowed* to accumulate behind interactive work.
  `benches/llm.bcyr` therefore measures the drain at **two** depths, so the slope
  stays legible in `bench-history.csv` instead of averaging into one
  uninterpretable figure. Filed upstream as
  `majra/docs/development/issues/2026-08-10-pq-dequeue-is-linear-so-draining-a-queue-is-quadratic.md`.

- **⚠ THREE OF THE SIX BENCHMARK FILES DID NOT COMPILE, and `cyrius bench` had
  been reporting `5 passed, 3 failed` unnoticed.** `benches/server.bcyr`,
  `benches/orch.bcyr` and `benches/tools.bcyr` all had include lists that had
  gone stale against `src/`, so every benchmark in them — **50 of the 79 in the
  tree**, including the whole 35-shape orchestration set — had stopped running.

  Cyrius resolution is single-pass, callees before callers, so these were hard
  undefined-symbol errors rather than warnings:

  - `src/telemetry/mod.cyr` missing from all three. `llm/hoosh`,
    `orchestrator/crew_runner` and `tools/native` record GenAI spans
    ([ADR 017](docs/adr/017-genai-span-call-sites.md)), which landed after these files were
    last touched.
  - `src/strcase.cyr` missing from `server.bcyr` and `orch.bcyr` —
    `server/prompt_guard.cyr:93` calls `agnosai_str_contains_ci`.
  - the sandbox group and `definitions/loader` missing from `server.bcyr`, since
    `tools/mod` gained a sandbox dependency when `tools/python_tool` landed.
  - `src/server/routes/definitions.cyr` missing from `server.bcyr` —
    `router.cyr` dispatches `AGN_ROUTE_LIST_PRESETS` to
    `agnosai_route_list_presets`, added by M10.

  All three now compile and report. **This is why "never skip benchmarks" is a
  rule about the gate and not only about the numbers**: a benchmark that stops
  compiling reports nothing, and nothing looks exactly like no regression.

  ⚠ **The gate was never silent — it was never invoked.** `cyrius bench` exits
  **1** on a compile error (verified against a deliberately broken `.bcyr`), and
  `scripts/bench-history.sh` runs it under `set -euo pipefail`, so it would have
  aborted rather than recorded partial rows. The last recorded run was
  **2026-08-07**; `src/` moved under `benches/` in the three days after, and
  nothing ran it again. **106 rows recorded on the fixed tree**, against 79
  benchmark shapes — several shapes are parameterised helpers that report more
  than once. The real hole was structural: **`check-clean.sh` did
  not sweep `benches/` and CI never compiled it.** Both fixed —
  `.bcyr` files join the fmt and lint loops, and CI gains a `Benchmarks` step
  that exists for the compile rather than the numbers, since CI timings are too
  noisy to gate on.

  Found by an **adversarial audit** of a benchmark-gap analysis, which flagged it
  as a blocker the analysis itself had not mentioned.

- **M12 bite 7 — the user-facing docs described a binary that no longer exists.**
  `README.md`, `docs/guides/api-reference.md` and `docs/architecture/overview.md`
  all told a reader to run **`agnosai-server`**, the Rust tree's
  `[[bin]]`. The Cyrius build produces one binary, **`agnosai`**
  (`cyrius.cyml` `[build].output` / `[release].bins`). Every instruction in the
  README's Quick Start was a `cargo` command against a tree with no root
  `Cargo.toml`, including a `make check` with no Makefile.

  Corrected across all three, plus: the "Usage as a Library" section now shows a
  `[deps.agnosai]` stanza and Cyrius code (the Rust version is kept in a
  `<details>` for comparison, since it is still the parity oracle); the test-suite
  section shows `cyrius tests tests` and the real numbers; and the project-structure
  block notes that its `[feature: …]` tags are the Rust tree's cargo features and
  **are not scope boundaries here** — every module so tagged is built
  unconditionally.

  ⚠ **`docs/guides/adding-wasm-tools.md`'s `cargo build --target wasm32-wasip1`
  is CORRECT and was left alone.** That instruction is for a third-party tool
  author building against the Rust SDK, which is exactly the surface that stays
  Rust. Sweeping every `cargo` out of the docs would have broken it.

- **M12 bite 6 — the four `cargo-fuzz` targets, as real `fuzz/*.fcyr` harnesses.**
  **3,414 malformed inputs across four harnesses, zero faults.**

  ⚠ **`cyrius fuzz` EXISTS, and a first draft of this work was written around a
  claim that it did not.** So does `cyrius doctest`. Both were asserted absent
  without running bare `cyrius`, which lists them under *Quality*. The standing
  rule — verify a claimed toolchain gap before writing around it — was already in
  memory and was not followed. The draft `tests/fuzz_parsers.tcyr` is deleted in
  favour of the idiomatic form.

  ⚠ **And underneath that, a worse finding: `tests/agnosai.fcyr` — the harness
  `cyrius port` scaffolded on 2026-07-28 — had a `fuzz_main` that returned 0
  without reading its input.** `cyrius fuzz` had been reporting `1 passed` for it
  ever since, for a harness that tested nothing. Nothing in CI ran it either. The
  same was true of `tests/agnosai.bcyr`, a scaffolded `noop` benchmark sitting in
  `tests/` where an audit of `benches/*.bcyr` could not see it — now
  `benches/harness.bcyr`, kept because a measurement floor is genuinely useful,
  with its bench name unchanged so its history stays continuous.

  `fuzz_main(data, len)` mirrors libfuzzer's `fuzz_target!(|data: &[u8]|)`. All
  four oracle targets are the same four lines — arbitrary UTF-8 into a parser,
  result discarded — so the property is *no panic* and the value is entirely in
  the input distribution. `cyrius fuzz` does not generate input, and a random
  generator would be **worse**: a fuzz failure CI cannot reproduce is a failure
  nobody fixes.

  So the corpus is deterministic, built from the two generators that actually
  find parser bugs: a **truncation sweep** (every prefix of a valid document,
  which walks every length check and look-ahead straight off its boundary) and a
  **byte-substitution sweep** (each offset × NUL, `"`, `\`, `{`, `]`, 0xFF),
  plus 25 hand-written JSON-killers — lone surrogates, `1e999999`,
  `9223372036854775808`, an embedded NUL, 64-deep nesting both closed and left
  open.

  ⚠ **It reaches past the oracle.** libfuzzer guards with
  `if let Ok(s) = std::str::from_utf8(data)`, so the Rust targets only ever see
  valid UTF-8. A Cyrius `Str` is bytes and `bayan_json_v_parse_buf` takes
  (ptr, len), so **0xFF reaches the parser here and cannot upstream**.

  ⚠ The suite re-parses the pristine seed after every sweep. A parser can survive
  malformed input by leaving a scratch buffer or a global error slot in a state
  that breaks the *next* caller, and that failure never appears as a crash during
  the sweep. The corpus size is asserted **exactly** rather than as a threshold,
  because a threshold passes while half the corpus quietly stops being generated.

  Found in passing: **`agnosai_crew_from_value` requires `id`**, and it is the
  only required field — `name`, `agents` and `tasks` all default — so a seed
  without one makes the whole sweep re-measure the same early return. The first
  draft of the corpus had exactly that bug.

  Both `cyrius fuzz` and `cyrius doctest` are now gated: `fuzz` as its own CI
  step, `doctest` in `check-clean.sh` over every file carrying a `# >>>` block.

- **M12's implementation work is COMPLETE — nine bites, 2026-08-10/11.** Nothing
  is left under `src/`, `tests/`, `benches/`, `fuzz/` or `examples/`.

  | | |
  |---|---|
  | `src/` modules | **all ported** — `llm/inference_queue` was the last |
  | test suites | **97**, 0 failures |
  | reference coverage | **1561/1561 (100%)** |
  | benchmarks | **10 `.bcyr`**, ~200 rows, all compiling |
  | fuzz harnesses | **4**, 3,414 malformed inputs, 0 faults |
  | doctests | **1** — the only real one under `rust-old/src/` |

  What remains is the WASM **execute** path (needs `wasmtime` installed; the
  manifest half is tested) and five decisions that are the maintainer's, not owed
  work: **D1** mount `rate_limit`, **D2** `"personality": null`, and the three
  opened by this work — **D3** memoize `builtin_presets()`, **D4** `rounds x batch`
  for the bench sweep, **D5** dispatch rows including body serialization.

- **⚠ BENCH DISCONTINUITY 2026-08-11 — nine committed rows changed what they
  measure. Do not compare them across this date.**

  Two fixture corrections in bite 9 were right on the merits and both re-baseline
  existing ids. Recording it because `bench-history.csv` is the proof, and a
  silent re-baseline turns that proof into noise:

  **`benches/server.bcyr`** — the fixture registered ONE tool where
  `rust-old/benches/server.rs` registers two. Fixing it moves four rows by
  50–108%, because `GET /api/v1/tools` and the MCP `tools/list` envelope both
  serialize every registered tool:

  | row | before | after |
  |---|---|---|
  | `route_tools_global` | 2223 ns | ~4500 ns |
  | `route_tools_arena` | 1370 ns | ~2740 ns |
  | `route_mcp_global` | 3883 ns | ~6100 ns |
  | `route_mcp_arena` | 2339 ns | ~3520 ns |

  **`benches/tools.bcyr`** — registry keys were unpadded 6-byte strings and the
  miss key was `"nonexistent"`, so the 5/50/500 sweep conflated registry size
  with key length and the miss probe took a different hash path from the hit.
  Padding the keys and matching the miss key's length re-baselines
  `tool_registry_get_5`, `_get_50`, `_get_500`, `_has_50_hit` and `_has_50_miss`.

  Every other pre-existing row is within ±3%, so the discontinuity is exactly
  these nine and nothing else. Both changes make the rows measure what their
  names claim; neither is a regression.

- **M12 bite 9 — the bench audit's remaining findings, applied file by file.**
  Four agents, one per `.bcyr`, each told the audit had already been refuted three
  times and to verify every finding against the tree before acting.

  ⚠ **The rejections are the valuable part.** They independently re-derived my
  `clock_epoch_secs` rejection, and caught things I had not: the audit says
  "nine `.bcyr`" where there are ten and uses that count as the reason a dropped
  bench line is easy to miss; its "numbers cohere" arithmetic assumes 15 fields
  per agent where the serializer emits 14; and its citation for
  `AgentDefinition`'s derive is wrong in both span and field inventory.

  Escalations acted on:

  - **`_agnosai_assembler_best` memoizes `match_score` where the oracle recomputes
    it**, and it was undocumented. Verified against
    `rust-old/src/definitions/assembler.rs:34-47`: `Iterator::max_by` calls its
    comparator n−1 times and the comparator scores **both** sides, then `.filter`
    scores the winner again — **39 evaluations per member, 195 per 5-member call**,
    plus a deep `.cloned()` per pick. The port scores once per agent and reuses the
    cached value — **20 per member, 100 per call**, returning borrowed pointers.
    Identical results (`match_score` is pure), so this is a module note in
    `src/definitions/assembler.cyr` rather than an ADR — recorded so nobody reads
    `assemble_team_5m_20a` as the oracle's cost. It is roughly half of it.
  - **`lib/bench.cyr:6`'s `clock_gettime: ~120ns` is wrong by 11x** — filed
    upstream as
    `2026-08-11-lib-bench-documents-clock-gettime-at-120ns-it-is-1300ns.md`, with
    eight runs at 2,000,000 iterations and the reason (`lib/chrono.cyr:75` issues a
    raw `syscall(228)`, not the vDSO path libc takes). The other three constants in
    that block check out, so it is one wrong line rather than a stale block.

    ✅ **RESOLVED in cyrius 6.5.19** — the constant is retired for a measured
    `bench_clock_overhead_ns()`. ⚠ **The reason given above is wrong on this
    host**: the vDSO path costs the same as the raw syscall, because the
    clocksource is **hpet** and the vDSO falls back to the syscall. See the
    6.5.19 entry under **Changed**.
  - **`src/server/prompt_guard.cyr` carried a stale number.** Its header claimed a
    clean 4 KB scan costs **273 µs**; the committed row says **352 µs** — 29%
    drift, unnoticed because a figure frozen in a comment has nothing to
    reconcile it against. It now points at the bench id instead.

  Three new open decisions, all in `roadmap.md`, none taken:

  - **D3** — `GET /api/v1/presets` re-parses all 18 documents per request
    (~744 µs parse, ~145 µs serialize, 1,016,776 bytes) for a compile-time
    constant. **Not fixed**, because `rust-old/src/definitions/loader.rs:122`
    does exactly the same, so memoizing would be the divergence. The leak half is
    already gone now that the arena arm is wired.
  - **D4** — every one of the ~200 rows in `bench-history.csv` prints
    `min == max == avg`, by construction: each benchmark takes exactly one
    sample. `lib/bench.cyr:198-211` documents a `rounds x batch` form that would
    give real dispersion; measured run-to-run spread is ~5%, which is exactly what
    a reader currently cannot see. Changing one file makes it incomparable with
    nine others; changing all ten re-baselines the CSV. Raised independently by
    two agents auditing different files.
  - **D5** — the dispatch rows stop at the response object where the oracle's
    `tower` service serializes to bytes.

- **M12 bite 8 — the oracle's shipped WASM fixture is now a conformance test.**
  `tests/tools_wasm.tcyr` loads
  `rust-old/examples/wasm-tools/hello-tool/manifest.json`, transcribed byte for
  byte, through `agnosai_wasm_load_tool_package` — 84 assertions.

  Everything else in that suite parses manifests written for the test. This one
  is what `sdk/agnosai-tool-sdk` actually publishes to tool authors, so it is
  where drift between the SDK's format and this loader would surface — and it is
  the only place `"required": false` arrives from a real published manifest
  rather than from a case constructed to exercise it. Since the SDK stays Rust by
  design, conformance is the only thing agnosai can owe it.

  ⚠ **Only the EXECUTE half stays blocked.** `wasmtime` is not installed here, so
  the `.wasm` beside the manifest is the 8-byte header stub. The manifest parse,
  the `<name>.wasm` resolution, both error policies and the whole result ladder
  need no runtime.

  ⚠ Found while adding it: `_T_ROOT` in that suite is created but never cleaned,
  so its `load_all_tool_packages` count assertions break on anything left behind
  — and the failure ("got 3, expected 2") accuses the counting logic rather than
  the leftover. Cost me a wrong diagnosis before I spotted it; recorded in the
  file so the next reader does not repeat it.

- **M12 bite 5 — the doctest and `examples/`.**

  **`src/core/mod.cyr` now carries a real `# >>>` doctest that `cyrius doctest`
  runs**, plus `tests/core_mod_doctest.tcyr` (13 assertions) at the assertion
  level, since a doctest can only check an exit code. Only **one** of the four
  fenced blocks under `rust-old/src/` is a real doctest, `core/mod.rs`'s — the
  others are ` ```text `, ` ```ignore ` and ` ```yaml `, and `cargo test`
  compiles none of them.

  ⚠ **`cyrius doctest` auto-prepends NOTHING** — not `[deps].stdlib`, not the
  `[deps.NAME]` bundles, not even `lib/str.cyr`, where `cyrius tests` and
  `cyrius bench` prepend all of it. Measured: a doctest calling `str_from` in
  this project reports `undefined function 'str_from'`. That is why **24
  `include` lines** precede two lines of example. cyrius's own `lib/hashmap.cyr`
  doctest is broken by exactly this — it includes `lib/string.cyr` where it needs
  `lib/str.cyr` — and both are filed upstream as
  `2026-08-10-doctest-does-not-auto-prepend-deps-like-tests-and-bench-do.md`.

  ⚠ Every symbol it touches is already covered by `core_agent`/`core_task`/
  `core_crew`, and that is not the point. A doctest asserts that **the example a
  reader is shown still works** — the one test that fails when an API change
  silently invalidates the prose. `src/core/mod.cyr` now carries the block it
  mirrors, with a note to move both together.

  **`examples/simple_crew.cyr`** is the first file in a directory `README.md:35`
  had been documenting for months. It builds and runs against nothing:

  ```
  Crew completed with status: completed
    task output: Analyze the project structure
  ```

  ⚠ **`sdk/agnosai-tool-sdk/` and `rust-old/examples/wasm-tools/` stay Rust, and
  that is a decision, not a deferral.** The SDK is published to *third-party tool
  authors* who compile it to `wasm32-wasip1`; the sandbox executes the result.
  Neither is linked into `build/agnosai`. Rewriting them in Cyrius would break
  every tool author on the published protocol. What agnosai owes is
  **conformance** — that `tools/wasm_tool.cyr` implements the SDK's
  `{"parameters": …}` / `{"result", "success", "error"}` contract, which it does
  and `tests/tools_wasm.tcyr` pins.

  Also corrected: `src/core/mod.cyr` still listed the `#[cfg(feature = "hwaccel")]`
  half of `resource.rs` as "not ported YET". **It shipped with M11** —
  `agnosai_hw_inventory_from_hwaccel` and the whole `TrainingMemoryEstimate` set
  are at `core/resource.cyr:773-910`. `AgentDefinition::personality` is now the
  only carve-out, and it is the one the user actually set.

- **M12 bite 4 — `tests/integration_crew_with_tools.tcyr`.**
  `rust-old/tests/crew_with_tools.rs` sits under `rust-old/tests/` rather than in
  a module's `#[cfg(test)]` block, so **the per-module screen could not see it**
  and it had no Cyrius counterpart. Its two `#[tokio::test]`s are the only
  end-to-end registry → crew → runner exercises in the oracle. **29 assertions.**

  ⚠ The file's name oversells what it couples, in the oracle and therefore here:
  it builds a `ToolRegistry`, registers `EchoTool`, asserts on it — and then calls
  `CrewRunner::new(spec)` **without it**. The crew runs the placeholder path
  throughout, so the tool assertions are standalone and the pipeline assertions
  are about DAG ordering. Reproduced exactly rather than "improved": wiring the
  registry in would test something the oracle does not.

  Past the oracle, the DAG positions are asserted to sum to 3 — a permutation of
  0,1,2. The oracle checks `len == 3` plus two `<` compares, which a runner that
  emitted the same result three times would satisfy.

- **M11 is COMPLETE — all six bites.** Both `hwaccel` halves,
  `tools/python_tool`, `sandbox/wasm`, `tools/wasm_tool`, `tools/wasm_loader`:
  **48 mutation probes, 48 kills**.

  ⚠ **`sandbox/wasm.rs` was not in M11's scope until this work.**
  `src/sandbox/mod.cyr` called it "excluded rather than postponed … WASM as a
  format is an explicit cyrius non-goal", which ADR-006's own 2026-08-07
  correction had already overturned. 521 lines and 11 oracle tests.

  **The transport took three upstream round trips to settle**, all of them
  consumed rather than merely filed:

  - **kavach 3.11.8** — [ADR 006](docs/adr/006-cx-tool-sandbox.md)'s correction
    named kavach's wasmtime backend, and against 3.11.7 that backend was
    hardcoded unavailable, had **no stdin channel**, and reported every guest
    failure as a **success with empty stderr**. The oracle's whole contract is
    JSON on stdin and a meaningful exit code, so a WASM tool that cannot be
    given parameters is not a port of that file. Fixed upstream; agnosai pins
    3.11.8 as a **floor**.
  - **sankoch 2.7.7** — `zip_bound` replaced the copy of sankoch's record layout
    that `definitions/packaging` had been carrying, and `zip_last_error()` makes
    an encrypted archive say so instead of being indistinguishable from
    corruption ([ADR 018](docs/adr/018-sankoch-path-check-on-import.md) point 6).
  - **cyrius 6.5.17** — `distlib`'s self-check compiled a bundle without the
    stdlib leaves it had just written to the sidecar, which made kavach's
    release CI red for a reason that was not in kavach.

  [ADR 019](docs/adr/019-wasm-tools-spawn-wasmtime-directly.md) records the
  transport, including the direct-`wasmtime` decision it superseded within a day
  once 3.11.8 landed.

  Behaviours pinned that no oracle test reaches:

  - **The accelerator mapping is not a pass-through**, though it reads like one:
    `ACCEL_TPU = 8` against `AGNOSAI_ACCEL_TPU = 5`, so a bare cast is right five
    times of six and silently turns every TPU into an Intel NPU.
  - **`suggest_quantization`'s argument order is flipped** against the oracle;
    Cyrius types neither parameter, so passing them straight through compiles
    and reads a parameter count as a registry struct. That mutant segfaults.
  - **`fits_in` sums device VRAM only**, so 512 GB of RAM with no GPU fits
    nothing — and ai-hwaccel answers training memory in **x1000 fixed point**,
    so storing it raw makes a 14 GB model read 14000 while every ordering
    assertion still passes.
  - **A timeout that reports exit 0 is still a timeout.** The only input where
    the classifier's first two checks are distinguishable, and the one that
    matters: reversed, a run killed at the deadline reads as a clean success.
  - **A guest's own `proc_exit(n)` survives** — mapping every non-zero code onto
    the trap sentinel would erase it.
  - **`load_module` validates magic AND version**, because a CLI cannot
    pre-compile: a magic-only check accepts a version-2 module and defers the
    failure to an exec-time trap.
  - **The `.wasm` filename comes from the manifest's name, not the
    directory's** — every oracle fixture has the two agree.
  - **`load_tool_package` propagates and `load_all_tool_packages` swallows**, so
    one broken package in a directory is a count that is quietly one lower.
  - **`version` defaults to `"0.0.0"`, `parameters` to empty, `name` and
    `description` are required** — four fields, three policies.
  - **Non-JSON stdout is untrimmed here and trimmed in `python_tool`.** The two
    result ladders are otherwise the same decoder; that is the second instance,
    and CLAUDE.md says extract at the third.

  ⚠ **`wasmtime` is a host requirement and is not installed on this box**, so
  the end-to-end arm is guarded. Everything else is reachable without it,
  because each piece was split out of its caller for exactly that reason — and
  a mutant emitting the bare parameter map instead of the SDK's
  `{"parameters": …}` wrapper survived every assertion until the marshalling was
  split out too.

- **M11, three of six bites: the `hwaccel` halves of `llm/router` and
  `core/resource`, and `tools/python_tool`.** 25 mutation probes, 25 kills.

  ⚠ **The accelerator-type mapping is not a pass-through, and it looks like
  one.** ai-hwaccel numbers `ACCEL_TPU = 8` while `AGNOSAI_ACCEL_TPU = 5`;
  CPU/CUDA/ROCm/Metal/Vulkan are 0-4 on both sides, so a bare cast is right five
  times out of six and silently turns every TPU into an Intel NPU. All thirteen
  unmapped ai-hwaccel variants clamp to CPU — deliberately, so an NPU still
  matches CPU work and never matches a GPU requirement it cannot serve.

  ⚠ **`suggest_quantization`'s argument order is FLIPPED against the oracle.**
  Rust takes `(model_params, registry)` and ai-hwaccel's `reg_suggest_quant`
  takes `(registry, model_params)`. Cyrius types neither parameter, so passing
  them straight through compiles and then reads a parameter count as a registry
  struct — the mutant for it segfaults rather than failing an assertion.

  ⚠ **`HardwareInventory::from_hwaccel` does not make the CPU profile a
  device.** It is diverted into `memory_total_mb` + `cpu_cores` and skipped, so
  a CPU-only registry yields zero devices — and `index` is the *registry*
  position, not a running device count, so the first real device is index 1 with
  a gap at 0. `TrainingMemoryEstimate::fits_in` then sums **device VRAM only**:
  a machine with 512 GB of RAM and no GPU fits nothing, which is correct and is
  one field away from being wrong.

  Units are the other trap: ai-hwaccel answers training memory in **x1000
  fixed-point** integers, so storing them raw makes a 14 GB model read 14000 —
  and every ordering assertion still passes, because the scale is uniform.

  `python_tool` is an adapter over `src/sandbox/python.cyr`, which M7 already
  ported whole. ⚠ **Seven of its ten oracle tests never call
  `PythonTool::execute`** — they re-implement the result ladder inline against
  serde_json and assert on that copy, so upstream they would pass against a
  completely broken `execute`, which has no end-to-end test at all. The ladder
  is split into `agnosai_python_tool_output_of` so those assertions run against
  the real code, and an end-to-end test against a live `python3` is added.
  Reproduced rather than fixed: a non-zero exit **shadows** the structured error
  the shipped bridge actually sends, `success` defaults to true even when it is
  not a boolean, an absent `result` means the whole value but a present JSON
  null does not, non-JSON stdout is a **success**, and the sandbox error prefix
  **doubles** (`"python sandbox error: sandbox error: …"`).

  Two stale exclusions retired with this work: `src/tools/mod.cyr`'s "deferred
  with their features … WASM as a format is an explicit cyrius non-goal", and
  the matching claim in `src/core/resource.cyr` and `src/llm/router.cyr`.

- **M10 `definitions` is COMPLETE — all six modules, all 1,460 oracle lines.**
  `versioning`, `assembler`, `k8s_crd`, `loader`, the eighteen built-in presets
  and `packaging`: **560 assertions** across six suites, all 43 of the oracle's
  tests for the group plus a large margin past them.

  Both of the group's long-standing blockers turned out to be already closed.
  YAML came from bayan's parser, and ZIP needed **one line** — `"sankoch"` in
  `cyrius.cyml`'s `[deps].stdlib` — rather than the "~250 line upstream ask to
  sankoch" the roadmap had predicted; `lib/sankoch.cyr` already shipped 26
  `zip_*` fns.

  **`GET /api/v1/presets` answers eighteen presets instead of `[]`**, and the
  handler moved from `server/routes/tools.cyr` to a new
  `server/routes/definitions.cyr`, which is where the oracle keeps it.

  ⚠ **The old `[]` was not a stub, it was a misread.** The oracle's handler is
  cfg-gated on the `definitions` feature and `default = []` leaves it off, so
  the *default cargo build* really does answer `[]` — and its own test asserts
  that. But this port has no cargo features and ships the whole crate, so the
  populated arm is the true one. `tests/server_router.tcyr`'s assertion was
  inverted along with the handler. Reading a feature-gated oracle test as the
  parity target is how a route stays empty for nine milestones.

  Behaviours pinned that no oracle test reaches:

  - **JSON and YAML failures use DIFFERENT error variants.** `load_from_json`
    raises `Serialization`, `load_from_yaml` raises `InvalidDefinition` — the
    oracle's two `map_err` arms — and its tests only check `is_err()`.
    Collapsing them into one would pass everything upstream.
  - **The extension comes from the file NAME, not the path.** `/tmp/run.d/readme`
    has a dot in a *directory* component; a last-dot-in-the-path scan calls its
    extension `d/readme`, skips the file, and looks correct until someone stores
    definitions under a dotted directory. A dotfile (`.json`) has no extension
    at all, and `.hidden.json` does.
  - **A missing directory is an error, not an empty result.** `dir_list` returns
    an empty vec for a directory it cannot open, so without an explicit `is_dir`
    guard `load_all_from_dir("/no-such-dir")` is indistinguishable from loading
    an empty one.
  - **A preset is all-or-nothing.** `PresetSpec` has no `Option` and no
    `#[serde(default)]`, so one malformed agent rejects the whole document —
    the opposite of `agnosai_agent_from_value` (skips a bad `tools` entry) and
    of `k8s_crd` (skips a bad agent). Copying either would silently truncate a
    team.
  - **`.json` only for presets**, where the definition walk also takes `.yaml`
    and `.yml`; and `load_preset_from_file` checks no extension at all, so JSON
    in a `.yaml` file loads through the direct entry and is invisible to the
    directory walk.
  - **The preset ORDER is domain by domain, lean → standard → large** — not the
    alphabetical order a glob-driven generator produces. `builtin_presets()`
    returns a `Vec`, so position is observable, and no oracle assertion looks at
    it. Every index is asserted.

  **`agnosai_str_eq_ci` / `_contains_ci` / `_contains_ci_cstr` moved to a new
  `src/strcase.cyr`** — extracted at the third caller, which is when CLAUDE.md
  says to (`server/prompt_guard`, `fleet/cost_planning`,
  `definitions/assembler`). No oracle counterpart; Rust gets these from
  `eq_ignore_ascii_case`. Nothing there allocates, which is the point — every
  caller is inside a per-candidate loop. 41 assertions.

  **`src/definitions/presets_data.cyr` is generated and committed.** The oracle
  embeds the eighteen documents with `include_str!`; Cyrius `include` is textual
  and takes a path to *source*, so `./scripts/gen-presets.sh` turns
  `src/presets/*.json` into source. `scripts/check-clean.sh` now runs the
  generator's `--check`, so an edited preset with a stale embed fails the
  cleanliness gate instead of shipping.

  ⚠ **`cyrius fmt` reindents inside a multi-line string literal and the spaces
  land in the string.** A trailing backslash continues a literal and keeps the
  newline; fmt then applies the statement's indentation to the continuation
  line. It silently reindented a YAML fixture in
  `tests/definitions_loader.tcyr` — a nesting change — and turned a passing
  suite red on a file nobody had edited except by formatting it. Filed as
  `cyrius/docs/development/issues/2026-08-09-cyrius-fmt-reindents-inside-multi-line-string-literals.md`.
  Two workarounds are in the tree until it is fixed: every long fixture is
  assembled from short literals rather than continued, and the presets generator
  pipes its own output through `cyrius fmt` (breaking lines only at JSON token
  boundaries) so the two `--check` gates stop contradicting each other.

  ⚠ **`builtin_presets`'s `filter_map(.ok())` is reproduced, so a document that
  fails to parse is DROPPED and the array comes back short** — 200 OK, no log.
  That is unobservable against the real embed, where all eighteen parse, and a
  mutation swapping "skip the failure" for "stop at the failure" survived every
  assertion. `_agnosai_builtin_presets_from(count, json_fp)` exists to give the
  test an accessor with one broken document; the seam is there for that reason
  and the header says so.

- **`definitions/packaging` — `.agpkg` ZIP bundles, on sankoch instead of the
  `zip` crate.** 127 assertions, 14 mutation probes, 14 kills. It is the only
  module in the group that swaps a dependency rather than porting logic, and the
  two libraries disagree in seven places — every one of them recorded in
  [ADR 018](docs/adr/018-sankoch-path-check-on-import.md) and every one stricter
  than the oracle:

  ⚠ **The oracle's 1 MiB zip-bomb guard does not actually bound anything.**
  `file.size()` is attacker-written central-directory metadata and the `zip`
  crate never checks it against the decompressed stream — so an archive
  declaring `uncompressed_size = 10` passes the guard and then inflates
  unbounded into RAM, CRC and all, because the attacker wrote the CRC too. The
  CHANGELOG's own earlier claim of "decompression bomb protection, 1 MiB per
  file" was therefore advisory upstream. sankoch bounds the output at `dst_cap`
  and requires the produced length *and* the CRC to match, so the cap is real
  here.

  ⚠ **An `agent_key` with a `..` component now fails export loudly.** The oracle
  interpolates the key raw into `definitions/<key>.json`, writes it happily, and
  then drops it on the way back in via its own `..` filter — a definition that
  vanishes silently between export and import. sankoch's writer refuses the name.

  Reproduced exactly rather than tidied, none of it covered by an oracle test:
  `MAX_ENTRIES` is `>` so exactly 100 entries is accepted, and the count is
  **unique names** (`archive.len()` is an `IndexMap`), so 101 records under 100
  names still imports; a duplicate name resolves to the **last** record, because
  the map replaces in place; a `..` member is a **substring** test and a
  **silent skip**, so `definitions/a..b.json` is dropped and the import still
  succeeds; an undecodable member is skipped, not an error; `by_name` failing is
  `InvalidDefinition` for the manifest and `Other` for a definition; a decode
  failure is `Io`, not either; and `start_file` and `finish` failures carry two
  **different** messages.

  ⚠ **A duplicate `agent_key` fails export**, because zip 8 rejects a duplicate
  member name and sankoch does not — so the port checks. Without it, export
  succeeds where the oracle errors and the archive imports as two definitions.

  **sankoch's writer never allocates and has no sizing API**, so `export`
  computes an upper bound instead of guessing and retrying. That is only sound
  because DEFLATE degrades to STORE rather than growing a member — and the test
  writes every member STORED into exactly the bound, because checking a bound
  against *compressed* output proves nothing: a bound that dropped the
  per-member header overhead entirely still cleared the deflated archive.

- **The GenAI span call sites are wired** — `llm/hoosh` (inference, CLIENT),
  `tools/native`'s vtable dispatch (tool execution, INTERNAL) and
  `orchestrator/crew_runner` (crew run, INTERNAL). **26 assertions** in
  `tests/telemetry_wiring.tcyr`, three mutation-verified.

  ⚠ **A deliberate divergence from `rust-old`, recorded as
  [ADR 017](docs/adr/017-genai-span-call-sites.md)** and flagged before it was
  made. The oracle defines the four GenAI span helpers and **never calls
  them** — zero call sites outside `genai.rs`'s own doc comment, and the only
  `telemetry::` use in the whole oracle is `main.rs`'s `init_tracing`. That is
  coherent for a *library*, where a downstream Rust consumer instruments its own
  calls; it is not coherent for this port, which is a binary. If `src/` does not
  create spans, nothing ever will: the exporter runs against a permanently empty
  ring, `genai`'s fifteen attributes describe spans nobody constructs, and
  `OTEL_EXPORTER_OTLP_ENDPOINT` becomes a setting that only changes the stderr
  format — which looks like it works.

  The exporter is reached through a **process global** set by `init_tracing`,
  mirroring `tracing::subscriber::set_global_default`; threading a handle from
  `main` down into `hoosh.cyr` would be larger and less faithful. Shutdown
  clears it, so a span created during shutdown cannot enqueue into a stopped
  exporter.

  ⚠ **The first draft of the tool site turned a tool's `0` output into a
  crash.** `agnosai_tool_output_success(0)` dereferences null, and the old code
  passed 0 through harmlessly. Caught by an end-to-end run, not by review; the
  null check now precedes the status read, and a 0 output records as an ERROR
  span. Instrumenting a chokepoint must not change what the chokepoint does.

  Also pinned: a *failing* tool records ERROR, not OK (a backend's error rate is
  what an operator alerts on); a crew span closes on **every** exit including
  the DAG-cycle error return, the same discipline the `crews_active` gauge
  follows; a CANCELLED crew folds to ERROR rather than OK, because OTLP has two
  states where the oracle's `CrewStatus` has three; and with telemetry off —
  the common deployment — every call site still runs and is harmless.

  `tests/telemetry_wiring.tcyr` is the only suite that proves any of this:
  `telemetry_otlp` drives the ring directly and `telemetry_mod` drives the
  formatter directly, and both stay green with every call site deleted.

- **`telemetry/otlp`** — OTLP/HTTP+JSON span export: encoder, ring and
  background exporter. **115 assertions**, twelve mutation-verified.
  **No oracle module**: `rust-old` gets OTLP from
  `hoosh::telemetry::init_otel`, an OpenTelemetry SDK behind a Rust crate, and
  there is no Cyrius OTel SDK. The shape follows hoosh's own `src/lib/otlp.cyr`
  — **the one place ADR 003's remote-HTTP seam does not apply**, because export
  is in-process and there is nothing to call hoosh *for*. Copying its encoder is
  not linking hoosh.

  Encoder, ring and exporter. The encoder is split from everything else so the
  wire format is testable byte-for-byte without a collector — which matters
  because **a collector accepts or silently drops a batch, with no local symptom
  either way**. So the byte layout is the parity surface, asserted literally
  rather than by shape.

  The two rules of the protobuf JSON mapping that bite, both silent failures:

  - **64-bit integers are STRINGS** — `"intValue":"42"`, and every
    `*TimeUnixNano`. IEEE-754 doubles cannot hold the int64 range, so a bare
    number is valid JSON and invalid OTLP. `kind` and `status.code` are
    genuinely bare numbers (enums, not int64), and that distinction is pinned
    too.
  - **Ids are fixed-width lowercase hex** — 32 for a trace id, 16 for a span
    id, zero-padded. The collector parses by length.

  ⚠ **hoosh's `_otlp_path` hardcodes offset 7** to skip `http://`. On an
  `https://` URL that lands on the second `/` of `//` and answers `/` — a POST
  to the collector root, which 404s. hoosh never hits it because that path only
  ever sees `http://`; this port takes the offset from the scheme, and the
  mutation reproducing hoosh's shape fails two assertions.

  **The ring keeps two arenas.** Every span fragment is a fresh allocation and
  the default allocator never frees — ten spans a second is ~14 MB an hour that
  never comes back, which hoosh accepts and this port's own "thread the `_a`
  variants" principle does not. Fragments live in an arena written only under
  the ring lock and reset by `drain`; the batch document lives in an arena
  private to the draining thread and reset at the top of each drain, which makes
  the lifetime rule one sentence — *a document is valid until the next drain*,
  exactly the POST window.

  ⚠ **Overflow is counted.** hoosh's ring overwrites the oldest span and counts
  nothing, so loss is invisible. This one keeps the same drop-oldest policy (a
  full ring means the exporter is behind, and the newest spans are the ones
  being looked at) but reports the count, per the port's no-silent-truncation
  rule.

  **Identity is the caller's, never sakshi's** — the decision this bite owed.
  sakshi's trace id is a process global, so under `run_pooled` two concurrent
  requests share one and the traces interleave into nonsense. Rather than paper
  over it, the export path never reads sakshi's trace context: `enqueue` takes
  an explicit context and correlation is the caller's job. Reentrant by
  construction, no upstream change, honest about where the responsibility sits.
  A real OTel library would supply the thread-local; see the roadmap note.

  ⚠ **The exporter's sleep is sliced, and that was a measured bug, not a
  precaution.** One `sleep_ms(interval)` means `stop` goes unnoticed for up to a
  full second — and because `syscall(60, ..)` exits one *thread*, a detached
  exporter still sleeping holds the whole process open. `tests/telemetry_mod.tcyr`
  took **1004 ms**; sliced at 25 ms it takes **26 ms**, and a SIGTERM shutdown
  loses its one-second tail. Found because a mutation of `shutdown` hung instead
  of failing.

  Two smaller deliberate calls: the POST goes through `sandhi_http_post` for both
  schemes rather than hoosh's raw socket for `http://` (hoosh needs that because
  its exporter thread owns no sigil crypto bank; agnosai does not), and the SSRF
  guard is **deliberately not applied** — the endpoint is operator configuration
  and the standard deployment is a `localhost` sidecar, which the guard blocks by
  design.

  Also pinned: absent attributes are **omitted, not null** (OTLP has no null
  attribute value and a collector reading one drops the span), including the
  comma placement that omission has to get right when the *first* possible
  attribute is the absent one; `SpanKind` CLIENT for inference and INTERNAL for
  local work, because a backend's service-dependency graph is built from
  CLIENT/SERVER pairs; and the all-zero trace id, which is what
  `sakshi_trace_id_hi`/`_lo` answer before anything calls `sakshi_trace_set_128`
  and which W3C declares invalid.

- **`telemetry/genai`** — OpenTelemetry GenAI semantic-convention span helpers
  (v1.37+): the 15 attribute constants, `inference_span`, `tool_span`,
  `crew_span` and `record_usage`. **64 assertions**, all 7 oracle tests plus 57
  past them, five mutation-verified. `telemetry/` is now **complete at source
  level** — both oracle files ported.

  **`tracing::Span` becomes a held attribute record.** The oracle returns a
  handle whose attributes a subscriber reads at close and which `record_usage`
  writes into later; sakshi's spans are a fixed-depth stack of name + timing
  with no attribute channel. So the two halves are split — attributes live in a
  record this module owns (what the OTLP exporter will encode), scope is
  sakshi's stack, entered explicitly.

  ⚠ **Creating a span does not enter it.** `tracing::info_span!` builds; entering
  is a separate `.entered()`. The oracle's doc says "the span will be active
  until dropped" but its own example never enters, so the port follows the code.
  Mutation-verified against a constructor that pushes.

  Four of the oracle's seven tests are **vacuous** —
  `assert!(span.is_disabled() || !span.is_disabled())` is a tautology, and three
  more are `let _ = span; // Verify creation doesn't panic`. The remaining three
  check only the *shape* of the constants. So the constants are exposed as the
  key for real accessors (`span_attr_str` / `span_attr_int`) rather than left
  decorative, and what is pinned past the oracle is:

  - **`crew_span` sets no `gen_ai.operation.name`** while the other two do, so a
    backend grouping by operation sees crew runs as unclassified. The oracle
    omits it; filling it in would invent a wire value.
  - **Unset is distinguishable from zero.** The three `tracing::field::Empty`
    fields read back unset, not 0 — otherwise "no usage recorded" and "recorded
    0 tokens" would be the same span.
  - A **declared-but-Empty** field and an **undeclared** one both read absent,
    because the wire carries neither.
  - The two prefix families **partition** the set — the oracle checks each
    separately, so an attribute in both lists passes both its tests.
  - Every key is asserted by **exact spelling**; `starts_with("gen_ai.")` passes
    for a typo'd suffix, and these are names an OTLP backend matches literally.
  - `agnosai.crew.task_count` is spelled **inline** in the oracle's `crew_span!`
    rather than in `attrs`, so no oracle test covers it at all.

- **`telemetry/mod`** — the OTLP configuration surface and, for the first time,
  **the oracle's JSON log format**. `DEFAULT_SERVICE_NAME`, `service_name`,
  `otlp_endpoint_from_env`, `TracingGuard`, `init_tracing`, plus the formatter
  behind it. **84 assertions**, all 4 oracle tests plus 80 past them, seven
  mutation-verified. `./build/agnosai` now emits:

  ```
  {"timestamp":"2026-08-09T06:55:17.625833Z","level":"INFO","fields":{"message":"AgnosAI server starting"},"target":"agnosai"}
  ```

  ⚠ **The "sakshi has no JSON output mode" divergence was false and is
  retired.** `src/main.cyr` carried it as stated divergence #3 and `roadmap.md`
  M9 planned an upstream filing for it. Neither survived reading the library:
  **`sakshi_set_emit_hook` (`lib/sakshi.cyr:1038`) routes every event through a
  caller-supplied formatter**, and its own doc comment names this exact use.
  The formatter belonged here all along; nothing was filed for it.

  All four oracle tests are **vacuous** — one asserts a constant against its own
  literal, the other three call something and discard the result. So the parity
  surface tested here is the **byte layout of the line**, because a formatter
  emitting valid-but-different JSON would pass every oracle test and break every
  log shipper. Pinned: `tracing_subscriber`'s exact key order; RFC 3339 with
  zero-padded microseconds across leap years, century leap years and second
  rollover; escaping of quote, backslash, newline, tab and control bytes as
  lowercase `\u00xx`; raw UTF-8 passed through; embedded NULs escaped rather
  than terminating the message; and truncation that cannot lose the JSON tail.

  Three things the hook deliberately does **not** do, each stated at its site:
  it ignores the hook's `ts` (monotonic) and reads `clock_epoch_ns()` instead,
  because the oracle's timestamp is wall clock; it **drops span enter/exit
  events**, because `fmt::layer().json()` emits none without `with_span_events`;
  and it allocates nothing — `iso8601()` and `epoch_to_date()` both allocate,
  and this runs once per log line on a no-free bump allocator.

  ⚠ **`RUST_LOG` means different things in the oracle's two init paths**, and
  both are reproduced. `main.rs`'s non-otel branch is
  `from_default_env().add_directive("agnosai=info")` — the added directive wins,
  so the level is **pinned at INFO** and `RUST_LOG` cannot change it.
  `init_tracing`'s is `try_from_default_env().unwrap_or_else(…)` — a set
  `RUST_LOG` **replaces** the default. `main` runs the otel-enabled path because
  it is the superset; that choice, and its one visible consequence, is stated in
  `src/main.cyr`'s header.

  ⚠ **stderr is JSON only when OTLP is OFF.** The oracle's OTLP branch builds
  `fmt::layer().with_writer(stderr)` — the *text* formatter — and only the
  non-OTLP branch calls `.json()`. Reproduced rather than smoothed over: an
  operator whose shipper parses JSON needs to know that enabling the collector
  breaks it.

  ⚠ `EnvFilter` reduces to sakshi's single process-wide level. A bare level and
  `agnosai=<level>` are honoured; **a multi-target `RUST_LOG` is refused
  outright, not half-applied** — applying one directive globally would silently
  raise verbosity for a target the operator had turned down.

- **`fleet/` is COMPLETE** — `topology` was the last of the oracle's twelve
  modules. All 4,443 oracle lines are ported, with **721 assertions** across
  eleven suites covering all **140** oracle test fns (137 `#[test]` plus
  `discovery`'s 3 `#[tokio::test]`).

- **`fleet/topology`** — NVLink/XGMI-aware placement scoring. `InterconnectType`
  / `NodeTopology` / `DeviceLink`, `topology_score` and
  `supports_tensor_parallel`. **39 assertions**, all 6 oracle tests plus 33 past
  them, six mutation-verified.

  Two of the oracle's own defects are reproduced rather than quietly fixed:

  - **`topology_score` is not bounded by 1.0**, whatever its doc comment says.
    Links are never validated against the inventory's device indices and never
    deduplicated, so two GPUs — one pair — with three high-bandwidth links
    score **3.0**. Every oracle test happens to use a consistent link set, so
    none of them can see it. Clamping would be a silent divergence; a caller
    ranking nodes by this number needs to know it can exceed 1.
  - **`supports_tensor_parallel` ignores which devices a link connects.** It
    counts high-bandwidth links against `device_count - 1`, the ring minimum,
    so three links all between devices 0 and 1 "support" a four-way ring.

  Also pinned: the 50 GB/s threshold is inclusive (`>=`), so exactly 50 counts
  and 49.99 does not; `gpu_count <= 1` means a **CPU-only** node scores 1.0
  rather than being penalised, and that same guard is what keeps
  `device_count - 1` from going negative; CPU devices are excluded from the pair
  count, so listing a node's cores as devices must not dilute its score; and
  `interconnect` never decides anything — a 600 GB/s PCIe link counts while a
  1 GB/s NVLink does not, which no oracle test can distinguish because all of
  them use 600 GB/s NVLink.

  ⚠ The `total_pairs == 0` guard is **unreachable** — it is reached only when
  `gpu_count >= 2`, where `n(n-1)/2 >= 1`. Kept for oracle shape and recorded
  in `roadmap.md` section E.

- **`fleet/federation`** — multi-cluster federation: coordinator election,
  cluster discovery and per-cluster health. `FederationRole` / `ClusterStatus` /
  `ClusterInfo` / `ElectionState` / `FederationConfig` / `FederationManager`:
  heartbeat, check_liveness, start_election, declare_coordinator,
  elect_by_lowest_id, coordinator, is_coordinator, role, term, clusters,
  online_clusters, cluster_count, evict_offline. **119 assertions**, all 19
  oracle tests plus 100 past them, nine mutation-verified.

  - **`check_liveness` compares `elapsed > timeout`; `NodeRegistry`'s sweep
    compares `>=`.** The two sweeps look alike and are not, so porting one from
    the other introduces an off-by-one at the boundary. For the same reason the
    comparison runs in **nanoseconds** — truncating elapsed to whole
    milliseconds first would delay every demotion by up to 1 ms and turn a
    strict `>` into an accidental `>=`.
  - **`declare_coordinator` accepts an equal OR future term.** The guard
    refuses only a *stale* one, so a peer declaring at a higher term advances
    this cluster's term with no election running here. Raft-inspired, not Raft:
    no vote, no log, no quorum. The oracle tests stale and current, never
    future.
  - **A heartbeat does not reset an existing cluster's role.** `or_insert_with`
    seeds Follower and the four assignments after it do not touch `role`, so a
    coordinator that beats stays Coordinator — re-seeding would silently demote
    the leader on its next beat.
  - **`elect_by_lowest_id` excludes Suspect and Offline peers and cannot
    fail.** Self is always a candidate, so the oracle's `None` arm is
    unreachable and a lone cluster elects itself while reporting zero known
    clusters. Ids order by **byte** — `"Zeta"` beats `"alpha"`.
  - **`start_election` clears a good coordinator**, abandoning a leader even if
    the election never completes.
  - **`evict_offline` needs BOTH Offline and age**, and measures age from the
    last heartbeat rather than from when the cluster went Offline — so the
    offline timeout is already spent inside the TTL, and flipping an ancient
    Suspect cluster to Offline evicts it on the very next call.

  The oracle sorts the candidate list, dedups it and takes `first()`; the port
  takes the **minimum** directly. Observably identical — `dedup` cannot change a
  first element and the sorted list is discarded — and it allocates nothing on
  the no-free global bump.

  `ClusterInfo`'s fields are all `pub` upstream and the oracle's own tests write
  `status` and `last_heartbeat_instant` to drive liveness without sleeping.
  Both are ported as setters, so every liveness and eviction assertion here is
  **deterministic** rather than sleep-timed — unlike `fleet/registry`, which
  still sleeps.

  ⚠ Three config fields — `endpoint`, `seeds`, `election_timeout` — are stored
  and **never read by any method**, exactly as upstream. The oracle logs
  `seeds.len()` once at startup and its `election_timeout` doc claims a
  randomization that nothing performs. Carried rather than dropped so a caller
  that owns the election timer has one place to configure it.

  ⚠ The strict `>` is **documented, not pinned**: discriminating `>` from `>=`
  needs elapsed to land exactly on the threshold, and the sweep reads its own
  `clock_now_ns()` after a test sets the instant, so the boundary is
  unreachable from outside. Both directions are asserted with a 1 ms margin and
  the gap is recorded in `roadmap.md` section E.

- **`fleet/coordinator`** — the top of the fleet group: crew fan-out, result
  aggregation and failover. `FleetTask` / `FleetTaskStatus` / `FailoverAction`
  and `FleetCoordinator`: fan_out, task, task_count, task_completed,
  task_failed, tasks_for_node, is_complete, completion_pct,
  pending_reassignment, reassign, state_manager. **81 assertions**, all 17
  oracle tests plus 64 past them.

  Four behaviours the oracle's own tests structurally cannot reach:

  - **`max_retries` allows one fewer retry than it reads.** `task_failed`
    increments the counter *before* testing `count < max_retries`, so the
    default 3 gives Retry on failures 1 and 2 and Exhausted on failure 3 —
    **two** retries. The oracle pins Retry at one end and Exhausted at the
    other but never crosses a boundary, so a `<=` implementation passes every
    oracle test. Mutation-verified: `<` → `<=` fails seven named assertions,
    and `with_max_retries(1)` exhausts on the very first failure.
  - **`fan_out` provisions every node for the MAX tasks-per-node**, not its own
    count, because `CrewStateManager::create_run` takes a uniform figure. Two
    tasks on node-a and one on node-b leaves *both* recorded as owing 2. The
    oracle states this in a comment and asserts nothing; mutation-verified
    against a min-per-node implementation.
  - **`reassign` revives a terminal task and keeps its retry count.** It is
    unconditional on status, so a Failed task returns to Assigned — and because
    the counter is not reset, the very next failure exhausts it again.
  - **"Complete" is not "succeeded."** An empty coordinator is complete;
    a run with one Completed and one terminally Failed task is complete with
    `completion_pct` at 1/2. `Reassigned` is deliberately **not** terminal — it
    is a task awaiting another node, so it keeps `is_complete` false.

  An unassigned task is stored `Pending` rather than dropped, which is what
  lets a later `reassign` place it; `tasks_for_node` therefore has to skip the
  0 node pointer, and dropping that guard **segfaults** rather than
  miscounting (mutation-verified).

  `plan_sharding` is `#[cfg(feature = "hwaccel")]` upstream and is **ported
  anyway** — the full-port mandate covers feature-gated code and
  `[deps.ai-hwaccel]` is already vendored. It stays a one-line delegation to
  `reg_plan_sharding`, so all three oracle `hwaccel_tests` port directly on
  ai-hwaccel's own `registry_from_profiles`. Because a one-line delegation can
  only break by dropping or transposing an argument — and the oracle's three
  tests each use a *different* registry, so a hardcoded quant would pass all
  three — one assertion holds the registry and model fixed and varies only the
  quantization.

  ⚠ `_agnosai_fc_evict_completed` reproduces the oracle's shape exactly: it
  checks the cap *before* inserting and removes **all** terminal tasks rather
  than the oldest, so a coordinator holding 10,000 live tasks evicts nothing
  and grows past `MAX_RETAINED_TASKS`. A retention floor, not a ceiling — the
  same shape `CrewStateManager` already carries.

- **`fleet/state`** — distributed crew state with barrier sync and checkpoints
  (backfilled: the module shipped in `15758f0` without a CHANGELOG entry).
  `DistributedCrewState` / `NodeProgress` / `CrewStateManager`: create_run, get,
  report_progress, reach_barrier, force_barrier, remove_node, checkpoint,
  active_runs, overall_progress. **95 assertions**, all 17 oracle tests plus 78
  past them.

  Two Rust enums carry payloads and Cyrius has no sum types, so the encoding is
  where the risk lives:

  - **`CrewPhase` is a tag plus a payload `Str`**, and equality must compare
    both — `WaitingBarrier("a")` is not `WaitingBarrier("b")`, and `remove_node`
    depends on exactly that when deciding whether the phase it clears is the
    barrier it just satisfied. A tag-only comparison passes every oracle test.
  - **`BarrierResult` is one i64**: a count ≥ 0 is `Waiting(n)`, and three
    negative sentinels carry the unit variants. `reach_barrier` runs once per
    node per barrier, so a returned struct would charge the no-free global bump
    on every call. `Waiting(0)` is unrepresentable and cannot arise — the oracle
    answers `AllReached` whenever `reached >= total`. The hazard this creates is
    that **0 means "unknown run", not 0.0 progress**, and it is pinned.

  Also past the oracle: an emptied participant set satisfies **every** pending
  barrier (the empty set is a subset of anything, reachable through
  `remove_node`); `reach_barrier` does not clear the arrival set, so a second
  pass over one barrier name answers `AllReached` immediately; `force_barrier`
  is unconditional and revives a Completed run to Running; and
  `overall_progress` answers 1.0 for a run with no tasks, not 0.0.

  ⚠ `is_checkpointing` is **observably always false** — `checkpoint()` sets it,
  pushes, and clears it before returning, and every oracle method takes
  `&mut self`. The field and both writes are ported anyway: the oracle's own
  comment says it exists so barrier operations can be queued against it, which
  is a contract for a future concurrent caller rather than dead code. Recorded
  in `roadmap.md` section E.

- **`fleet/` exists** — `src/fleet/mod.cyr` (the group hub) and
  `src/fleet/cost_planning.cyr`, the first of the oracle's eleven `fleet`
  submodules. GPU pricing tables, crew cost estimation and budget-aware model
  selection: `agnosai_gpu_pricing_*`, `agnosai_estimate_crew_cost`,
  `agnosai_select_cheapest_model`, `agnosai_cost_tier_*`.

  `tests/fleet_cost_planning.tcyr` carries **48 assertions** — all ten oracle
  `#[test]` fns plus 38 the Rust tests never reach: ASCII case folding (drop it
  and all ten oracle tests still pass, since every one passes a lowercase name),
  the classification order that makes `gpt-4` win over `gpt-3.5`, the full tier
  mapping, the empty-identifier guard, a byte-exact `Display` (the oracle
  asserts only two `contains`), and the `llama-7b`/`mistral-7b` tie **resolved**
  rather than merely accepted — both classify open-small, so their costs are
  bit-identical and the sort decides.

- **`fleet/environment`** — container/VM detection and cgroup resource limits.
  **62 assertions**, all 8 oracle tests plus 54 past them.

  ⚠ **Two of the oracle's eight assert essentially nothing** —
  `detect_returns_valid_variant` checks only that the answer is one of five,
  and `resource_limits_runs_without_panic` asserts nothing at all. Both measure
  whatever machine the suite runs on, because the oracle opens `/proc/1/cgroup`
  and decides in one function. Applying standing rule 8, every decision here is
  split from its file read, so the pure halves take their input as a parameter
  and can be driven with inputs a real machine never produces. Three
  mutation-verified: testing `kubepods` after `docker` (a real k8s cgroup names
  both, so reversing misreports every node as a bare container), dropping the
  `1<<62` v1-memory sentinel (unlimited would read as a ~9 exabyte cap), and
  skipping digit validation (`str_to_int` answers 0 for garbage, so an
  unreadable file would report a **0-byte** memory limit).

- **`fleet/relay`** — inter-node messaging, ordered and deduplicated.
  **58 assertions**, all 9 oracle tests plus 49 past them.

  **A genuine wrapper over majra — but only because four upstream defects were
  fixed first.** The port plan predicted a near-1:1 mapping and the *names*
  matched; the semantics did not. Wrapping majra 2.5.3 would have shipped a
  `relay_receive` that was not reentrant (file-scope globals *and* no lock,
  against agnosai's 100-worker pool), a discarded `is_broadcast`, no
  sequence-gap detection, and an undocumented replay window. All four are fixed
  in **majra 2.6.0**; this module delegates and does not reimplement dedup,
  sequencing or fan-out.

  Two divergences remain, documented rather than hidden and owed to majra:
  **channel capacity is ignored** (majra hardcodes 256; the wrapper records
  what was asked so it is visible), and **the message timestamp is monotonic,
  not wall clock** — the oracle stamps `Utc::now()`, so a serialised message
  would carry a meaningless number across processes. Nothing serialises one
  today. Both asserted as they *behave*, so neither reads as accidental.

  Also pinned: the payload is carried **by reference**, not copied — a caller
  mutating it after sending changes what every receiver sees.

- **`fleet/discovery`** — pluggable node discovery. **29 assertions**, all 7
  oracle tests plus 22 past them. The `DiscoveryBackend` trait becomes the same
  function-pointer vtable `src/tools/native.cyr` uses for `dyn NativeTool`;
  dropping `async` costs nothing because both shipped backends are synchronous
  in fact. Mutation-verified: the oracle's `self.nodes.clone()` means a caller
  that pushes to the result must not affect the backend — returning the stored
  vec passes every oracle test, because none of them mutates the result.

  ⚠ `DnsDiscovery` returning empty is **the oracle's own stub**, not a port gap
  — `rust-old` says so in its doc comment, and `lib/net.cyr` has no SRV
  resolver either (verified, not assumed).

- **`fleet/placement`** — the five scheduling policies (GpuAffinity, Balanced,
  Locality, Cost, Manual) with `PlacementRequest` builders, `place` and
  `rank_nodes`. **58 assertions**, all 12 oracle tests plus 46 past them.

  Two behaviours the oracle's own tests structurally cannot reach:
  - **The sort must be STABLE.** Rust's `sort_by` is, so tied scores keep input
    order and `place()` returns the earliest — and ties are the common case
    (equal VRAM, equal capability fraction, equal resource total). `vec_sort_by`
    is introsort, stable only below 18 elements. The comparator falls back to
    the node's original index, making the order total and reproducing
    stable-descending at any size.
  - **`Balanced`'s index is PRE-filter.** `enumerate()` runs before `filter()`,
    so a disqualified node still consumes its position; filtering first would
    silently re-rank everything behind an offline node.

  ⚠ **The first stability test was worthless and mutation caught it.** 40
  all-tied nodes proved nothing — `vec_sort_by` opens with an already-ordered
  scan, so an all-equal input is already final and the sort never permutes; the
  mutant survived. Rewritten with two 20-element tie groups in an order that
  *forces* permutation, the mutant dies on two named assertions.

  Also pinned: a hardware requirement *replaces* the legacy GPU checks rather
  than adding to them (reads like a bug, is the documented precedence);
  `GpuAffinity` disqualifies a CPU node even when `required_gpu` is false; and
  `Manual` with no preferred node places nowhere rather than falling back.

- **`fleet/gpu`** — `ComputeScheduler` / `ComputeAllocation` and the legacy
  `GpuDevice` view: add_device, add_gpu, allocate, release, best_device,
  devices_of_type, total/available memory with an optional accelerator filter.
  **65 assertions**, all 15 oracle tests plus 50 past them.

  - **`max_by_key` returns the LAST maximum**, and both `allocate` and
    `best_device` pick that way — so with two devices holding identical free
    memory, which wins is decided by that rule. The oracle's fixtures are always
    24 GB + 80 GB, so no oracle test ever ties. Mutation-verified: turning the
    comparison from `>=` to `>` fails three named assertions.
  - **Allocating twice for one task id LEAKS the first allocation.**
    `allocations` is keyed by task id and `allocate` ends with an insert, which
    replaces; the first allocation's memory stays charged with no record, so
    `release` can never return it. A real oracle defect, reproduced deliberately
    and asserted (10 GB charged, one record, 5 GB returned).
  - **`AGNOSAI_ACCEL_ANY` is -1, not 0**, because 0 is `AGNOSAI_ACCEL_CPU` — the
    port's usual "0 means None" would silently mean "CPU only".
  - Cyrius has no type aliases, so the oracle's `GpuScheduler` / `GpuAllocation`
    / `vram_mb()` / `total_vram_mb` compat surface becomes delegating fns rather
    than being collapsed away, which would be a silent API narrowing.

  ⚠ The two `saturating_sub` guards are **unreachable** and kept for oracle
  shape — mutation-verified (deleting one leaves all 65 green), and recorded in
  `roadmap.md` section E rather than counted as tested.

- **`fleet/registry`** — the node vocabulary `placement`, `gpu`, `state` and
  `coordinator` all speak, so it lands before them. `NodeInfo` / `NodeStatus` /
  `NodeRegistry`: register, heartbeat, unregister, get, list, list_online,
  update_statuses, count, count_online, find_by_capability.

  `tests/fleet_registry.tcyr` carries **67 assertions** — all 20 oracle
  `#[test]` fns plus 47 the Rust tests never reach:

  - **The `update_statuses` arm order is observable.** The oracle sleeps past
    *both* thresholds, so its own test cannot tell whether Offline is checked
    first. It must be: the TTLs overlap by construction (90 s ≥ 30 s), so a
    Suspect-first implementation pins a long-dead node at Suspect forever.
  - **The sweep only ever demotes** — a second sweep must not revive an Offline
    node; only a heartbeat restores Online.
  - **A `Draining` node is not exempt** from going Offline. The oracle's loop has
    no status guard, and adding one is the obvious "improvement" that would be a
    divergence.
  - **`gpu_count` saturates at `u32::MAX`**, reproducing
    `u32::try_from(n).unwrap_or(u32::MAX)`. A truncating cast turns 2³² into 0
    and silently marks a huge node GPU-less.
  - **A capability listed twice yields one hit** — the oracle's `.any()`
    short-circuits, and a naive loop would double-count and inflate fan-out.
  - **`Suspect` is not `Online`** — it reads as a soft state and treating it as
    live is the natural mistake.

  Two clocks are carried deliberately, as the oracle does: `clock_epoch_secs()`
  for the serialised `last_heartbeat`, and `clock_now_ns()` for the
  `#[serde(skip)]` instants that are the **only** thing liveness measures. An
  NTP step must never resurrect an offline node or evict a healthy fleet.

  ⚠ Not mutex-guarded, matching the oracle (whose `&mut self` lets the borrow
  checker serialise). Cyrius has no borrow checker, so a caller sharing one
  registry across `run_pooled` workers must add the lock — exactly what
  `src/tools/registry.cyr` had to do. Nothing in `src/` shares one today.

  Three notes worth keeping:
  - `_agnosai_contains_ci` walks the haystack in place rather than lowercasing
    into a buffer. `lib/string.cyr`'s `str_lower_cstr` allocates per call inside
    a per-candidate loop, and the in-place scan copies nothing.
  - `AgnosaiCostTier` is deliberately **not** `AgnosaiModelTier` —
    `src/llm/router.cyr:24` already owns that name and the `AGNOSAI_TIER_`
    member prefix. Cyrius is **silent** on a duplicate enum; only
    `scripts/check-symbols.sh` caught it.
  - `agnosai_gpu_pricing_default` builds 1.20 / 0.35 / 0.80 by division rather
    than as literals, so the bit patterns match what Rust's literal parse
    produces.

### Removed

- **`probe_key_tmp.pem` — a live RSA private key committed at the repo root.**
  1,704 bytes, tracked, committed in `bb76e67 "errors and jwt work"`, and
  referenced by **nothing** in the tree.

  Verified unneeded three ways before removal: it is not the oracle's fixture
  (sha256 `36c3a7e2…` vs `a5cdfea6…`), its public half does not match the frozen
  vectors agnosai verifies against (`…AQEAlv/hFeMqWBO6…` vs
  `…AQEA5Wu/jjUwgB2e1/Bn…`), and both auth suites pass without it — **133 + 9
  assertions, 0 failures**.

  ⚠ **Deleting the file does not remove the key** — it stays reachable from
  `bb76e67`. **Maintainer decision: no history rewrite; accepted as is.** The key
  was generated locally for a probe and was never a credential for anything.
  Recorded so it is not re-raised as a finding later.

  agnosai never signs — it only verifies — and the one keypair any test needs is
  baked into `tests/server_auth_vectors.cyr` as frozen RS256 vectors precisely so
  that no key file has to exist. `.gitignore` now carries `*.pem` / `*.key` with
  that reasoning, since a PEM in this tree is always debris.

### Performance

- **`inference_queue_enqueue` 1,269 ns → 1,206 ns (−5.0%)** from deleting the
  redundant enqueue mutex (see **Changed**). That is the uncontended cost of one
  `mutex_lock`/`mutex_unlock` pair on this path — modest, and the honest figure:
  the lock was removed because its justification was gone, not because it was
  expensive. The dequeue rows are unmoved (88 → 91 ns at 2k, 89 → 88 ns at 16k),
  which is what should happen, since only `enqueue` ever took it.

  ⚠ **One row read +50.3% in that sweep and it is NOISE — recorded so it is not
  chased later.** `prompt_scan_clean_500b` printed 95,555 ns against a
  61,736–63,578 ns band across the five prior sweeps. Its three siblings
  (`clean_67b`, `clean_4k`, `suspicious_500b`) did not move, and nothing in this
  change touches `prompt_guard`. Re-measured three times immediately after:
  **62.65 / 62.85 / 62.22 µs**. A single row jumping with no sibling movement is
  the signature of a scheduling artifact, not a regression — the CSV keeps the
  outlier, this note explains it.

- **`inference_queue` background drain is no longer quadratic — the majra 2.6.2
  fix is confirmed in `bench-history.csv`.** 2026-08-12 is the first committed
  sweep carrying it, and the two rows converged as `benches/llm.bcyr` predicted:

  | depth | majra 2.6.1 | majra 2.6.2 | |
  |---|---|---|---|
  | 2,000 | 1,931 ns | **88 ns** | −95.4% |
  | 16,000 | 15,646 ns | **89 ns** | −99.4% |
  | slope across the 8× depth range | 8.1× | **1.01×** | flat |

  `pq_dequeue` popped with `vec_remove(tier, 0)`, shifting every survivor, so a
  full drain was **O(n²)**; it now keeps a read index per tier. This is the
  design case rather than a pathological one — the queue exists so background
  work is *allowed* to pile up behind interactive work.

  ⚠ **These are the only 2 of 199 rows that moved more than 25%**; the other 197
  stayed inside ±12% host noise, which is what makes the pair a signal rather
  than a sweep-wide shift. Measuring at **two** depths is what proved it: the
  absolutes move with run conditions (the same 2.6.1 build reads 1.9/15.6 µs in
  a sweep and 4.4/35.3 µs standalone, because a sweep warms the allocator), but
  the slope held at 8.1× vs 8.0×. A single-depth row would have been noise.

  ⚠ **Not comparable to the row above it in the CSV for the timer reason too**:
  from cyrius 6.5.19 `bench_batch_stop` subtracts one measured clock read per
  batch. At these iteration counts that is below the reported integer ns, so the
  series stays continuous — but it is a real change in what the number means.

### Changed

- **The defensive `[deps.sakshi]` pin is GONE, and the `inference_queue` mutex
  with it. Both were workarounds for upstream defects that are now fixed.**

  `[deps.majra]` 2.6.2 → **2.6.3** and `[deps.bote]` 3.3.0 → **3.3.1**.

  **The mutex.** `agnosai_inference_queue_enqueue` held a process-local lock
  across `queue_item_new` + `cpq_enqueue`, purely because majra builds the item
  with `fl_alloc` in the *caller*, outside `cpq_enqueue`'s own mutex, and
  `fl_alloc` was not thread-safe. cyrius 6.5.19 fixes that, so the lock is gone
  and `InferenceQueue` drops from 16 bytes to 8 (`AGN_IQ_MUTEX` deleted).
  ⚠ It was never a complete fix — it serialised agnosai against *agnosai* while
  any other thread calling `fl_alloc` still raced it. A consumer-side lock cannot
  close an allocator-side hazard, which is why re-adding one would not help if
  this ever recurs.

  **The sakshi pin — and the root cause was never where this manifest said.**
  The note claimed the overlaying sibling was bote's own `[deps.sakshi]`. It is
  not. The real chain is four links deep:

  ```
  agnosai -> bote -> [deps.libro] 2.8.4 -> [deps.patra] 1.12.12
          -> [deps.sakshi] 2.4.2
  ```

  ⚠ **`patra` is itself FOLDED INTO the cyrius stdlib** (`lib/patra.cyr` v1.12.12
  in the 6.5.19 snapshot) while carrying a git dep on a sakshi **eight patch
  releases behind** the sakshi that same snapshot ships — and `cyrius deps`
  overlays it, recursing through sibling manifests, on every `cyrius build`.

  bote 3.3.1 now pins sakshi forward at 2.4.10 to absorb that, which is what
  makes the pin removable here. **Verified by measurement, not reasoning**:
  removed, full three-step, then a build — `lib/sakshi.cyr` stays at 2.4.10 and
  `lib/` diffs clean. ⚠ The check that matters is **after a build**; the
  three-step alone was never the failure mode.

  ⚠ **A first attempt at this test was invalid and is recorded so it is not
  repeated.** Deleting the block with a naive string match cut from a *mention of
  `[deps.sakshi]` inside the majra comment*, silently removing `[deps.kavach]`,
  `[deps.ai-hwaccel]` and `[deps.tyche]` as well. The build failed with
  `undefined variable 'ACCEL_CPU'` — which reads like a sakshi-removal
  consequence and is nothing of the kind. Anchor on `^\[deps\.sakshi\]$`.

  ⚠ **agnosai's correctness here now depends on bote's pin**, which is acceptable
  only because the regression is *detected* rather than trusted:
  `scripts/check-clean.sh` diffs `lib/` against the toolchain snapshot and CI
  runs it. The standing instruction to re-derive the chain still holds — and to
  follow it **down**, not one level: the predecessor note was wrong twice for
  exactly that reason. **Sixteen repos in this workspace pin `[deps.sakshi]`,
  spanning 2.3.0 to 2.4.10.**

- **Toolchain pinned to cyrius 6.5.19** (was 6.5.18), which consumes **both**
  upstream defects filed from this tree. Full three-step
  (`deps --no-lock` → `lib sync --full` → `deps --lock`), `lib/` diffed against
  the 6.5.19 snapshot **after the sync and again after a build** — 107 files,
  zero drift. Full gate on the bumped tree: **97 suites, 0 failures.**

  - **`fl_alloc` is thread-safe** (`lib/freelist.cyr`). Filed 2026-08-10 after
    majra's `test_relay_receive_is_reentrant` failed intermittently. The filing
    described **one** race — two threads popping the same block off
    `_fl_heads[cls]`; upstream found **five**, and locked all of them behind a
    process-wide CAS spinlock: `fl_init`'s check-then-set, the pop, the push,
    the arena bump, and an arena refill whose `mmap` left a ~2 µs unlocked
    window that could return a block **running off the end of its mapping**.
    The large (>4096) path still takes no lock; it touches no shared state.

    ⚠ **This makes `src/llm/inference_queue.cyr`'s enqueue mutex redundant.** It
    was added solely because `queue_item_new` builds the item with `fl_alloc` in
    the *caller*, outside `cpq_enqueue`'s own mutex. It never closed the hazard
    — it serialised agnosai against itself while any other thread in the process
    calling `fl_alloc` still raced it, which is why the fix had to be upstream.
    The lock is **left in place pending a deliberate removal** and both the
    module header and the call site now say so; nothing below it needs it
    (`alloc` has had its own spinlock at `lib/alloc.cyr:28` throughout).

  - **The benchmark timer floor is measured, not declared** (`lib/bench.cyr`).
    Filed 2026-08-11 after decomposing two rows as "one clock plus the work" and
    getting the split backwards: at the documented `~120 ns` the clock is 6 % of
    a 2.045 µs row; at the real figure it is 64 %. `bench_clock_overhead_ns()`
    now calibrates one clock read at first use and every reporting path
    subtracts it.

    ⚠ **A corrected constant would still have been wrong**, which the filing did
    not anticipate. One clock read costs ~1,320–1,720 ns here, ~3,550 ns on
    aarch64 Linux, ~15–32 ns on macOS arm64 and ~64–68 ns on macOS x86_64 — a
    **230× spread** across the four release-gate hosts.

    ⚠ **And the cause the filing named is wrong on this host.** It blamed
    cyrius's raw `syscall(228)` versus libc's vDSO. Measured upstream, the vDSO
    path costs the same (2,456 ns vs 2,277 ns paired), because this box's
    `current_clocksource` is **hpet** — the kernel rejected the TSC at boot, and
    HPET has no userspace fast path, so the vDSO falls back to the syscall. The
    cost belongs to the clocksource, not the syscall choice. Corrected in place
    in `benches/fleet.bcyr`, `benches/harness.bcyr` and `benches/learning.bcyr`.

    ⚠ **The floor also moves between reboots** (the TSC-watchdog trip is
    per-boot; this machine has recorded ~400 ns and ~1,700 ns), so cross-run
    comparison of micro rows is only sound within one boot.

  ✅ **`bench-history.csv` is unaffected and the series stays continuous.**
  6.5.19's other half re-sized `bench_run`, which used to wrap a clock pair
  around every iteration and floored 57 of 79 rows in *cyrius's own* history at
  ~2 clock reads. **All ten agnosai `.bcyr` files use
  `bench_batch_start`/`bench_batch_stop` and none calls `bench_run`**, so that
  inflation never entered this tree's numbers. What did change is that
  `bench_batch_stop` now subtracts one clock read **per batch**, which at these
  iteration counts is below the reported integer ns.

  ⚠ **The 6.5.18 snapshot under `~/.cyrius/versions/` was overwritten in place
  with 6.5.19 content**, so `check-clean` failed against it before the bump and
  a 6.5.18-vs-6.5.19 `lib/` diff reads empty. Neither is drift in this tree; the
  gate passes against the 6.5.19 snapshot.

  `[deps.sakshi]` stays pinned at 2.4.10 and still matches the snapshot, so the
  documented flap does not return. Re-verified the sibling that makes that pin
  load-bearing rather than trusting the note: **bote still declares
  `[deps.sakshi]`**, at 2.4.8 in its working tree and 2.4.7 at tag 3.3.0.

- **The cleanliness gate and CI now cover `benches/` and `examples/`.** `scripts/check-clean.sh`
  swept `src/` and `tests/` and never `benches/`, and CI ran `check-clean.sh`,
  the tests and `cyrius coverage` but never `cyrius bench`. So **nothing in the
  pipeline compiled a `.bcyr`**, which is how three of them rotted for three days
  (see Added). `.bcyr` and `examples/*.cyr` now join the fmt loop (207 → 219
  files), the lint loop (111 → 122) and — for examples — the doc loop
  (111 → 112). CI gains **`Examples`**, **`Fuzz harnesses`** and **`Benchmarks`**
  steps, and `check-clean.sh` gains a **`doctest`** pass over every file carrying
  a `# >>>` block.

  ⚠ **Four `cyrius` gates existed and exactly one was in CI.** All five are now:

  | gate | what it found the day it was first run |
  |---|---|
  | `cyrius bench` | 3 of 6 `.bcyr` did not compile; 50 of 79 shapes dead |
  | `cyrius fuzz` | the only harness was a scaffold whose `fuzz_main` ignored its input — passing since 2026-07-28 |
  | `cyrius doctest` | never run; the tree had no doctest, and a note claimed the runner did not exist |
  | `cyrius coverage` | already gated, and clean — 1561/1561 |

  None of them was silent — each exits non-zero. They were never invoked, and two
  of the three were claimed absent without running bare `cyrius`.

  ⚠ **`examples/` was discovered by nothing at all** — not `cyrius tests`, not
  `cyrius bench`, not the `[build].entry`. The first file added to it would have
  rotted the same way, silently, which is why the gate went in alongside it
  rather than after it.

  ⚠ That step is there for the **compile**, not the numbers. CI timings are too
  noisy to gate on and `bench-history.csv` is recorded from a quiet machine —
  gating on a CI benchmark number would produce exactly the flaky red that
  teaches people to ignore a gate.

- **`[deps.kavach]` 3.11.8 → 3.11.9 and `[deps.majra]` 2.6.0 → 2.6.1.** Full
  three-step, with `lib/` diffed against the 6.5.18 snapshot **after the sync and
  again after a build** — zero content drift. `lib/kavach.cyr` reports 3.11.9 and
  `lib/majra.cyr` 2.6.1. Full gate on the bumped tree before any new work: **93
  suites, 0 failures.**

  majra 2.6.1 fixes a concurrent-`relay_receive` allocator race and drops its
  `[deps.sakshi]`; kavach 3.11.9 is the WASM backend `src/sandbox/wasm.cyr` runs
  on ([ADR 019](docs/adr/019-wasm-tools-spawn-wasmtime-directly.md)).

- **The 35 `duplicate fn` warnings on every build were audited rather than
  tolerated. Two of the four collisions are real; two of my own first readings
  were WRONG and are recorded here so they are not re-derived.**

  Cyrius has one flat namespace and last-definition-wins, and the rule that makes
  this matter was **measured**: a caller parsed *before* the redefinition still
  binds to the later body (`early_caller()` returns 22, not 11). So a duplicate is
  never "harmless because our copy comes first".

  ⚠ **What is NOT wrong, contrary to a first reading:**

  - **`err_io` (kavach ∩ sigil) does not diverge.** The claim that kavach's body
    won and gave sigil's callers its `CRYPTO` kind came from comparing the two
    error tables with the prefixes stripped — and **sigil has two unrelated error
    enums**. `err_io` uses the *syscall*-error one (`lib/sigil.cyr:26-33`, which
    switches from `SIGIL_ERR_` to `SYSE_` mid-enum); the `CRYPTO=8` came from the
    *verification*-error one at `:4157`. Against kavach's table the syscall enum is
    **identical on all eight shared kinds**. Confirmed at runtime with both bundles
    linked: `err_io(5, "probe")` → kind 8, errno 5; `err_unknown` → 7.
  - **`_sub_new` (majra ∩ libro) is not miscompiling here.** A probe reading the
    subscriber struct directly shows `sub + 8 == 0` — **majra's** body ran, not
    libro's — and `pubsub_publish` delivers correctly. agnosai is doubly safe
    anyway: `src/orchestrator/pubsub.cyr` calls no majra `pubsub_*`.

  ⚠ **The mistake behind both:** the warning's `file:line` was treated as the
  location of the later definition. It is not usable — `lib/kavach.cyr:11512` and
  `:11588` name a file of **11,321 lines**, so the offsets are into the
  preprocessed stream. Filed to cyrius as
  `2026-08-10-duplicate-fn-warning-file-attribution-is-wrong.md`, with the
  suggestion that it report *both* definitions. **Determine the winner by running
  the symbol, not by reading the warning.**

  What survives as real, both latent rather than live:

  | collision | assessment |
  |---|---|
  | `attestation_result_new` (kavach ∩ sigil) | Two unrelated functions sharing a name — 48 bytes / 7 fields / `alloc` against 16 bytes / 2 fields / `fl_alloc`. Inert only because neither library calls it. Needs a rename regardless; there is no shared implementation to agree on. |
  | `_sub_new` (majra ∩ libro) | Correct here **by accident of include order**, and both directions corrupt: libro winning makes majra's `pubsub_publish` `fncall1` a vec; majra winning makes libro's `stream_subscribe` write 8 bytes past a 16-byte block. `bote` links both and calls `pubsub_publish`, so it should run the probe in its own build rather than inherit this result. |

  Also: `path_exists` (ai-hwaccel ∩ kavach) differs only in `file_exists` vs
  `sys_access(F_OK)` — near-identical, though `access` resolves against the real
  uid. And `SpawnedProcess_pid` is **kavach against itself**, two `struct
  SpawnedProcess` declarations of 24 and 40 bytes whose only shared accessor sits
  at offset 0 in both — benign by luck, and one field reorder from not being.

  The `fl_alloc` filing also closed its own open question: **`alloc` does not
  share the hazard** — `lib/alloc.cyr:28` documents and implements a process-wide
  CAS spinlock. Two allocators side by side in one stdlib with opposite threading
  contracts, and only one of them says so.

- **The `[deps.sakshi]` note named the wrong sibling, and the pin is still
  load-bearing.** It said majra 2.6.0 at 2.4.8 was what forced the defensive pin.
  majra 2.6.1 dropped its `[deps.sakshi]`, and sigil dropped its at 3.12.7 — but
  **bote 3.3.0 still declares sakshi 2.4.7** (`git show 3.3.0:cyrius.cyml`; its
  working tree, which `path = "../bote"` makes the live resolution, says 2.4.8).
  Either way it is behind the snapshot's 2.4.10, so removing the pin still
  silently downgrades `lib/sakshi.cyr`. The note now names bote and tells the
  next reader to re-derive it with
  `grep -l '^\[deps\.sakshi\]' ../*/cyrius.cyml` rather than trust the line —
  it has been wrong twice.

- **`[deps.sakshi]` 2.4.8 → 2.4.10, and the JSON formatter consumes it.** The
  gap this port filed upstream — `sakshi_log_kv` flattening `key=val` into the
  message before the emit hook could see it — is fixed in sakshi 2.4.10, shipped
  in the released cyrius 6.5.16, and now consumed. `./build/agnosai` emits
  `"fields":{"message":"LLM client configured …","hoosh_url":"http://…"}` where
  it previously emitted one flat string, which is what the Rust oracle's
  subscriber produces.

  ⚠ **Consuming it was mandatory, not optional**, and this is the change that
  closes the long-running `lib/sakshi.cyr` snapshot mismatch. On 2.4.10 a hook
  that ignores the new sixth argument does not merely fail to structure the
  fields, it **drops them entirely** — verified against the real binary in both
  directions. agnosai's own `[deps.sakshi]` pin wins over sigil's and majra's,
  which are still on 2.4.8; that is exactly what the defensive pin was written
  for.

  ⚠ Field values are emitted as JSON **strings**. sakshi carries every value as
  bytes with no type tag, so an integer field renders quoted where `tracing`
  renders it bare. Sniffing digits would mis-type an id like `007`, so the
  divergence is stated rather than guessed at.

  The hook is now tested **end to end** through `sys_pipe` + `sys_dup2` — fd 2
  redirected into a pipe, sakshi emitting through the installed hook, bytes read
  back. That is the only thing that catches a hook ignoring the fields block: it
  passes every formatter assertion and drops every field in production.

- **Toolchain pinned to cyrius 6.5.16** (was 6.5.14, via 6.5.15). Three-step, `lib/` diffed
  after the sync AND after a build: 107 files synced, `lib/unicode/` untouched
  as `lib sync --full` skips it, and no drift across an implicit re-resolve.
  The 6.5.16 step moved `sakshi`, `sys` and two `syscalls_*` files.

  ⚠ **`[deps.sakshi]`'s 2.4.8 tag is now the thing lagging.** The 6.5.16
  snapshot ships a newer sakshi and the tag pin overlays 2.4.8 back over it on
  every resolve — the same silent-downgrade mechanism that comment was written
  to guard against, now pointing the other way. Deliberate for the moment:
  2.4.9 changes what `sakshi_log_kv` hands an emit hook, and this tree's
  formatter is written against 2.4.8. The pin bump to 2.4.10 and the
  `_agnosai_telemetry_json_hook` update are **one change** — on 2.4.9+ a hook
  that ignores the new sixth argument silently drops every `key=value` from the
  JSON rather than merely failing to structure it.

- **`order`: the lexicographic `Str` comparator is now shared.**
  `orchestrator/scheduler` and `orchestrator/plan_cache` each carried a
  byte-identical copy; `fleet/federation` needed a third, which is CLAUDE.md's
  extraction trigger. Both copies are deleted and `agnosai_order_str_cmp` lives
  in `src/order.cyr`, which already precedes every caller in `src/main.cyr`'s
  single-pass include order. Behaviour is unchanged — `orch_scheduler` (77) and
  `orch_plan_cache` (40) stay green — and `tests/order.tcyr` gains **16
  assertions** for the contract itself: prefix ordering, no case folding
  (`"Z" < "a"`), unsigned bytes, and an embedded NUL that does not terminate
  the comparison.

  ⚠ Both original copies masked each byte with `& 255` "to force an unsigned
  compare". **The mask was dead code** — `load8` zero-extends by definition of
  the language (`movzx rax, byte [rcx]` on x86-64, `ldrb w0` on aarch64), which
  a mutation confirmed: dropping it left all 64 assertions green, including the
  0xFF one written specifically to catch a signed read. Removed, with the
  reason recorded in place rather than a comment claiming it was load-bearing.

- **`[deps.majra]` 2.5.3 → 2.6.0**, which fixes the four relay defects reported
  from here — chiefly that `relay_receive` was not reentrant. Verified after
  vendoring: the new API is present, the file-scope globals are gone from the
  bundle, and `lib/` still diffs clean against the pin after a build.

- **Toolchain pinned to cyrius 6.5.14**, which folds **sigil 3.12.6**. Three-step,
  `lib/` diffed after the sync AND after a build: 107 files, zero differences.

  **The serialising mutex in `src/server/auth.cyr` is DELETED** — verified
  across four sigil releases on the pinned-lane harness before removing it:

  | vendored sigil | valid verified / 2000 | forged accepted |
  |---|---|---|
  | 3.12.2 | 1 | **888 of 400,000** |
  | 3.12.3 | 1 | 0 |
  | 3.12.4 | 712 | 0 |
  | 3.12.5 | 2000 | 0 |

  `tests/server_auth_lane_race.tcyr` stays as the regression guard — it caught
  every stage, so it demonstrably detects a relapse.

  **6.5.14 is a floor, not a preference.** sigil 3.12.6 fixes an **RSA-PSS
  authentication bypass** (a forged PSS signature verifying — the same class
  agnosai reported against PKCS#1 v1.5) and declares `cyrius >= 6.5.14`.
  agnosai reaches PSS through TLS 1.3 CertificateVerify
  (`lib/tls_native_hs13.cyr:257,260`) on every outbound HTTPS call from
  `tools/agnos.cyr`, `tools/remote_registry.cyr` and `guarded_fetch.cyr`.

  ⚠ **The root cause was a cyrius tail-call bug, and this tree's own probe
  reported a false negative on it.** A `return f(pointer-into-this-frame, ...)`
  with **exactly six arguments** is TCO'd, and the epilogue frees the frame
  before jumping. cycc declines TCO above six args — which is why the same
  localisation worked in a 10-argument function and "broke the KATs" in a
  6-argument one. **Arity was the variable, not the buffer.** The probe written
  here to rule out callee-clobbers-caller called the callee and then did more
  work — not a tail call — so TCO never applied and it returned clean. Recorded
  as standing rule 12 in `state.md`; fixed in cyrius 6.5.14.

  Previously 6.5.13 (sigil 3.12.5), 6.5.12 (sigil 3.12.4).

  ⚠ **The serialising mutex in `src/server/auth.cyr` STAYS.** Re-running the
  staging that sigil 3.12.4 asks consumers to run — mutex removed, two threads
  pinned to one lane, 2,000 verifications each:

  | sigil | valid verified (of 2,000) | forged accepted |
  |---|---|---|
  | 3.12.2 | 1 | **888** |
  | 3.12.3 | 1 | 0 |
  | **3.12.4** | **712** | 0 |

  The **bypass is closed** — forged accepts are 0 from 3.12.3 onward. The
  fail-closed race is 99.95% → 64%, not gone. Remaining shared state is
  `bn_mod` (`sigil/src/bignum.cyr:313-317`), whose `_bn_modrem`/`_bn_modn1` are
  still lane-banked; `bn_mont_modexp_pub` calls it for the R² setup, so the
  public verify path still reaches a lane. Reported upstream with the caveat
  that the CRT sign path scrubs that lane at `rsa.cyr:601`, so localising it
  must zero the local before return.

  Two traps this bump hit, both now in `state.md`: `lib sync --full` skips the
  hand-vendored `lib/unicode/` subtree, and `[deps.sigil]` tracks the **fold**
  rather than sigil's tags — bumping the tag alone changes nothing, and
  `cyrius deps` falls back to stale bytes *silently* when a tag does not resolve.

- **Toolchain pinned to cyrius 6.5.11** (was 6.5.10), by the full three-step
  (`deps --no-lock` → `lib sync --full` → `deps --lock`) with `lib/` **diffed**
  against the snapshot rather than trusting a green sync: 100 files synced, zero
  content differences, and the only `Only in lib/` entries the six declared git
  deps. `[deps.sakshi]` needed no move — 2.4.8 is already what 6.5.11 folds.

  **The win agnosai actually collects is `lib/fs.cyr`'s bump-allocator leak.**
  `is_dir` and `dir_list` took their getdents scratch from `alloc()`, which the
  default bump allocator never returns. Both are stack locals now.
  `src/orchestrator/durable_state.cyr` calls `is_dir` at :219, :248 and :281 on
  the crew-persistence path, so this was a live leak here.

  ### Performance

  **Measured on this box, not quoted.** The 6.5.10 and 6.5.11 shapes of `is_dir`
  were compiled into **one binary** over the same fixture — the old Linux arm
  lifted verbatim from `git show 6.5.10:lib/fs.cyr` as `_is_dir_610` — so the
  comparison needs no cross-build baseline. Both arms agree on the answer
  (`is_dir("/tmp") == 1`), so the delta is allocation and nothing else:

  | | bytes per call |
  |---|---|
  | `is_dir`, 6.5.10 | **4,104** |
  | `is_dir`, 6.5.11 | **0** |

  That reproduces upstream's own figure exactly. Confirmed independently against
  the real path: 1,000 `is_dir` calls on 6.5.11 charge the global bump **0
  bytes**, and `agnosai_state_store_save` now costs **1,360 B/save** — the
  residual being the save itself, not scratch.

  `lib/thread.cyr`'s only change is gaining `include "lib/thread_macos.cyr"`.

  Two traps worth recording, both hit doing it:
  - `lib/unicode/` is hand-vendored and `cyrius lib sync` copies **only the top
    level**, so `unicode/_decode.cyr` was silently left at the old revision. The
    recursive snapshot check in `scripts/check-clean.sh` is the only gate that
    sees this.
  - The lockfile must be written **last**. Syncing that one file after
    `deps --lock` produced `FAIL: lib/unicode/_decode.cyr (hash mismatch)`.

  ⚠ **`~/.cyrius/versions/<pin>/lib` is not a trustworthy reference for a
  version.** The *6.5.10* snapshot directory was found holding **6.5.11**
  content — `fs.cyr` hashed identical to 6.5.11's and carried "v6.5.11" comments.
  The authoritative check is the cyrius repo's git tag
  (`git -C ~/Repos/cyrius show 6.5.10:lib/fs.cyr | sha256sum`), which is what
  established that agnosai's `lib/` had never drifted: both allegedly-differing
  files hashed byte-identical to tag 6.5.10.

### Fixed

- **`GET /api/v1/presets` never used the per-request arena — the dispatch arm was
  missing.** `agnosai_route_list_presets_a` has existed since M10, but
  `_agnosai_route_dispatch_inner` called only the global form, so all 18 preset
  documents were parsed onto the **no-free global bump on every request** and
  never reclaimed. `benches/definitions.bcyr` prices that parse at ~744 µs.

  It was the **only** id in that ladder with an `_a` form left unwired — every
  neighbour above and below carries the `if (a != 0)` arm. Exactly what CLAUDE.md's
  "thread the `_a` allocator variants" rule exists to prevent. Found by the M12
  bench audit, which had recorded it as an inherent limitation ("no arena arm
  exists, so only a global bench is possible") rather than a defect.

  ⚠ **The regression test took three attempts, and the first two were worthless.**
  Both arms return the same 18 presets and the same 200 —
  `agnosai_route_list_presets()` is just `_a(default_alloc())` — so asserting on
  the body passes whether or not the wire exists, which is what version one did.
  Version two asserted `arena_used > before` and also passed reverted, because
  the outer dispatch allocates **32 bytes** of its own path handling into the
  arena. Measured both ways:

  | | arena growth |
  |---|---|
  | wired | **30,464 bytes** |
  | unwired | **32 bytes** |

  The shipped assertion is a threshold at 8 KiB — ~250× above the noise, ~4× below
  the signal — and it is verified by reverting the fix and watching it fail. A
  regression test that cannot fail is worse than none, and two of these three
  could not.

- **The tree was silently building sakshi 2.4.7 while its pin shipped 2.4.8**,
  reverting the `i64::MIN` decimal fix (`n = 0 - n` is a no-op there). Fixed at
  the cause, in the manifests.

  `sakshi` is in `[deps].stdlib`, so `cyrius lib sync --full` provisioned 2.4.8
  correctly — and then **every `cyrius build` put 2.4.7 back**, because build
  performs an implicit resolve.

  The cause was *not* the siblings' vendored `lib/`, which is what
  `check-clean.sh`'s comment had claimed since 2026-08-05 and what the shipped
  gate therefore excused. sigil and bote declare **`[deps.sakshi]` in their own
  manifests** at an older tag, and `cyrius deps` overlays that transitive
  resolution on top of the snapshot. Proven by hashing every candidate source:
  the file on disk matched `~/.cyrius/deps/sakshi/2.4.7/dist/sakshi.cyr`, not
  any sibling's `lib/`.

  - `[deps.sakshi]` bumped to **2.4.8** in sigil, bote and majra.
  - agnosai now pins `[deps.sakshi] = "2.4.8"` itself, so a lagging sibling
    cannot reintroduce the downgrade. majra already carried this pin for the
    same reason; its manifest comment described the mechanism correctly.
  - **The `sakshi.cyr` allowance is removed from `scripts/check-clean.sh`** —
    its own stated exit condition ("delete when a plain `cyrius build` leaves
    sakshi.cyr matching the snapshot") is met. Mutation-verified: restoring
    2.4.7 makes the gate exit **1** on both `deps --verify` and the snapshot
    check, and pointing the new pin at 2.4.7 reproduces the downgrade and the
    shadow warning.

  ⚠ `deps --verify` **cannot** catch this class on its own — the lock is written
  *from disk*, so a downgraded file simply gets its downgraded hash recorded and
  the check reports success. The snapshot diff is the only gate that sees it.

  All seven siblings were bumped to the 6.5.10 toolchain and re-synced as part of
  this (sigil 6.5.3, bote 6.5.4, kavach 6.5.5, ai-hwaccel 6.5.2, majra 6.4.83,
  libro 6.4.83, tyche 6.2.11 → all 6.5.10), and all still pass: sigil 64, bote
  14, kavach 2, tyche 1, ai-hwaccel 12/13, majra 3/4. **majra needed three
  stdlib modules declared** — `dynlib`, `fdlopen`, `async` — which 6.5.10 no
  longer supplies transitively; its remaining failure is `test_live.tcyr`, which
  requires Redis on :6379 and PostgreSQL on :5432 (confirmed absent).
  ai-hwaccel's is a pre-existing count assertion against its own uncommitted
  `BACKEND_AGNOS_GPU` work, unrelated to the toolchain.

- **cyrius 6.5.8: the submitted-crew thread no longer leaks, and the coverage
  gate is trustworthy again. Both were agnosai filings.**

  - **`agnosai_orchestrator_submit_crew` is detached.** It called
    `thread_create` and never joined, stranding 2 MiB of stack plus 4 KiB of
    TLS per submitted crew — a consumer-side reaper would have bounded it but
    could not close it, because a thread cannot free the stack it is running
    on. `thread_create_detached` has the child unmap its own stack in the
    trampoline tail, with the TLS carved from the top of that same mapping so
    one `munmap` frees both, and no handle allocated at all. Upstream measured
    100 unjoined threads at **210,124,800 B of VA before and 0 after**.

    Pinned here by reading `/proc/self/statm` across 32 submitted crews and
    asserting under 16 MiB of retained address space — at the old cost that
    would be ~67 MiB. Reverting to `thread_create` fails it. **VA, not RSS**: a
    thread stack is mostly untouched, so RSS barely moves either way and only
    the address space shows the leak.

    **6.5.8 is the floor for `orchestrator`** — against 6.5.7 or earlier
    `thread_create_detached` does not exist and the module does not compile,
    which is the right failure mode for a change whose silent one is unbounded.

  - **`cyrius coverage` is authoritative again, so the local workaround is
    gone.** 6.5.8 fixed four defects in it, including the fixed 1 MiB corpus
    this tree crossed. Verified rather than assumed: at 1,082,744 bytes — 34 KB
    past the old cap — the tool now reports **1084/1084**, byte-for-byte what
    `scripts/check-coverage.sh` reported. **That script is removed** and the
    corpus-size warning is out of `check-clean.sh`; keeping a second
    implementation of a fixed tool is two things to maintain and two things to
    drift.

  - Also arriving with the fold and not separately verified here: the
    `thread_join` lost-wakeup deadlock (~1 join in 150k, permanent and silent —
    `orch_crew_runner`'s parallel and DAG modes join real threads), and all
    twelve `i64::MIN` decimal sites via `fmt.cyr` / `string.cyr` / `log.cyr`
    plus sakshi **2.4.8**'s `_sk_fmt_int`. agnosai has **no decimal formatter of
    its own** — checked, not assumed — so it inherits every one of them.
    `lib/sakshi.cyr` is byte-identical to the 6.5.8 snapshot.

  **The bump order is load-bearing and was not obvious.** `cyrius deps` writes
  the lockfile from what it just copied, and `cyrius lib sync --full` changes
  files afterwards, so the two gates contradict each other unless the lock is
  written last:

  ```sh
  cyrius deps --no-lock     # resolve git deps into lib/
  cyrius lib sync --full    # refresh the stdlib over them
  cyrius deps --lock        # record what is actually there
  ```

  Standing rule 2 said `deps` does not refresh the stdlib; what it did not say
  is that `--no-lock` / `--lock` are what let both gates pass at once.

- **M7 audit (2026-08-04): three live defects, found by adversarial review of a
  fully green suite.** 43 findings confirmed across the eight sandbox modules,
  each verified by applying the mutation and re-running the tests —
  [docs/audit/m7-audit-2026-08-04.md](docs/audit/m7-audit-2026-08-04.md).
  Coverage was 100% and 4,372 assertions passed throughout; reference coverage
  counts whether a symbol is *named* by a test, not whether an assertion would
  *fail* without it.

  Fixed here:

  - **`spawn`: the child leaked the descriptors it had just `dup2`'d.** `dup2`
    duplicates, it does not consume, so `irf`/`owf`/`ewf` stayed open alongside
    fds 0/1/2. The child held extra write-end copies of the output pipes, which
    a grandchild inherits — so the parent's read does not see EOF until every
    copy is gone, not when the direct child exits. Closed now, guarded so a
    descriptor that already *is* 0/1/2 is not closed after being dup2'd onto
    itself.
  - **`cx`: the guest's stdin was closed twice.** The runner closed it so the
    guest would see EOF, then `persistent_terminate` closed the same number
    again on the timeout path — and a second close of a recycled descriptor
    hits whatever the process opened in between. The runner now disowns the fd.
  - **`cx`: one descriptor leaked per successful run.** The guest's stdout fd is
    the runner's to close and nothing did.

  The leak now has a test that counts descriptors via `fcntl(F_GETFD)` across
  eight runs; reverting the `sys_close` fails it. **Its first version asserted
  nothing** — it used `dir_open`/`dir_read`, which do not exist, so the calls
  were dead-code-eliminated and the test reported green. That is the exact
  failure mode the audit exists to find, committed while fixing the audit.

- **M7 audit, second pass (2026-08-05): the remaining live defects. Nothing in
  the audit crashes or leaks any more.** Findings H1, H7 and M10.

  - **A tool that stops reading its stdin killed agnosai itself** (H1, H7).
    Writing to a pipe whose reader is gone raises `SIGPIPE`, and the default
    disposition terminates the *writer*. Measured at exit **141** (128+13) on
    three runs out of three, for a 320,000-byte payload to a script that exits
    early — with no assertion output at all, because a dead process prints no
    summary. Production was masked only incidentally: the one `SIG_IGN` in the
    process came from sandhi's serve loops, so nothing protected a test, a
    benchmark, or a consumer that never starts a server. The oracle cannot die
    here because Rust installs the same disposition at startup.

    `agnosai_spawn_capture_input` now calls `signal_ignore(SIGPIPE)` before the
    fork. Anything under ~64 KiB was never affected — the kernel accepts it
    into the pipe buffer whether or not the child reads it.

  - **`EPIPE` is now told apart from `EAGAIN`** (H1, H7). The write loop
    treated every negative return as "the child has not drained yet, come back",
    which is right for `EAGAIN` and wrong for `EPIPE`, where there is no next
    turn. It now closes the write end and records the failure. The three
    backends then split exactly as the oracle does: `python` returns
    `failed to write to python stdin` (`python.rs:92-95` propagates with `?`),
    while `process` and `oci` log a warning and keep the output
    (`process.rs:133-137`, `oci.rs:158-162`). New accessor
    `agnosai_spawn_stdin_write_failed`.

  - **The child gets the default `SIGPIPE` back before `execve`.** `SIG_IGN` is
    inherited across `execve` where a handler is not, so ignoring it in the
    parent would otherwise follow every sandboxed tool into its new image — a
    tool running `cmd | head` would see `write` return `EPIPE` where the same
    tool outside the sandbox dies on the signal. `std::process::Command`
    restores the default in the child for this reason, so the restore is parity,
    not taste. The stdlib has `signal_ignore` and no counterpart; filed upstream
    as `2026-08-05-syscalls-has-signal-ignore-but-no-way-back-to-sig-dfl.md`,
    with `_agnosai_signal_default` local until it lands.

  - **A spawn that could not set itself up stranded its descriptors** (M10).
    Every pre-fork `return _agnosai_spawn_failure()` left whatever had already
    opened behind — and the failures that reach it are `EMFILE`/`ENFILE`, so
    the failure that fires on a full table consumed six more and never gave them
    back. The audit measured no recovery at all: every later attempt then failed
    at the *first* pipe. The four pipes now live in one flat block and
    `_agnosai_spawn_setup_failure(pipes, n)` closes exactly the ones that
    opened. `AGNOSAI_SPAWN_FAIL_SETUP` previously appeared in no test in the
    tree; it has one now, under a lowered `RLIMIT_NOFILE`.

  All four fixes are mutation-verified, each killed by a named assertion —
  except the missing `SIG_IGN`, which is killed by the exit-141 crash that is
  the defect itself. Sandbox suites: spawn 144 → **158**, process 108 → **114**,
  python 61 → **66**, oci 100 → **106**, all green.

- **M7 audit, third pass (2026-08-05): the security controls nothing held in
  place.** Findings H2, H4, H5, H6, H9, H10, M6, M8, M9, M22. Each was a real
  control with no assertion that would fail if it were deleted; three were also
  live defects in their own right.

  - **`kavach_bridge` scanned the wrong number of bytes, in both directions**
    (H2). `gate_apply` measures with `strlen` and a `Str` is not a C string, so
    `scan_output` handed it a borrowed pointer: `"ok\0AKIA…"` was scanned as two
    bytes and **released a credential as PASS**, while ten borrowed clean bytes
    were BLOCKed because `strlen` ran off the end into the rest of the arena.
    The oracle has neither problem — it passes a `String`, which carries its
    length. The gate now gets a NUL-terminated copy with interior NULs mapped to
    the newline `_concat_with_nl` already uses as a separator, so the whole
    artifact is scanned. `config_agent_id` had the same borrowed-pointer defect
    and now uses `str_cstr`. Filed upstream against kavach for a
    length-carrying `gate_apply`.

  - **Both loader-injection filters were untestable, not merely untested** (H4,
    H6). No developer or CI environment carries an `LD_*` — this box has none
    across 42 variables — so deleting either filter left its suite green, and
    the same mutant with `LD_PRELOAD` exported failed. Both now take the
    inherited block as a parameter (`_agnosai_sanitized_envp_of`,
    `_agnosai_process_envp_from`) and are driven with all four vectors planted.
    `process` had also **re-implemented the filter** rather than calling the
    shared one; it now calls it, so a mutation in `spawn.cyr` fails the
    `process` suite.

  - **The `FD_CLOEXEC` test's premise was false and it cost 30 s a run** (H5).
    It drove `sleep 30 & echo started` and claimed the parent would block
    without the bit — but the grandchild also inherits fds 1 and 2, which cannot
    be CLOEXEC, so the unmodified tree already took the full sleep and both
    assertions held either way. The replacement closes the grandchild's stdio
    too, leaving the errno pipe as the only descriptor that could hold the spawn
    open: 16 ms with the bit, 4 s without. **The spawn suite is now 10 s instead
    of 32.6 s.**

  - **cx's network isolation was a headline claim with nothing behind it**
    (H10). Dropping `require_ns` — which is what makes kavach apply
    `NS_NETWORK|NS_USER` — left all 62 assertions passing. It is now asserted on
    the policy and through a guest reporting its own uid, which is 0 inside the
    new user namespace the network namespace rides on.

  - **cx's "skips are real" guard was hardcoded to one developer's home** (H9).
    `/home/macro/.cyrius/bin/cycc_cx` was the only such path in the tree, and CI
    runs as `/home/runner` — so the meta-test protecting the entire execution
    half asserted nothing anywhere else. Renaming a binary away used to drop 22
    assertions, including ADR-006's acceptance test, and still exit 0. The guard
    now resolves through the module's own search, and a counter insists the
    execution half ran when both binaries are present.

  - **`agnosai_cx_interpreter_path` could never return 0** (M22), so its
    documented contract, `agnosai_cx_run`'s guard and two skip guards were all
    dead — and a bare relative name reached `access()` and `execve()`, **both
    resolved against the process's current directory**. The audit planted an
    executable beside the process and watched it run as the tool interpreter. It
    now requires an absolute, executable path.

  - Three more assertions that could not fail: `kavach_bridge`'s `WARN -> PASS`
    collapse (M6, the QUARANTINE case only ever exercised the other arm),
    `policy_for_trust`'s `enabled`/`redact_secrets` (M8 — with `enabled` clear
    `gate_apply` short-circuits before scanning, making every pinned threshold
    inert), and `spawn`'s `LD_PRELOAD` check (M9), whose `|| contains "L="`
    disjunct could never be false because the script emits that literal
    unconditionally.

  Every fix is mutation-verified. Sandbox suites: kavach_bridge 93 → **106**,
  spawn 158 → **169**, process 114 → **123**, cx 63 → **74**.

- **M7 audit, fourth pass (2026-08-05): the fail-open divergences and the
  vacuous-assertion backlog. All 43 findings are now fixed.**

  - **A 0-second manager deadline was no deadline at all** (M17). The helper
    returned seconds and every caller multiplied by 1000, so
    `default_timeout_secs = 0` became `AGNOSAI_SPAWN_NO_TIMEOUT` and a
    `/bin/sleep 3` ran to completion reporting `timed_out == 0`. The oracle does
    the opposite — `tokio::time::timeout` on `Duration::ZERO` fires immediately.
    It now works in milliseconds so 0 resolves to 1 ms, and **the OCI arm floors
    its conversion back to seconds at 1**: rounding 1 ms down to 0 restored the
    identical fail-open a layer lower, which only a second test caught.
  - **`policy` accepted negative durations and sizes** (M1). The oracle's fields
    are `u64`/`usize`, so serde refuses the document; the port read them signed
    and `-1` reached kavach as `timeout_ms: -1000`, where a deadline is armed
    only `if (timeout_ms > 0)` — so a negative duration armed none. Both fields
    now fall back to the default, as a wrong *type* already did.
  - **The OCI deadline was the one config field nothing pinned** (H8): deleting
    it silently substituted `oci_config_new`'s hard-coded 60 s, invisible
    because `/bin/echo` was the only stand-in runtime in the suite and it never
    blocks. Also pinned now: the OCI result's `timed_out`, `stderr` and
    `exit_code` (M18), all three of which could be hardcoded; the spawn-failure
    guard, whose deletion segfaults (M19); and the image-rejection message,
    which now matches the oracle's `"invalid OCI image: "` prefix and **names
    the offending character** (L10).
  - **`kavach_bridge`'s exec-failure arm had no assertion at all** (M7) — every
    `load64(&e)` check in that file asserted `== 0`. `sandbox_exec` returns 0 on
    BLOCK, so the ordinary "a tool printed a credential" case lands there. The
    start arm now carries kavach's error code, matching `format!("...: {e}")`;
    the other two cannot, because `sandbox_create` and `sandbox_exec` signal
    failure by returning 0, and that is now written down rather than left as an
    unexplained fixed string.
  - **`-v` was checked for membership, not position** (M4). `docker` parses
    options only until the first non-option argument, so an image emitted ahead
    of the mount makes it container argv and the volume is silently never
    applied — hoisting the image passed 100/100. And the runtime's `envp` was
    unpinned in both directions (M5): the suite now re-execs itself with a
    planted variable to prove the runtime inherits the **unfiltered**
    environment, which is the module's explicit parity decision.
  - **`python` logged nothing at all** (L7) — no `sakshi` call anywhere in the
    module, on the highest-risk operation in the subsystem, against a
    `#[tracing::instrument]` in the oracle and `debug!` lines carried across in
    every sibling. It now logs the spawn and the timeout, reports a bad
    `work_dir` as a working-directory fault rather than a missing interpreter
    (L8), proves `work_dir` reaches the interpreter (M14), and proves the
    sanitized `envp` does too (M15) — the last by re-exec, after a comment
    claiming that was unobservable turned out to be wrong.
  - **cx's timeout arm discarded output with no comment** (M23), on a test whose
    payload produced none; a non-positive budget installed no deadline while
    `AGNOSAI_CX_TIMEOUT_MS` was documented as the default and applied nowhere;
    and `AGNOSAI_CX_MAX_BYTES` appeared in no test in the tree. All three fixed,
    with the budget resolution split into `_agnosai_cx_budget_ms` so it is
    assertable in microseconds rather than by waiting out a 30-second default.
  - Nine more assertions that could not fail: `process()`'s `min_isolation`
    (M2), the `_a` allocator arguments (M3, measured per call — one span across
    both was satisfied by whichever still threaded), the wire field order (L2),
    the memory-field type guard (L1), the underscore in the image-reference set
    (L3), the twelve "failed executions" that all succeeded (L4), the
    replace-vs-append env semantics (M11), the chdir-vs-exec message
    discrimination (M12), `set_args` (M13), the `parameters` object tag (M16),
    and a PATH assertion the shell was inventing for itself (L6).

  **Two fixes are honestly unverifiable and are labelled as such**: L5 (a
  `sakshi_warn` length one byte short of its message) and L9 (the manager's
  missing dispatch `debug!`) are log-only, nothing here captures sakshi output,
  and both mutants survive. 41 of 43 killed, not 43.

  **The transferable finding is that the recurring defect was an
  *unreachable* assertion, not a missing one.** Five fixes worked by splitting a
  function so the thing under test could be handed its input; two more by
  re-execing the suite through its own spawn primitive with a planted `envp`,
  which is the only way a process with no `setenv` can put a variable in its own
  environment.

  Suites: policy 90 → **102**, oci 100 → **118**, kavach_bridge 93 → **136**,
  spawn 144 → **169**, process 108 → **130**, python 61 → **76**, manager 69 →
  **90**, cx 62 → **87**. **627 → 727 assertions**, all green, coverage 100%.

- **state.md said the test corpus was at 77% of the coverage tool's 1 MiB limit.
  It is at 100.5%, and has been since this session's own test additions.** The
  figure was stale, the limit is real, and crossing it is silent.

  `cbt/quality.cyr:59` reads every `.tcyr` into a fixed **1,048,576-byte**
  buffer; `if (n > 0)` makes a truncated read and a refused read the same thing,
  and neither is reported.

  **`tests/` is 1,067,457 bytes — 18,881 past the buffer, and it is no longer
  hypothetical.** The tool now reports **99%**, naming `sandbox/python.cyr`
  (14/15) and `routes/approval.cyr` (2/3) as carrying unreferenced functions.
  **Every symbol in both is referenced by a test.** Nothing regressed; the
  corpus stopped fitting.

  **`scripts/check-coverage.sh` is new** — the same computation with no buffer:
  same denominator (`^fn` in `src/**/*.cyr`, `_`-prefixed excluded), same
  definition of covered, so the two agree whenever the tool can answer. It
  reports **1074/1074 (100%)** and is the gate while the corpus is over.
  `scripts/check-clean.sh` prints the overage as a WARN every run rather than
  failing, because failing would leave a gate permanently red with no action
  available — what must not happen is the overage going unmentioned, since then
  the tool's percentage looks like evidence.

  Splitting the corpus does not help: `dir_walk` is recursive, and moving suites
  to a sibling directory drops their references entirely, which makes the number
  worse. The only real fixes are upstream's or a corpus under 1 MiB.

  Measured by padding one *unrelated* suite (`tests/order.tcyr`): 1,057,884 bytes
  → 99%, 1,113,884 → 94%, 1,253,884 → 85% with eleven source files reading as
  entirely unreferenced. Every step exits 0 and the gate says OK. The first
  casualty is a fn in `src/server/routes/approval.cyr`, which has nothing to do
  with `order.tcyr` — **bytes added to one suite delete another suite's
  evidence**, because they compete for one buffer.

  Filed upstream against cyrius as
  `2026-08-05-coverage-corpus-is-a-fixed-1-mib-buffer-and-silently-under-reports-past-it.md`
  with the root cause, the size table and three ordered fixes. Nothing is worked
  around here; corpus size is gated by hand until it lands, and the port plan's
  *"1 MiB corpus cliff"* constraint (`cyrius-port-plan.md:264`, predicted
  0.7–1.2 MB) is the entry that called it.

### Added

- **MCP `prompts/list` and `prompts/get` — roadmap B1 complete.** A prompt is a
  stored agent definition, rendered by the crew's **own** system-prompt builder.
  [ADR 016](docs/adr/016-mcp-prompts-project-agent-personas.md).

  Named by **agent key** — the same identifier `POST /api/v1/agents/definitions`
  stores it under and `agnosai://agents/<name>` addresses, so one name spans all
  three surfaces. Each declares one **optional** `task` argument, appended as
  `\n\nTask: …` when supplied and non-empty; the persona is useful without one.

  **The text is `_agnosai_crew_build_system_prompt`, not a second template.**
  What a client previews through MCP is byte-for-byte what a crew sends the model
  for that agent, so the two cannot drift. The test asserts that identity
  directly rather than re-describing the format — swapping in any other renderer
  fails it.

  Message role is **`user`**: MCP's `PromptMessage` has no `system` role, so the
  persona is the opening user turn, matching the specification's own examples.

  `capabilities.prompts` is advertised **without `listChanged`**, on the same
  reasoning that kept `subscribe` off `resources` in ADR 015 — definitions change
  at any time via the REST route and nothing here can push a notification, so
  claiming it would strand a client waiting.

  No new state, no new lifecycle: prompts appear and vanish exactly as
  definitions do.

  **7 mutations applied, 7 caught**, two only after a fixture fix — the fixture
  built its definition with `agnosai_agent_new`, which defaults `name` to the
  key, so nothing could tell `agnosai_agent_key` from `agnosai_agent_name` and
  the "named by key" requirement was unpinned. `server_routes_mcp` 104 → **124**
  assertions.

  agnosai now answers **seven** MCP methods against the oracle's three; every
  addition is additive, which is the basis ADR 015 was accepted on.

- **MCP `resources/list` and `resources/read`** — roadmap B1, first half.
  Stored agent definitions are addressable as `agnosai://agents/<name>` and
  readable as the same JSON `GET /api/v1/agents/definitions` already serves.
  No new state, no new lifecycle: it is a re-projection of existing surface over
  a second protocol, which is what bounds it —
  [ADR 015](docs/adr/015-mcp-resources-project-agent-definitions.md).

  **This is a superset of the oracle**, which answers three methods and would
  return `-32601` for these, so it is a wire-visible divergence and carries an
  ADR per CLAUDE.md. The three ported handlers are untouched and their tests
  unchanged.

  `capabilities.resources` is advertised **without** `subscribe`. A capability
  key is a promise a client acts on, and nothing here can push a
  `notifications/resources/updated` — the MCP route is request/response with no
  channel to the client.

  server_routes_mcp **80 → 104 assertions**, four mutations killed. The
  URI-scheme check needed a second attempt: `file:///etc/passwd` is refused
  whether or not the prefix is actually compared, because its tail matches no
  agent — so the first version of that assertion passed against a defeated
  check. The discriminating case is a foreign URI whose **tail is a valid agent
  name**, which a defeated check serves to a caller that never addressed it.

  **B1's "subscriptions" is struck, not deferred.** `lib/bote-core.cyr` has no
  `resources/subscribe`; what it has is `req_is_notification` /
  `dispatcher_notifications`, which is JSON-RPC notification detection and a
  different thing. Prompts remain owed.

- **Checked and left alone: MCP notification handling.** agnosai answers a
  request with no `id`, which JSON-RPC 2.0 §4.1 says a server must not do. The
  oracle does the same — `req.id.clone().unwrap_or(Value::Null)` and an
  unconditional `Json<JsonRpcResponse>` (`mcp.rs:49-65`) — so this is a faithful
  port, and "fixing" it would be the divergence.

### Changed

- **Pinned kavach 3.11.7, and deleted the gate workaround it makes
  unnecessary.** `agnosai_kavach_scan_output` now hands the externalization gate
  the artifact's **true length** via `exec_result_set_stdout_n`, instead of a
  `cstring` the gate measured with `strlen`.

  The audit's H2 finding was fixed on this side by
  `_agnosai_kavach_gate_bytes` — a copy that rewrote interior NULs to newlines
  so the whole artifact was at least visible. kavach 3.11.7 (filed by agnosai,
  fixed upstream) carries lengths through `ExecResult`, so **the copy and the
  rewrite are both gone**: the gate sees every byte, and the artifact reaching
  it is no longer altered on the way. That second half is the part worth having
  — a consumer needing the gate to scan the exact bytes could not previously
  have both.

  The two audit assertions are unchanged and still discriminate: reverting to
  the pre-3.11.7 `ExecResult_set_stdout(r, str_data(output))` fails both, one
  for the under-scan direction and one for the over-read. Sandbox suites all
  green against 3.11.7; `src/` symbol count 1,656 → 1,655.

  **3.11.7 is the floor for `kavach_bridge`** — against 3.11.6 or earlier
  `exec_result_set_stdout_n` does not exist and the module does not compile,
  which is the right failure mode for a change whose silent one is a released
  secret.

### Performance

- **`rank_agents` no longer diverges from the oracle in complexity — and got 5x
  faster at 1000 agents.** The port hand-rolled an insertion sort where the
  oracle uses `sort_by` (pdqsort, O(n log n),
  `rust-old/src/orchestrator/scoring.rs:212`). Replaced with `agnosai_sort`
  (introsort) — the same call `fleet/placement.cyr:287` already makes for the
  same job.

  | agents | insertion sort | introsort | |
  |---|---|---|---|
  | 100 | 127.8 µs | **95.8 µs** | −25.0% |
  | 300 | 626.0 µs | **296.9 µs** | −52.6% |
  | 1000 | 5093.0 µs | **1021.0 µs** | **−80.0%** |

  Scaling per 10x the agents: **39.9x → 10.7x**. The quadratic term is gone, and
  the remaining growth is the linear scoring plus the sort's log factor.

  ⚠ **Behaviour-preserving, and the reason is `_agnosai_scored_cmp` being a TOTAL
  order** — index ascending breaks every score tie, so no two entries compare
  equal and an unstable sort cannot reorder them. The old comment argued the
  opposite way round, treating the insertion sort's stability as what made ties
  safe and the index tie-break as "belt-and-braces"; it is the tie-break that is
  load-bearing, and it always was.

  ⚠ **The guard had to be widened before the swap.** `tests/orch_scoring.tcyr`
  pinned ties with **6** identical agents — below `_vec_introsort`'s 16-element
  threshold, so it exercises introsort's own insertion path and would have passed
  even if the partitioning path reordered. Added a 40-agent case first;
  **109/109 identical either side of the change.**

  This was left as "fix or ADR" in bite 3 pending the benchmarks. With them it is
  plainly a fix: before the 100/300/1000 series, the only ranking bench used 16
  **identical** agents, so the insertion sort did zero shifts and the quadratic
  was invisible for two weeks.

- **`scheduler_load_dag` is 2.46x faster at 500 tasks — by deleting dead work,
  not by optimising anything.**

  | bench | before | after | |
  |---|---|---|---|
  | `scheduler_load_dag_linear_50` | 154.8 µs | **136.2 µs** | −12.0% |
  | `scheduler_load_dag_wide_100` | 561.1 µs | **485.4 µs** | −13.5% |
  | `scheduler_load_dag_linear_500` | 3129.0 µs | **1271.0 µs** | **−59.4%** |

  `agnosai_scheduler_load_dag` and `agnosai_scheduler_topological_sort` each
  insertion-sorted **every** DAG key before calling `agnosai_scheduler_kahn_sort`
  — and `kahn_sort` sorts the zero-in-degree seed itself
  (`scheduler.cyr:169`) and sorts each successor list inside its loop (`:180`).
  The caller's key order therefore could not reach the output: the seed is
  re-sorted regardless and `in_degree` is a map. `load_dag` was worse still — it
  **copied** all the keys into a second vec first, paying an allocation and a
  full O(n²) insertion sort per load to produce an ordering the callee discarded.
  `map_keys` order is pseudo-random, so that is ~n²/4 ≈ 62,500 string comparisons
  at n=500.

  ⚠ **This is NOT a parity divergence, and an audit agent reported it as one.**
  The output is byte-identical with and without the pre-sort — which is the
  entire reason it could be deleted rather than needing an ADR. The claim that it
  diverged from the oracle came from reading `load_dag` without reading
  `kahn_sort`.

  ⚠ **Proven, not reasoned.** `tests/orch_scheduler.tcyr` gained a
  twelve-roots-inserted-in-reverse case plus a mixed roots/dependents case
  *before* the deletion — the only shapes where an unsorted seed could surface —
  and the suite reports **86/86 identical either side of the change**. The
  saving growing with n is the O(n²) term leaving, which is why the benchmarks
  had to exist first: this was deliberately left unfixed in bite 3 until they did.

- **cyrius 6.5.10 lands the `alloc_via` fix agnosai filed — every threaded
  route gained 5–13%.** `alloc_via` **15.1 → 11.1 ns (−26%)**, `reset_via`
  16 → 12.

  Both suggestions from the filing shipped: `alloc_via` now inlines its two
  accessor loads (`fncall2(load64(a), load64(a+32), size)`), and
  `arena_allocator` registers `&arena_alloc` / `&arena_reset` directly instead
  of the `_arena_*` trampolines. What remains — `alloc_via`'s own frame plus the
  `fncall2` indirection — is inherent to a vtable: `arena_alloc` called directly
  still measures 6.2 ns.

  | route (arena arm) | 6.5.9 | 6.5.10 | |
  |---|---|---|---|
  | `mcp` | 2,867 | **2,486** | −13.3% |
  | `tools` | 1,647 | **1,431** | −13.1% |
  | `dashboard_crews` | 5,252 | **4,656** | −11.3% |
  | `definitions` | 1,938 | **1,742** | −10.1% |
  | `get_crew` | 2,479 | **2,245** | −9.4% |
  | `dashboard_agents` | 8,271 | **7,793** | −5.8% |
  | `approvals_post` | 2,334 | **2,198** | −5.8% |
  | `approvals` | 1,303 | **1,231** | −5.5% |

  **The global arm barely moved** (−0.3% to −4.4%, two rows up inside noise),
  which is the internal check on the claim: it allocates through `alloc()`
  directly and never touches the vtable, so only the arena arm should gain.

  `GET /api/v1/crews/{id}` is now **2,245 ns**, down from 3,178 when this
  sequence started — **−29%** across the key hoist, the value hoist and this.

- **`GET /api/v1/dashboard/crews` 6,881 → 5,217 ns (−24%) and 160 → 112
  allocations (−30%); `/dashboard/agents` −17%, `/mcp` −14%.** The wire
  *values* and the remaining serialiser keys are minted once, like the crew
  keys before them.

  The previous bite hoisted fifteen keys off `crew_state_to_value_a`. This one
  found the rest by measuring what an allocation actually costs and then
  counting them, rather than by grepping for literals.

  **`alloc_via` is 15.1 ns**, whatever it is handed — measured against a 16 ns
  `reset_via` control, ten allocations per iteration. `arena_alloc`'s fast path
  is about eight instructions, so that is the vtable call chain, not the bump.
  A `str_from_a(a, "completed")` is one of those plus a 16-byte header.

  **Counting them exactly**, with a counting allocator wrapped around the
  arena's vtable (`allocator_new(&counting_alloc, .., arena)`):

  | route | allocs before | after | bytes before | after |
  |---|---|---|---|---|
  | `GET /api/v1/dashboard/crews` | 160 | **112** | 4,160 | 3,392 |
  | `GET /api/v1/crews/{id}` | 62 | **59** | 2,112 | 2,064 |
  | `POST /mcp` `tools/list` | 45 | **40** | 1,596 | 1,516 |
  | `agnosai_route_resolve_a` alone | 3 | 3 | 48 | 48 |

  The dashboard's 48 are the whole story: it renders one object per registered
  crew, and six literals sat in that loop body — five keys and a status
  spelling — so the eight-crew fixture paid them eight times.

  Timings, `benches/server.bcyr` (arena arm / global arm):

  | route | before | after | |
  |---|---|---|---|
  | `dashboard_crews` | 6,881 / 8,963 | **5,217 / 6,828** | −24% / −24% |
  | `dashboard_agents` | 9,874 / 12,172 | **8,187 / 9,935** | −17% / −18% |
  | `mcp` | 3,345 / 4,923 | **2,870 / 4,276** | −14% / −13% |
  | `approvals_post` | 2,441 / 3,162 | **2,343 / 2,968** | −4% / −6% |
  | `get_crew` | 2,591 / 3,724 | **2,492 / 3,537** | −4% / −5% |
  | `definitions` | 1,972 / 2,751 | **1,933 / 2,660** | −2% / −3% |

  `route_resolve` (332 → 338–346 across four runs) and `tools_arena` (1,645 →
  1,636–1,648) touch none of this and moved inside their own run-to-run range.

  **The scope rule is "a literal on a per-item path", not "a literal".** The
  tree has 338 `str_from_a(a, "…")` sites over 237 distinct strings; this
  changes the ones a loop body or an unconditional envelope reaches, and leaves
  every error *message* inline — those are built at most once per request, and
  only for a request that already failed. `AGN_JK_ERROR` is the one failure-path
  exception, because the *key* is built for every error response and the
  unauthenticated 404 scan controls that rate.

  This is still not the constant-return hoist `state.md` declines: that was 149
  sites judged on bytes, for 2.5%, against 121 new symbols.

  Placement follows Cyrius's single-pass resolution: shared vocabulary lives in
  `core/json.cyr` and `server/routes/mod.cyr`, the first include of each tier,
  because a global defined beside its first user is invisible to any module
  included earlier. One literal gets exactly one `Str` — `crew.cyr`'s
  `AGN_JK_CSTATUS` was a second `"status"` and is folded into `AGN_JK_STATUS`,
  and `mcp.cyr`'s `AGN_JV_TEXT` aliases `AGN_JK_TEXT` rather than allocating a
  second `"text"`.

  Pinned by pointer identity, which is the only exact assertion available here —
  a re-minted spelling is 16 bytes and invisible to any byte bound.
  `_t_wire_values_are_hoisted` asserts the built value *is* the global, that
  five wire lookups leave `arena_used` at 0, and that the crew status, the task
  status and the agent state all answer the **same** `"completed"`. Six
  mutations, six caught — including two where the spelling stays correct and
  only the sharing breaks.

- **`GET /api/v1/crews/{id}` 3,178 → 2,634 ns (−17%), and every serialising
  route gained with it.** The JSON keys are minted once instead of per object.

  Decomposed first, because the route's cost was not where it looked:

  | part | ns | share |
  |---|---|---|
  | `agnosai_crew_state_to_value_a` | 1,661 | **52%** |
  | dispatch, response struct, auth | ~718 | 23% |
  | `agnosai_route_resolve_a` | 347 | 11% |
  | `agnosai_orchestrator_crew` (mutex + map_get) | 233 | 7% |
  | `agnosai_uuid_is_valid` | 219 | 7% |

  Inside the serialiser, `bayan_json_v_obj_set_a` is already minimal — a pair
  and a `vec_push`, no duplicate scan. What cost was the **key**: a
  `str_from_a("crew_id")` per call, ~32 ns and a 16-byte header each. Measured
  directly, four sets ran 430 ns with keys allocated against **314 hoisted**.

  Fifteen `AGN_JK_*` globals across `core/crew.cyr` and `core/task.cyr` now hold
  them, minted once at startup over static literals — process-lifetime, so safe
  to share across threads and arenas.
  `agnosai_crew_state_to_value_a` **1,661 → 1,216 ns (−27%)**.

  | route | before | after |
  |---|---|---|
  | `route_get_crew_arena` | 3,178 | **2,634** |
  | `route_get_crew_global` | 4,353 | **3,744** |
  | `route_dashboard_crews_arena` | 7,806 | **7,064** |
  | `route_definitions_arena` | 2,268 | **2,026** |

  ⚠ **This is not the constant-return hoist state.md declines.** That verdict
  covered 149 `return str_from("lit")` sites worth 2.5% of *bytes* against 121
  new symbols. These are fifteen keys on the hottest serialisers in the tree,
  measured in *time*, and every route that renders a crew, a task result or an
  agent pays them.

  Also in the same pass, both smaller and both without design questions:

  - **`_agnosai_uuid_scan` inlines its hex decode** — 32 calls to
    `_agnosai_hex_value` per validation, which had no other caller, so there is
    still one decoder. 219 → 192 ns.
  - **`_agnosai_map_to_value_a` stops once every live entry is out.** A slot
    walk is over *capacity*: a task result's metadata is one entry in a 16-slot
    map. Measured 195 → 191 ns — **within noise**, kept because it is correct
    and cannot hurt, not because it paid.

  **5 mutations applied, 5 caught — after the assertion was replaced.** A byte
  bound on arena usage (1,488 baseline, 1,600 threshold) caught a wholesale
  regression but **not a single re-allocated key**, which is 16 bytes and
  invisible at any usable threshold. The test now asserts **pointer identity** —
  the key the built object carries either *is* the global or it is not — which
  is exact, needs no calibration, and catches all three single-key mutations
  including the one nested inside `core/task.cyr`.

- **A crew run builds no event payloads when nobody is subscribed:
  `orch_crew_runner`'s own cost drops 9,360 → 6,088 bytes for a four-task crew
  (−35%).**

  `_agnosai_crew_emit` already returned early with no bus attached — but the
  caller had built the payload by then, and `agnosai_event_sender_send` with
  zero subscribers takes the mutex, iterates nothing and drops it. The two
  per-task payloads measure **344 + 304 = 648 bytes**, plus the crew-level
  `crew_started` and `crew_completed` objects.

  **Zero subscribers is the normal state**, not an edge case: a client attaches
  to `/api/v1/crews/{id}/stream` only when someone is watching that particular
  crew. `_agnosai_crew_wants_events` checks the receiver count once per run and
  guards all four construction sites.

  **Nothing observable changes.** With zero subscribers the payload is discarded
  either way. A subscriber attaching between the check and the send would miss
  that one event — which is already the contract: subscriptions are
  `chan_lossy`, a slow client is told it `Lagged` rather than served a backlog,
  and a client attaching mid-crew never receives what preceded it. The oracle
  also builds its `serde_json::json!` payload before checking `event_tx`, so
  this is a divergence in *when the work happens*, not in what a client sees.

  **The decomposition corrected an earlier figure of mine.** I had reported
  `crew_runner`'s residual as "~14 KB". Measuring the spec construction
  separately shows a four-task run at 13,832 B is **4,472 B of building the
  spec** — the caller's, and in production it comes from the request parse — and
  **9,360 B of `crew_runner`'s own**. The method that found it is the same one
  that corrected the "97% transient" claim: measure the parts, never subtract a
  serialised size from an allocation figure.

  3 mutations applied, 2 caught: breaking the guard loses events the existing
  subscriber test already requires, and removing the subscriber check fails the
  new allocation comparison. ⚠ **Un-guarding a single one of the four sites is
  not caught** — it moves both arms of the comparison toward each other without
  crossing. Catching it needs an absolute bound that would need re-calibrating
  whenever a payload changes shape; the test says so rather than leaving it as a
  gap to be discovered.

  `orch_crew_runner` 192 → **193** assertions.

  ⚠ **A benchmark row in this release is a slow run, not a regression.**
  `route_get_crew_arena` recorded 4,471 ns against a 3,126–3,883 band, and
  `route_get_crew_global` 5,474 against 4,231–5,244. Three consecutive
  re-measurements give **3,190 / 3,232 / 3,212** and **4,494 / 4,519 / 4,546** —
  both inside band. `conv_buffer_push_sliding_32`, in a module nothing here
  touches, moved with them, which is what prompted the re-run. The CSV row
  stands as measured because it is a log; this is the note that keeps it from
  being read as a regression.

- **B3: every bare `str_from` that a loop actually *repeats* is gone — 27 → 3,
  and the 3 are error `return`s that execute at most once.**

  The roadmap carried "~49 in-loop `str_from` hoists" from a hand count. A
  brace-tracking scan puts it at **46**, close enough that the estimate held —
  but it splits into two classes that want different treatment, and B2 is what
  separated them:

  | | count | what it costs |
  |---|---|---|
  | bare `str_from` in a loop | **27** | 16 B on the **no-free global bump**, per iteration, forever |
  | `str_from_a` in a loop | 19 | arena bytes, reclaimed at the next `reset_via` |

  Only the first is a leak. **24 of the 27 are fixed.** The other three sit
  inside loops but on `return` paths — a malformed OCI image name
  (`sandbox/oci.cyr:250-251`) and the DAG-deadlock error
  (`crew_runner.cyr:990`) — so they run once and hoisting them would move an
  allocation off the error path onto the hot one. Left deliberately; a scan for
  "`str_from` inside a loop" will keep finding them, and this is why.

  The 19 arena-backed ones are left too, and the distinction is now recorded
  rather than implied.

  Fixed, by where they were:

  - **`orchestrator/crew_runner` (11)** — three metadata keys per task *result*
    in `_agnosai_crew_build_profile`, two more in `_agnosai_crew_record_metrics`,
    the two event names in both the sequential loop and the concurrent wave, and
    one constant in the output-validation retry loop. A 4-task run drops
    **26,296 → 26,024 B** and an 8-task run **23,128 → 22,472** — ~82 B per
    task, scaling with task count.
  - **`server/routes/sse` (6)** — five on the lag/error arm, and one that
    matters much more: `_agnosai_sse_event_json(fa, e, str_from(""))` runs
    **once per streamed event** on a connection that may live for the whole
    crew. Every other allocation in that loop was already threaded onto the
    per-request arena and reset each iteration; this one was not, so it was the
    single site in the SSE path that compounded without bound.
  - **`tools/builtin/security_audit` (6)** — two keys per missing header, four
    per vulnerability.
  - **`sandbox/oci` (4)** — one flag per env pair and per volume in the
    argv builder.

  ⚠ **A single-iteration loop gets marginally worse** (+16 B), because the
  hoist pays the same allocation once whether the loop runs or not. Measured: a
  1-task crew run went 7,336 → 7,352. That is the correct trade — the cost is
  constant while the saving scales — but it is worth stating rather than
  implying the change is free everywhere.

- **The audit hashing path builds into a scratch arena: a four-task crew run
  drops 33,008 → 26,296 bytes (−20%), and a record costs 2,432 → 496 bytes on
  the global bump.**

  `_agnosai_audit_entry_hash` builds a whole JSON tree and serialises it purely
  to feed the digest, then discards both — and `agnosai_audit_record` calls it
  **twice** once the chain is at capacity (the new entry, plus re-anchoring the
  evicted one). `_agnosai_audit_sign` adds two builders and a 32-byte mac. None
  of it outlives the call; only the two hash strings do.

  Measured by decomposition — switching the audit chain and event bus off
  independently — the audit path was **~18 KB of a 33 KB four-task run**, the
  largest single consumer. Per crew run:

  | configuration | before | after |
  |---|---|---|
  | 4 tasks, audit + events | 33,008 | **26,296** |
  | 4 tasks, audit only | 32,544 | **25,832** |
  | 4 tasks, neither | 14,096 | 14,104 |
  | per record, global-bump cost | 2,432 | **496** |

  `audit_record` latency is unchanged at 28.3 µs — SHA-256 and HMAC dominate, so
  this was never about time.

  **Three design constraints, each found the hard way:**

  1. **The scratch is a parameter, not a thread-local.** It has to be
     per-thread — `_agnosai_crew_run_parallel` and `_agnosai_crew_run_dag`
     record from real OS threads, and a shared one would have them reset each
     other's buffers mid-hash, silently corrupting a tamper-evident log. But
     **`thread_local_get` faults on the main thread**, which has no TLS block
     unless `thread_local_init` is called, and calling that on a *worker* would
     orphan the block `thread_create` already installed — taking sandhi's
     request-arena slot with it. The first implementation used a thread-local
     and segfaulted immediately.

  2. **An arena costs its capacity permanently, so it must be created lazily.**
     The backing chunk comes from the no-free global bump. Creating one
     unconditionally per crew run made an *audit-less* run **4.2 KB worse**
     rather than better — the whole point is to amortise that cost over many
     entries, which cannot happen when there are none. It is now created only
     when a chain is attached, and runs without one are byte-for-byte unchanged
     (+8 B for the struct field).

  3. **1 KiB initial chunk, chosen by measurement**: 512 B → 26,344 · **1,024 B
     → 26,296** · 2,048 B → 27,304 · 4,096 B → 27,288. Below 1 KiB the arena
     grows an extra time and pays for a second chunk; above it the slack is dead
     weight.

  **Parallel and DAG modes keep the global-allocator fallback, and it turns out
  nothing is owed there.** They do not audit per task at all —
  `_agnosai_crew_audit_task` is called only from `_agnosai_crew_run_sequential`,
  and the oracle has exactly one `audit_record` call site, in its own
  `run_sequential` (`rust-old/src/orchestrator/crew_runner.rs:294`). So this is
  **parity, not a gap**, and there is no per-worker scratch to write. The
  `AGN_CR_SCRATCH`-stays-0 path is kept because the runner genuinely is shared
  across those workers — if they ever gain a per-task audit, a scratch read off
  it would be reset mid-hash by a sibling — but it is belt-and-braces today.

  **5 mutations applied, 5 caught — and a ratio threshold caught none of them.**
  Baseline 496 B; un-threading the mac buffer 528, the sign builder 584, the
  hash object 672, the serialise 1,144, against a global arm of 2,432. Every one
  of those clears `scratch * 2 < global` and even `* 4`. The bound is absolute
  at 528 with 32 bytes of headroom — all there is, since the smallest transient
  allocation on the path is that 32-byte mac — and the test says so, along with
  what to do when a future change trips it.

  Also asserted: **both chains still verify**. Hashing has to stay byte-identical
  through the scratch or every signature changes. And the signature is pinned at
  64 hex chars, because it is written into `str_builder_new_a`'s 64-byte inline
  buffer and **`str_builder_putc` has no `_a` form** — a longer digest would grow
  that builder on the global allocator regardless of the scratch.

  `orch_audit` 64 → **70** assertions.

### Performance

- **cyrius 6.5.9's three-state mutex: agnosai changed nothing and got 15–77%
  across the board.** This is the payoff on a number that was honestly
  attributed rather than worked around.

  `lib/sync.cyr`'s two-state mutex called `FUTEX_WAKE` on every release whether
  or not a waiter was parked — 394 ns per uncontended lock/unlock pair against
  46 ns for a scratch build with that line deleted. agnosai filed it on
  2026-07-29 with a repro, worked around nothing, and state.md recorded the
  prediction: *"a stdlib fix will show up as a straight improvement rather than
  needing any change on this side."* 6.5.9 took it to 48 ns.

  | benchmark | 6.5.8 | 6.5.9 |
  |---|---|---|
  | `tool_registry_get` | 512 ns | **115 ns** (−77%) |
  | `event_send_evicting` | 2,384 ns | **933 ns** (−61%) |
  | `event_round_trip_1_sub` | 1,982 ns | **908 ns** (−54%) |
  | `event_fanout_64_subs` | 100.6 µs | **53.4 µs** (−47%) |
  | `route_dashboard_crews_arena` | 10,950 ns | **6,887 ns** (−37%) |
  | `pubsub_publish_4_patterns` | 5,891 ns | **4,505 ns** (−24%) |
  | `plan_cache_get_hit` | 2,149 ns | **1,716 ns** (−20%) |

  Every route arm gained 15–37%. The registry lookup is a bare lock plus a hash,
  which is why it moved most.

  **Two conclusions in state.md were rewritten rather than left standing**: the
  `chan_try_send`/`chan_try_recv` figure of "about four mutex pairs" is no
  longer the right arithmetic and is flagged for re-measure, and the
  stalled-SSE-client reading — `event_send_evicting` against
  `event_round_trip_1_sub` — now holds with more margin but was mutex-dominated,
  so the old numbers should not be quoted.

### Changed

- **The arena spill wrapper is deleted; 6.5.9 ships it as a policy.** The
  hand-rolled `_agnosai_arena_or_global_alloc` / `_realloc` and the per-worker
  thread-local that cached them lasted exactly one day. agnosai filed
  `2026-08-06-arena-is-fixed-capacity-and-answers-0-so-unbounded-work-cannot-use-one.md`
  and 6.5.9 answered it with an exhaustion *policy* on the arena itself —
  `ARENA_FULL_SPILL` is what the wrapper did, and `ARENA_FULL_GROW` is the thing
  it could not do at all.

  `agnosai_spill_arena` is now three lines over `arena_allocator_set_on_full`,
  and `_agnosai_spill_for` sets the policy on sandhi's own request arena rather
  than wrapping it — idempotent, so the thread-local went too.

  **SPILL rather than GROW, deliberately.** A request arena wants a bounded
  per-worker footprint, and GROW retains its chunks across `arena_reset` — a
  worker would converge on its worst-ever request and hold that forever, across
  100 workers. The test now asserts `arena_capacity_total` is unchanged as well
  as that the arena filled, so **swapping the policy to GROW fails**, which is
  how that intent is pinned rather than merely commented.

  **6.5.9 is the floor for `server/serve.cyr`** — against 6.5.8
  `arena_allocator_set_on_full` does not exist and the module will not compile,
  which is the right failure mode for a change whose silent one is a segfault.

  3 mutations applied, 3 caught: no policy and explicit `ARENA_FULL_NULL` both
  reproduce the segfault; `ARENA_FULL_GROW` fails the footprint assertion.

### Fixed

- **The per-request arena was a cliff: threading the routes turned an unbounded
  leak into a segfault, and 200 registered crews were enough to hit it.**

  `arena_alloc` answers **0** when it cannot fit a request — it does not grow,
  and the stdlib ships no chunked or growable arena. That was harmless while
  every handler allocated from the no-free global bump: a large response was a
  leak, never a fault. Threading the routes onto a fixed 64 KiB per-request
  arena inverted it, because **nothing in `bayan_json_v_*`, `str_from_a` or
  `vec_push_a` checks its allocator's answer** — an exhausted arena hands out 0
  and the next store takes down the worker.

  **Measured, not theorised:** `GET /api/v1/dashboard/crews` with 200 crews
  registered segfaults through a 64 KiB arena (exit 139).
  `AGNOSAI_MAX_RETAINED_CREWS` is **1,000**, so this is an ordinary operating
  condition rather than an attack — and `GET /api/v1/crews/{id}` on a long crew
  and `GET /api/v1/tools` with many tools have the same shape.

  **This was introduced by the B2 threading work in this same release**, which is
  why it is filed as Fixed rather than as a property of the design: the routes
  went from "leaks a lot" to "crashes", and no measurement in the suite covered
  the ceiling because every fixture was small.

  `agnosai_spill_arena` serves from the arena and falls back to the global bump
  **per allocation**, so the ordinary case keeps the whole win and only the
  overflow costs what it used to. `agnosai_serve_handler` wraps sandhi's own
  request arena in one, cached per worker in a thread-local — sandhi still owns
  the arena and still resets it between requests; this changes only what happens
  at the ceiling.

  The trade is stated rather than hidden: bytes that spill are global-bump bytes
  and are not reclaimed. That is exactly the pre-threading cost, applied only to
  the overflow. **Degrade to the old behaviour rather than fault.**

  Pinned from both sides — the 200-crew render now completes with all 200
  objects present **and** the arena is asserted to have reached its ceiling, so
  the fallback is what carried it rather than a response that happened to fit.
  A second assertion holds the win: a response that fits still charges the
  global bump **nothing**. Both mutations — removing the fallback, or having it
  answer 0 — reproduce the segfault.

  `server_serve` 184 → **189** assertions.

### Security

- **`agnosai_audit_record` now owns the strings it keeps, closing the class
  rather than relying on every caller to.**

  The chain is process-lifetime and its callers are not: both of them
  (`_agnosai_orch_audit` and `crew_runner`'s equivalent) pass strings that
  originate in a request body, and the request path now parses onto a
  per-request arena. `event`, `level`, `message`, `provider` and `model` were
  **stored by reference** — so one caller passing a borrowed message would leave
  a **tamper-evident log holding reclaimed bytes**: entries that silently
  rewrite themselves, which is the worst place in this system for that.

  Nothing was broken — every caller happened to pass an owned Str, and the
  preceding bites made sure of it. But that is a property a log should not
  depend on one call site at a time, and it is the same reasoning
  `server_state`'s `definition_insert` already applies to its key. This is the
  item the previous entry named as a decision rather than an oversight; it is
  now done.

  `_agnosai_audit_str_own` passes 0 through, which is what `provider` and
  `model` carry today, so the guard is contract rather than defensive noise.

  ⚠ **`metadata` is the exception and remains stored by reference.** It is a
  bayan value tree and **bayan ships no deep-copy primitive**; a
  `build`-then-`parse` round trip would be one, at the cost of a full serialise
  per audit record on the crew hot path. The contract therefore stands for
  metadata alone — pass a tree that outlives the chain — and both callers build
  theirs with a bare `bayan_json_v_obj_new()`, which does. Stated in the
  function header so the narrowed contract is visible at the call site.

  **The clone is free at this scale**: `audit_record` 29,512 ns against a
  28,335–29,785 ns band over the preceding seven runs — the SHA-256 chain hash
  and signature dominate completely.

  **4 mutations applied, 4 caught**, three of them by segfault: storing the
  message, the event or the provider by reference fails the
  survive-the-scribble assertions, and removing the 0-guard crashes on the
  `provider`/`model` path both callers actually use. `orch_audit` 58 → **64**
  assertions.

  ⚠ My first version of the test asserted `agnosai_audit_verify(c) == 1`. **0 is
  valid** — the port's error convention, which every other assertion in that
  file already used.

### Performance

- **`POST /api/v1/a2a/receive` 17,192 → 15,624 bytes per request — the last
  write route, and the whole request path is now threaded.**

  `agnosai_a2a_req_from_value` borrowed the task id, the description and the
  four optional strings from the parse tree. The description reaches the
  registered `CrewState` as a task result's output and the task id reaches the
  audit trail through the crew name, so both outlive the request. Both are
  cloned now, and `create`-style two-allocator wiring applies: parse tree and
  response in the arena, the request itself from `default_alloc()`.

  `metadata` is the one member still pointing into the parse tree, and
  deliberately — it is re-serialised for the 64 KiB size check and never
  retained.

  As with `create_crew`, the reduction is small because the bulk is the crew
  *execution* this route kicks off, which is registry state and must not move.

  **A mutation corrected the source comment.** I had written that the crew-name
  builder "stays global" and pointed at `str_builder_new`; moving that to the
  arena changes nothing, because **`str_builder_build` is what allocates the
  finished Str** and a bare `build` yields a global one however the builder was
  created. Moving `str_builder_build` fails immediately. The comment now names
  the right call.

  3 mutations applied, 3 caught once aimed correctly.
  `server_routes_a2a` 72 → **83** assertions.

  New `_a` forms: `agnosai_a2a_req_new`, `agnosai_a2a_req_from_value`,
  `_agnosai_a2a_opt_str`, `_agnosai_a2a_failed`, `agnosai_route_a2a_receive`.

  **Every route in the table is now threaded**, and the residuals are all
  retained state rather than garbage: 0 B for the seven reads plus `/mcp` and
  `/approvals`, 392 B for a stored agent definition, and the crew-execution
  floors on `crews` and `a2a`.

  ⚠ **Left standing, and worth knowing:** `agnosai_audit_record` stores its
  `message` **without cloning**. Every caller now passes an owned Str, so
  nothing is wrong today — but that is a contract held by convention on a
  tamper-evident log, and a future caller passing a borrowed message
  reintroduces this whole class silently. Cloning inside `audit_record` would
  close it at the boundary.

- **The crew request deserialisers clone too — `POST /api/v1/crews` 21,184 →
  17,048 bytes per request (−19.5%). The thing that was actually at risk was the
  audit chain.**

  `agnosai_crew_req_from_value` borrowed the crew name and `process` from the
  parse tree, and `agnosai_task_req_from_value` borrowed each task's
  `description` and `expected_output`. Both now clone into the allocator they
  are given, and `create_crew_a` hands them `default_alloc()` while parsing and
  responding in the request arena — the same two-allocator shape as
  `create_definition`.

  **The reduction is modest and the floor is the point.** Most of what this
  route allocates is the crew *execution* — task results accumulated by
  `crew_runner` and held in the orchestrator registry — which is retained state,
  not per-request garbage. Only the parse tree and the response move. A route
  that suddenly dropped to near-zero here would mean retained crew state had
  been put in an arena, which is the corruption the boundary exists to prevent,
  so the assertion has a floor under it as well as a ceiling.

  **What retains the borrowed strings is not what I first assumed, and the
  mutations are what said so.** `CrewState` holds a *minted* UUID, a status,
  results and a profile — nothing from the request. Asserting on
  `agnosai_crew_state_crew_id` therefore survived every mutation. The real paths
  are two:

  - **the audit chain.** `_agnosai_orch_register` and `_agnosai_orch_finish`
    pass `agnosai_crew_name(spec)` as the audit **message**, and
    `agnosai_audit_record` stores it **without cloning** into a chain that lives
    in `AppState`. A tamper-evident log whose entries silently rewrite
    themselves is a worse outcome than most.
  - **the task result.** On the placeholder path `crew_runner` makes the task
    description the result's *output* (`crew_runner.cyr:460`) and audits it
    (`:772`), and results live in the registered `CrewState`.

  Asserting only on the crew name left `agnosai_task_req_from_value`'s clone
  unpinned; a mutation found that too. The test now checks both.

  New `_a` forms with bare wrappers: `agnosai_crew_req_new`,
  `agnosai_task_req_new`, `agnosai_crew_req_from_value`,
  `agnosai_task_req_from_value`, `agnosai_route_create_crew`,
  `_agnosai_crew_req_fields`, `_agnosai_task_req_fields`.

  **Also corrected: an earlier entry named `agnosai_crew_from_value` as the
  blocker.** That was inferred from the name. It deserialises a *persisted*
  crew, requires an `id` no request carries, and **has no caller in `src/` at
  all**. The live borrow was always in the request deserialisers.

  6 mutations applied, 5 caught; the sixth — forcing the nested agents onto the
  global allocator — survives correctly, since the agent is still *owned*, just
  from a different arena. `server_routes_crews` 124 → **141** assertions.

  ⚠ The first version of the new test **segfaulted**, and for its own reason
  rather than the code's: it read the response body after `reset_via`, and the
  response lives in the arena. Reading a threaded route's result after releasing
  its arena is a use-after-free on the *test's* side.

- **`agnosai_agent_from_value_a` clones what it keeps, which unblocks
  `POST /api/v1/agents/definitions`: 2,280 → 392 bytes per request (−83%).**

  The previous entry recorded why three write routes could not be threaded:
  `agnosai_agent_from_value` stored `bayan_json_v_str(key_v)` and its siblings
  **without cloning**, so a definition kept in `AppState.definitions` pointed
  into the parsed request body. That was invisible while the parse tree lived on
  the no-free global bump and would have become silent corruption on an arena.
  This is the fix that entry said was owed — a deep copy at the retention
  boundary, not a permanently un-threaded route.

  `agnosai_agent_from_value_a(al, v)` clones every Str into `al`, so the caller
  chooses the lifetime:

  - `agnosai_route_create_definition_a` passes **`default_alloc()`** for the
    definition while parsing the body and building the response in the request
    arena — two allocators in one function, deliberately;
  - anything that uses an agent and drops it can pass the arena instead.

  **392 B is the retained definition itself and cannot go lower**, which is the
  point: what remains on the global bump is exactly the object the route exists
  to keep. The assertion is bounded on both sides — a residual that stopped
  shrinking would mean the parse tree had drifted back to the global allocator.

  New `_a` forms, with bare wrappers: `agnosai_agent_new`,
  `agnosai_agent_from_value`, `agnosai_hw_requirement_new`,
  `agnosai_hw_requirement_from_value`. The last borrows nothing from its value —
  both of its string members become enum ints through
  `agnosai_accelerator_type_from_wire` — so its allocator covers only its own
  struct and vec.

  **The hazard test is inverted rather than deleted.** It used to assert a
  stored definition's name was *destroyed* after the arena it parsed from was
  released and scribbled over; it now asserts the name, key, role and goal all
  **survive** that. Its own comment predicted this ("if a future change
  deep-copies at the retention boundary, this test fails and should be replaced
  by its opposite"). A second test drives the whole route through an arena, to
  catch the wiring rather than the two calls in isolation.

  **4 mutations applied, 4 caught.** Re-borrowing the name or the key fails the
  survive-the-scribble assertions; allocating the definition from the request
  arena **segfaults** the suite (exit 139 — a failed suite with no `FAIL:` line,
  which is the documented crash signature); un-threading the parse fails the
  byte measurement in `server_serve`.

  `server_routes_agents` 45 → **53** assertions.

  Still owed, and now with a proven shape to follow. **The blocker is
  `agnosai_crew_req_from_value` and `agnosai_task_req_from_value`, not
  `agnosai_crew_from_value`** — an earlier draft of this entry named the last
  one from its name alone, and it has no caller in `src/` at all; it
  deserialises a *persisted* crew and requires an `id` the request shape never
  carries. The live borrow is the crew name and `process` in the request
  deserialiser, plus three Strs per task, all of which reach the orchestrator
  registry through `run_crew`. The agents inside a crew request are already
  owned, since they go through `agnosai_agent_from_value`.

- **The write routes: two reach zero, and three must not — the deserialisers
  borrow the parse tree into process-lifetime state.**

  A body-carrying route splits in two, and only one half is safely threadable.
  That distinction does not exist on the read path and is the substance of this
  bite.

  | route | B/req before | B/req after | µs before | µs after |
  |---|---|---|---|---|
  | `POST /mcp` | 3,224 | **0** | 5.618 | **3.808** (−32%) |
  | `POST /api/v1/approvals` | 1,352 | **0** | 3.731 | **2.983** (−20%) |

  Both retain nothing — `approvals` uses `task_id` as a `map_get` key and sends
  an int through a channel; `/mcp` executes and returns. So their parse trees go
  in the arena with the JSON-RPC envelope, every tool schema behind
  `tools/list`, the `deny_unknown_fields` allow-list, and the response.

  **The other three are deliberately un-threaded, and this is a correctness
  boundary rather than unfinished work.** `agnosai_agent_from_value` takes
  `bayan_json_v_str(key_v)` and its siblings **without cloning**, and the
  definition is then stored in `AppState.definitions`, which is
  process-lifetime. So a stored definition points *into the parsed request
  body*. Threading `bayan_json_v_parse_buf` there would have `reset_via` reclaim
  it at the end of the request, and the next request would be handed the same
  bytes — **a stored definition's name would silently become whatever the next
  caller posted.** `POST /api/v1/crews` and `POST /api/v1/a2a/receive` have the
  identical shape through `agnosai_crew_req_from_value` /
  `agnosai_task_req_from_value` and the orchestrator registry.

  **So the current code is correct only because the global allocator never
  frees**, and nothing stated that. `server_state`'s `definition_insert` had
  seen half of it — it `str_clone`s the *key*, with the comment "the caller's
  Str may be borrowed from a request buffer that does not outlive the handler" —
  and the value was left borrowed.

  It is pinned rather than described. `server_routes_agents` parses a definition
  through an arena, stores it, releases the arena, scribbles over it, and
  asserts the stored name is **destroyed**. Two mutations kill that test:
  making `from_value` `str_clone` (the name survives — which is what proves the
  test measures borrowing, and what the eventual fix will look like), and
  dropping the scribble (reset alone leaves the bytes intact). `server_serve`
  asserts the same boundary from the other side: `create_definition`'s arena arm
  must stay ≈ its global arm, so "thread them for consistency" fails in the
  suite rather than in production.

  **The fix is to deep-copy at the retention boundary**, not to leave the routes
  un-threaded forever. Owed under B2.

  New `_a` forms: `agnosai_route_submit_approval`, `agnosai_route_mcp`,
  `agnosai_route_fields`, `agnosai_route_field`, and the twelve internal
  `_agnosai_mcp_*` builders. The two MCP logging helpers keep their bare shape —
  they allocate nothing, so an allocator parameter would be noise on a hot guard.

  **9 mutations applied, 9 caught**, two of them only after the measurement was
  fixed:

  - `str_builder_add_str` un-threaded **passed**, because the mutation landed on
    the `delivered` branch and the fixture could not reach it: a delivered
    approval is *consumed*, so a 32-iteration loop takes that path once and the
    other 31 times falls through. `_agnosai_route_approval_message_a` is now
    measured directly on both branches.
  - Reverting `add_cstr_a` to `add_cstr` for `"Approved"` still passes, and
    correctly: at seventeen bytes the builder has not grown, and only the call
    that *triggers growth* allocates. Recorded in the source so the next reader
    does not mistake the threading there for decoration.

  `server_serve` 164 → **178** assertions; `server_routes_agents` 41 → **45**.
  Four new benchmark rows.

- **The tool vtable passes the allocator, and with it `/api/v1/tools` reaches
  zero: 1,720 → 0 bytes per request. Every GET read route now charges the
  global bump literally nothing.**

  `/api/v1/tools` sat at a floor through three bites — 7,384 → 1,696 → 320 →
  288 — and the floor was never the routes or registry tier.
  `agnosai_tool_schema` called the tool's own `schema_fp`, which rebuilds its
  schema and every parameter under it on each call, and the vtable passed no
  allocator. Nothing above it could reach that allocation.

  `schema_fp` is now `fn(a, ctx)` — **allocator first**, a change to the
  calling convention rather than an addition to it — and all **fourteen**
  implementors thread it. New `_a` forms with bare wrappers:
  `agnosai_param_schema_new`, `agnosai_tool_schema_new`,
  `agnosai_tool_schema_with_param`, `agnosai_tool_schema_param`,
  `agnosai_tool_schema`.

  **This is not an API break, and the reason is worth stating rather than
  assuming**: agnosai ships no `[lib]` block and no `dist/` bundle — `bins =
  ["agnosai"]` is the whole of it — so every implementor of the convention is
  in this tree and there is no external caller to break. Consumers reach tools
  over HTTP and MCP, not by linking and registering one.

  The final state of the read routes, bytes charged to the global bump per
  request when served through a per-request arena:

  | route | at the start of B2 | now |
  |---|---|---|
  | `GET /api/v1/dashboard/agents` | 4,368 | **0** |
  | `GET /api/v1/dashboard/crews` | 4,160 | **0** |
  | `GET /api/v1/crews/{id}` | 2,352 | **0** |
  | `GET /api/v1/tools` | 1,720 | **0** |
  | `GET /api/v1/approvals` | 576 | **0** |
  | `GET /api/v1/agents/definitions` | 384 | **0** |
  | `GET /api/v1/crews/{unknown}` (404) | 320 | **0** |

  `route_tools_arena` across the sequence: 3,074 → 2,344 → 2,259 → 2,229 →
  **2,168 ns**.

  **The assertion on this route was a bound with slack for three bites** — 2x,
  then 3x, then 5x — and the 2x version passed both the threaded and the
  un-threaded case, so it asserted nothing at all. It is `== 0` now, and there
  is no slack in that. **6 mutations applied, 6 caught.**

  `server_serve` 163 → **164** assertions.

  **This shipped a regression that per-suite verification missed, and the
  whole-tree run caught.** `callptr` does not check arity: two test tools in
  `tools_native.tcyr` still declared `fn(ctx)` and **compiled and passed
  71/71**, with `ctx` silently receiving the allocator and the real ctx
  dropped — invisible in a schema that ignores `ctx`. The detectable half was a
  direct call, `_agnosai_delegate_schema(0)`, which then passed 0 as the
  *allocator* into `alloc_via` and segfaulted: a failed suite with no `FAIL:`
  line. Mutation-testing against `server_serve` and `tools_native` showed both
  green. Recorded as standing rule 9 — when a signature reached through
  `callptr` changes, grep for every implementor and direct caller by name,
  because the build will not.

  Also moved on the same run, in modules nothing here touched:
  `qlearner_best_action_1000_state_actions` 1,253 → 1,390 ns and
  `select_nth_100k` 4.919 → 5.337 ms, both just above their recent bands, and
  three unrelated `*_global` route arms all at +8.5%. A uniform shift across
  untouched code reads as a slower run rather than a regression; recorded
  rather than explained away.

- **`agnosai_uuid_is_valid` — every GET read route except `/api/v1/tools` now
  costs the global bump literally nothing, and a rejected parse stops leaking.**

  With the router threaded, the last non-zero read route was `/api/v1/crews/{id}`
  at 16 bytes, and the residual was `agnosai_uuid_parse`: it allocates a 16-byte
  buffer for the decoded UUID, and **all five of its callers in `src/` threw
  that buffer away.** Every one was `if (agnosai_uuid_parse(x) == 0)` — a
  validity test that never wanted the bytes (`routes/crews.cyr` ×2,
  `routes/approval.cyr`, `serve.cyr`). `agnosai_uuid_is_valid` is that test
  without the buffer.

  | route | B/req before | B/req after |
  |---|---|---|
  | `GET /api/v1/crews/{id}` | 2,352 | **0** |
  | `GET /api/v1/crews/{unknown}` (404) | 320 | **0** |

  Both arms, because both validate the same id — and the 404 is the
  unauthenticated one.

  **The rejection path was also leaking, and that half is security-relevant.**
  `agnosai_uuid_parse` allocated its buffer *before* validating and returned 0
  from inside the loop, so every malformed id leaked 16 bytes with nothing to
  reclaim them on a no-free bump. That is reachable through
  `agnosai_uuid_canonical`, which the `*_from_json` deserialisers and
  `routes/sse.cyr` call on attacker-controlled input — a request body full of
  malformed ids leaked 16 bytes each, unauthenticated. It now decodes into a
  stack buffer and allocates only on success.

  **The obvious spelling of that fix was measured and rejected.** Validating
  with one scan and then decoding with a second is the clean-looking version and
  costs **258 → 472 ns (+83%)** — `agnosai_uuid_canonical` runs on every id in a
  deserialised crew, so that is not free. One scan into a `var tmp[16]` plus a
  16-byte `memcpy` gives the same guarantee at **258 → 275 ns (+6.6%)**.
  `route_get_crew_arena` 3,821 → 3,621 ns (−5.2%).

  `agnosai_uuid_is_valid` and `agnosai_uuid_parse` share `_agnosai_uuid_scan`,
  so they cannot drift on what they accept — which matters because the routes
  decide **422-vs-404** on the validator where the oracle's `Path<Uuid>`
  extractor decided it on the parser. Eleven inputs assert the two agree.

  The scratch buffer is `var tmp[16]`, not `var tmp[AGNOSAI_UUID_BYTES]`: an
  array size must be a compile-time literal or an enum constant, and that name
  is a `var`. `tests/id.tcyr` asserts the two agree so the duplication cannot
  drift silently — **the first attempt at this claimed the constant worked**,
  because the check grepped the build output for errors without verifying a
  binary had been produced, and ran a stale one.

  **5 mutations applied, 5 caught.** `id` 41 → **65** assertions.

  Remaining, and the only read route not at zero: **`/api/v1/tools` at 288 B**,
  the per-tool `schema_fp` build. Structural until the tool vtable takes an
  allocator parameter.

- **The router's own path matching: 1.675 µs → 343 ns (−79%), and its 32 bytes
  per request → 0.** `agnosai_route_resolve` was the single most expensive part
  of a cheap request and the *only* part of an arena-threaded read route that
  still allocated. Both are gone.

  It was a flat list: sixteen `_agnosai_path_matches` calls in table order,
  every one starting from byte 0. `/api/v1/dashboard/crews` matched on attempt
  **sixteen**, having re-compared the segments `api` and `v1` twelve times on
  the way, and a request matching nothing paid all sixteen. Now `/api/v1` is
  consumed once and the segment after it selects a group of at most four
  patterns.

  What that bought, per request, on the routes B2 had already threaded:

  | route | B/req before | B/req after | µs before | µs after |
  |---|---|---|---|---|
  | `GET /api/v1/approvals` | 32 | **0** | 2.947 | **1.861** (−37%) |
  | `GET /api/v1/tools` | 320 | **288** | 3.074 | **2.344** (−24%) |
  | `GET /api/v1/agents/definitions` | 32 | **0** | 3.139 | **2.529** (−19%) |
  | `GET /api/v1/dashboard/crews` | 32 | **0** | 11.895 | **10.956** (−8%) |
  | `GET /api/v1/dashboard/agents` | 32 | **0** | 14.639 | **14.048** (−4%) |
  | `GET /api/v1/crews/{id}` | 64 | **16** | 3.957 | **3.821** (−3%) |

  **Four routes now charge the global bump literally nothing** for a request
  served through a per-request arena — handler, router and response struct all
  land in the arena and are freed by one `reset_via`. `/api/v1/approvals` gains
  most in *proportion* because resolve was 57% of it.

  Two residuals remain and neither is the router's:

  - **16 B on any `{id}` route — `agnosai_uuid_parse`.** It allocates a 16-byte
    buffer for the decoded UUID, and **all five of its callers in `src/` throw
    that buffer away**: every one is `if (agnosai_uuid_parse(x) == 0)`, a
    validity test. A request carrying an id pays it on the 404 arm as much as
    the 200 one. Not changed here — it is `src/id.cyr`, not the router.
  - **288 B on `/api/v1/tools`** — the per-tool `schema_fp` build, structural
    until the tool vtable takes an allocator. Unchanged in kind, smaller only
    because the router's 32 B came out of it.

  **The restructure is a filter, not a decision, and that is the safety
  argument.** `_agnosai_seg_is` and `_agnosai_path_prefix_end` choose which
  patterns get *tried*; what a trial *answers* is still a full pattern
  comparison. So neither selector can route a request somewhere it does not
  belong — the worst either can do is waste time. That is not a hopeful
  reading: `_t_resolve_is_equivalent` runs the new resolver against **the flat
  sixteen-attempt table it replaced**, kept verbatim in the test file, and
  requires they agree on id, captured parameter and the 405-vs-404 flag across
  56 paths × 4 methods — and making `_agnosai_seg_is` a bare prefix test
  changes **no answer it produces**, because the resolver simply degenerates
  back into the flat table.

  That property is why the two selectors get their own unit assertions: what
  they protect is the **cost**, not the routing, and the differential cannot
  see cost. Writing those caught an off-by-one in this entry's own first draft
  — `/api/v1` is seven bytes, so the separator is at index 7, and both the test
  and the source comment had said 8.

  **13 mutations applied, 13 caught**, after two rounds of strengthening: four
  on the allocator threading, six on the routing logic, three on the selectors.
  The un-threading of the *captured parameter* Str initially survived
  everything, because all four routes pinned at zero are parameterless — fixed
  by pinning `agnosai_route_resolve_a` on a `{id}` path too.

  Method **0** is in the differential corpus deliberately: `_agnosai_serve_method`
  answers 0 for any verb the table does not map, and that value reaches the
  resolver, where a known path must still answer 405.

  `server_router` 90 → **844** assertions; `server_serve` 158 → **163**.

  Also measured, not attributed: `capability_scorer_record_50caps` 288 → 317 ns.
  Nothing in `learning/` was touched and the module has ranged 270–296 ns across
  seven prior runs, so this sits just outside its band. Binary layout is the
  obvious suspect and is not evidence; recorded rather than explained away.

- **B2: every GET read route now serves from the per-request arena — the six of
  them charge the global bump 32–320 bytes per request instead of 384–4,368,
  and each is 7–21% faster.** Four bites: `llm`, `server/routes` + `server/state`,
  `tools`, and the `orchestrator` group.

  Measured on a fixture of 8 finished crews (each carrying agent metadata), 8
  pending approvals, 1 agent definition and 1 registered tool — global
  allocator against `dispatch_a` with `reset_via` between requests, which is the
  path a sandhi worker takes:

  | route | B/req global | B/req arena | µs global | µs arena |
  |---|---|---|---|---|
  | `GET /api/v1/dashboard/agents` | 4,368 | **32** | 17.110 | **14.639** |
  | `GET /api/v1/dashboard/crews` | 4,160 | **32** | 13.949 | **11.895** |
  | `GET /api/v1/crews/{id}` | 2,368 | **64** | 4.995 | **3.957** |
  | `GET /api/v1/tools` | 1,720 | **320** | 3.734 | **3.074** |
  | `GET /api/v1/approvals` | 576 | **32** | 3.158 | **2.947** |
  | `GET /api/v1/agents/definitions` | 384 | **32** | 3.911 | **3.139** |
  | `GET /api/v1/crews/{unknown}` (404) | 336 | **64** | — | — |

  **The 32 B is not the handler — it is `agnosai_route_resolve`.** The match
  struct is minted before dispatch reaches any arm, so it is in both columns and
  no amount of handler threading removes it; a `{id}` route pays 64 because the
  matcher also stores the wildcard param Str. Five of the six read routes have a
  handler half of **exactly zero**.

  *(The router entry above then took that 32 B to 0 as well. The arena column
  here is what this bite alone achieved, kept as measured rather than restated,
  so the two entries read as the sequence they were.)*

  `/api/v1/tools` is the one that does not, at 320 B, and the reason is
  structural rather than an omission: `agnosai_tool_schema` calls the tool's own
  `schema_fp`, which rebuilds its schema on whatever allocator it chooses, and
  the tool vtable has no allocator parameter. Nothing in the routes or registry
  tier can reach it.

  Threading is **not** free by construction — every `_a` call carries an extra
  argument and `alloc_via` is one indirection past `alloc` — so the latency
  columns exist to show it did not cost anything. It did not: the arena arm wins
  on all six, because the global allocator is a no-free bump whose ever-growing
  heap loses the locality a reset arena keeps.

  New `_a` forms, each with the bare name delegating through `default_alloc()`:
  `agnosai_chat_message_to_value`, `agnosai_inference_request_to_value`,
  `agnosai_inference_request_to_json`, `agnosai_chat_role_to_wire` (llm);
  `agnosai_route_dispatch`, `agnosai_route_json`, `agnosai_route_error`,
  `agnosai_route_list_definitions`, `agnosai_route_list_tools`,
  `agnosai_route_list_pending`, `agnosai_route_crew_history`,
  `agnosai_route_agent_performance`, `agnosai_route_get_crew`,
  `agnosai_app_state_definitions` (server); `agnosai_param_schema_to_value`,
  `agnosai_tool_schema_to_value`, `agnosai_tool_output_to_value`,
  `agnosai_tool_registry_list` (tools); `agnosai_orchestrator_crew_ids`,
  `agnosai_approval_gate_pending_tasks` (orchestrator).

  **`benches/server.bcyr` is new** — 13 rows, the paired global/arena timings
  above plus `route_resolve` on its own. The three earlier B2 bites shipped
  allocation numbers and no timing; this back-fills them, so all six threaded
  routes now carry both.

  **`route_resolve` is 1.675 µs, which is 57% of the cheapest threaded
  request.** Path matching is now the single most expensive part of a cheap
  route — recorded as a finding, not acted on here.

  Four traps this run, each caught by mutation and each the same shape as the
  two B2 already had on record:

  1. **`map_keys` again** (`agnosai_orchestrator_crew_ids`) — third and fourth
     sighting; slot-walked per standing rule 5.
  2. **A route's *failure* arms are separately threadable and separately
     forgettable.** With the success path measured and the 404 only
     status-checked, reverting `route_error_a` to `route_error` inside
     `get_crew_a` passed the whole suite. The 404 arm is now measured too — it
     is also the arm an unauthenticated scan hits hardest.
  3. **An empty fixture cannot tell a threaded route from an un-threaded one.**
     `/api/v1/dashboard/agents` renders an object only for a result whose
     metadata names an agent; without that metadata it emits `[]` over eight
     crews, and un-threading its per-agent object build was invisible.
  4. **A round-number threshold asserted less than it looked like it did.** 128 B
     sat comfortably above the 32 B baseline and below the 176 B of the smallest
     un-threading mutation — and still let one through, because hoisting
     `str_from_a(a, "agent")` back to `str_from` costs a single 16 B allocation
     per request and lands at 48. The bound is now `agnosai_route_resolve`'s own
     cost, measured in the same run, which makes it self-calibrating.

  **20 mutations applied, 20 caught — but three of them only after the test was
  strengthened.** Traps 2, 3 and 4 above are those three: each passed a suite
  that looked like it was measuring the thing, and each is in the record because
  the first version of this bite would have shipped with them green.
  `server_serve` 134 → 158 assertions.

  Not threaded, and not claimed to be: the write routes (`POST /api/v1/crews`,
  `/api/v1/agents/definitions`, `/api/v1/approvals`, `/api/v1/a2a`, `/mcp`),
  which parse a request body and are the other half of the problem; and the
  orchestrator group's off-request-path modules, `crew_runner` foremost.

- **The sandbox_spawn suite runs in 10.2 s against 32.6 s (−69%).** Not an
  optimisation: `_t_sp_cloexec_survives_a_grandchild` drove `sleep 30` on a
  false premise — the grandchild inherits fds 1 and 2, which cannot be
  `FD_CLOEXEC`, so the unmodified tree already waited out the full sleep and
  both of that test's assertions held whether or not the bit was set. The
  replacement closes the grandchild's stdio, leaving the errno pipe as the only
  descriptor that could hold the spawn open, and discriminates in **16 ms
  against 4 s**. One test was 30 s of a 32.6 s suite and pinned nothing.

### Security

- **`envp` entries are NUL-terminated individually rather than by luck.**
  `_agnosai_envp_build` handed `execve` each entry's raw `str_data`, which is
  not a C string — a `str_cat`-built entry's bytes are followed by whatever the
  arena holds next. **Measured: this changes nothing observable today**, because
  the bump allocator serves zeroed memory and never reuses it, so the byte after
  every entry happens to be 0. It is fixed as a latent defect, not a live one:
  a pointer passed to `execve` should not depend on an allocator's incidental
  behaviour. Both the mutation and the probe are recorded because the mutation
  *passes* — this is one of the few changes here with no test that can fail
  without it.

- **Pinned kavach 3.11.6: cx tool guests now get network isolation, closing the
  last difference from the WASI contract ADR-006 replaces.** kavach's persistent
  path — the only API with the stdin channel `cxvm` needs — applied landlock and
  seccomp and **nothing else**. It takes a `SandboxPolicy` carrying
  `network_enabled` and acted on none of it, and `config_require_namespaces`
  (3.11.5) is a `SandboxConfig` field that never reached it. So a `.cyx` guest
  could open a socket despite its policy.

  `persistent_spawn_confined_ns(command, policy, require_ns)` applies the
  policy's namespaces, opt-in and fail-closed like `process_exec` got in 3.11.5.
  `agnosai_cx_run` requests it, so `WasmSandbox`'s "only stdin and stdout" now
  holds for cx tools too.

  **The cost is stated rather than buried**: a network namespace needs a new
  *user* namespace when unprivileged, and Ubuntu 24.04 restricts those — so on
  such a host `agnosai_cx_run` reports a spawn refusal instead of running a
  guest with a network its policy denied. Mutation-verified in kavach: ignoring
  `require_ns` fails the uid-0-inside-the-namespace assertion.

- **Pinned kavach 3.11.5, closing the last two: no network isolation without a
  rootfs, and a `stderr` field that was always empty.**

  A rootfs-less sandbox got seccomp and landlock but **no namespaces**, because
  applying them unconditionally breaks payloads on hosts restricting
  unprivileged user namespaces. `config_require_namespaces` makes it opt-in and
  **fail-closed**: the payload runs inside them or exits 123/118, never
  unisolated. Off by default, so no caller changes behaviour.

  And the payload's stderr is its own stream. Both child fds went to one pipe
  and `ExecResult.stderr` was hardcoded `""` — telling a caller the payload
  wrote nothing, which is a different claim from "we did not keep it". Two
  pipes, drained round-robin, because draining one to EOF then the other
  deadlocks once the undrained pipe fills.

  Four mutations, all caught after two corrections of my own tests: a
  `contains "0"` uid check that matched **1000**, and a deadlock probe flooding
  the wrong stream — the capture caps its own buffer, so only a *small stdout
  with a huge stderr* can deadlock a drain-stdout-first loop.

- **Pinned kavach 3.11.4. Three defects agnosai found, fixed upstream, and did
  not work around — the last of them made ADR-006's premise false.**

  **Neither kavach exec path applied seccomp or landlock without a rootfs
  (3.11.3).** `process_exec` reached the confined capture only under
  `rootfs != 0`, and `persistent_spawn` took no policy at all, so
  `seccomp_enabled = 1` was stored, scored by `score_backend`, and never
  applied. Separately `landlock_rules_len` was a bare counter with no list
  behind it and `confine_child` passed `security_apply_landlock(0, 0)` — so
  landlock was applied by nothing.

  This is exactly what [ADR-006](docs/adr/006-cx-tool-sandbox.md) rests on:
  `cxvm` dispatches guest syscalls straight to the host kernel, so kavach's
  seccomp + landlock *are* the whole boundary. Measured with the ADR's own
  acceptance test — a `.cyx` calling `open("/etc/passwd")` and reporting the raw
  syscall return:

  | | unwrapped `cxvm` | via kavach |
  |---|---|---|
  | 3.11.2 | fd 3 | **fd 3** |
  | 3.11.3+ | fd 3 | **EACCES** |

  Fixed by routing confinement on the policy rather than the rootfs (fail-closed
  when a requested filter cannot be built), adding `policy_landlock_add` /
  `policy_landlock_deny_all`, and adding `persistent_spawn_confined`, which
  installs landlock and seccomp between the pipes and `execve` — landlock does
  not restrict already-open descriptors, which is what lets a confined guest
  still read its stdin. `persistent_spawn` keeps its signature and its
  unconfined behaviour, now documented rather than implicit.

  **`SandboxConfig.timeout_ms` was ignored by every backend except WASM
  (3.11.4).** A 1000 ms deadline let `/bin/sleep 8` run **8001 ms** and report
  `timed_out = 0` — unenforced, and the flag lying about it. `confine_capture`
  now takes a deadline, drains non-blocking with a 5 ms idle sleep, and SIGKILLs
  then reaps on expiry.

  **The process backend never reported the payload's exit code (3.11.4).**
  `/bin/false` (real 1) and `/bin/ls` on a missing path (real 2) both came back
  **0**, so a failing payload was indistinguishable from a successful one. Both
  capture paths now share one implementation, so they cannot drift apart again.

  Six mutations across the two releases, all caught by kavach's suite.

  **One regression of my own, caught by CI rather than locally**: routing on the
  policy pulled namespace creation into a path that never had it, and
  unprivileged user namespaces are restricted on stock runners — so payloads
  that previously ran stopped running. Namespaces are now applied on the rootfs
  path only, via a `want_ns` parameter that leaves every pre-3.11.3 caller
  untouched, including `sandbox_spawn`'s fail-closed namespace contract.

- **Pinned kavach 3.11.1, which closes a Landlock hole agnosai found and fixed.**
  `security_apply_landlock` named only **3 of Landlock's 13 filesystem rights**
  in `handled_access_fs`, and Landlock permits every right it is not told to
  handle — so a process confined by kavach could still delete any file on the
  host, remove any directory, create directories anywhere, and exec any binary.

  **The smoke test that would normally catch this passed**, which is why it
  survived: reading was one of the three rights that *were* handled, so "a
  confined process cannot read `/etc/passwd`" — the exact escape test
  [ADR-006](docs/adr/006-cx-tool-sandbox.md) specifies for M7 — reported success
  while `unlink` was wide open. Found while planning M7's cx bites against that
  ADR, whose premise is that kavach's seccomp + Landlock *are* the entire
  security boundary for untrusted tool code.

  Measured before the fix, and again after, with the same probe: a process
  confined read-only to one scratch directory deleted `/tmp` files and
  directories outside it and created new ones. On 3.11.1 the victim file and
  directory survive. kavach's own regression test forks, confines the child for
  real, and is mutation-verified against the three-right mask.

### Added

- **M7 bite 14 — `sandbox/cx`'s execution half: `.cyx` inside a kavach
  sandbox.** `agnosai_cx_run` and `agnosai_cx_compile_and_run`, 62 assertions.
  **ADR-006's acceptance test is now a suite assertion**, not a scratch probe: a
  `.cyx` calling `open("/etc/passwd")` is refused.

  **There is no unconfined branch.** ADR-006's hard requirement is that no code
  path executes a `.cyx` outside a kavach sandbox, because `cxvm` dispatches
  guest syscalls straight to the host kernel with no allowlist. The runner has
  no flag and no fallback — a sandbox that cannot be created is a refusal, not a
  reason to run the payload anyway. Mutation-verified: swapping
  `persistent_spawn_confined` for `persistent_spawn` fails the gate.

  **Landlock allows the interpreter's directory and nothing else — not
  `deny_all`.** A total-deny ruleset stops the child opening `cxvm` itself, so
  the guest exits 127 having never run: a refused *exec* that reads exactly like
  a refused *open*. The gate test asserts `code != 127` for that reason, and the
  `deny_all` mutation fails on it.

  **The deadline is enforced here, not delegated.** kavach's persistent API
  takes no timeout and `SandboxConfig.timeout_ms` is ignored by every backend
  except WASM (filed upstream), so a runner that delegated would have no bound
  at all — and a wall-clock bound is the *only* CPU bound cx has, fuel having
  gone with wasmtime. Removing it hangs the suite.

  Four mutations, all caught: unconfined spawn, `deny_all` instead of a rule,
  no deadline (hangs), and skipping bytecode re-validation.

  **Not claimed: network isolation.** kavach applies namespaces only to
  rootfs-bearing sandboxes, and this one has no rootfs, so a guest can still
  reach the network. Written into the module rather than left implied.

- **M7 bite 13 — `sandbox/cx`: compiling tool source to cx bytecode.** 33
  assertions. The compile half of `wasm.rs`'s successor per ADR-006 — source in,
  `.cyx` out, through `cycc_cx`.

  **`cycc_cx` speaks stdin and stdout, not paths.** `cycc_cx <path>` hangs
  forever waiting on a stdin that never closes; the working form is
  `cycc_cx < source > out.cyx`, which is what the spawn primitive's
  `capture_input` already does — with the sanitized environment and a deadline,
  since a compiler fed untrusted source is itself a subprocess on
  attacker-influenced input.

  **Float literals are rejected before the compiler runs.** ADR-006 records that
  cx miscompiles them until arc B and asks the loader to reject rather than
  trust. Measured: `var x = 1.5;` compiles with **exit 0 and 160 bytes of
  output** — nothing in the result to test afterwards. Strings and comments are
  skipped, so `# 1.5x faster` and `"version 1.5"` are not rejections.

  **The magic is `CYX\x01`, not `CYX\0`.** ADR-006 says `"CYX\0"`; a real
  `cycc_cx` emits `43 59 58 01` — `CYX` plus a format version. Checking the
  ADR's spelling would reject every real `.cyx`.

  Four mutations, all caught after one correction: dropping the float check,
  ignoring the compiler's exit code, skipping the version byte, and letting
  prose trip the float checker.

- **M7 bite 12 — `kavach_bridge`'s exec half.** `agnosai_kavach_execute` —
  `kavach_bridge::execute` (`kavach_bridge.rs:94-148`) — 89 assertions in the
  suite. Create, transition to Running, exec, then destroy on **every** path
  before propagating an exec failure, which is the oracle's ordering and not an
  accident of it.

  **kavach's backends are registered lazily on first use.** Without
  `kavach_init` every `sandbox_create` fails with "backend not available", and
  nothing else in agnosai calls it. Doing it in the bridge keeps the module
  self-contained; `alloc_init` has been idempotent since cyrius v6.1.23, which
  is what makes lazy initialization safe rather than a 256 MB leak per call.

  Five mutations, three caught: skipping the lazy init, re-scanning the output
  instead of leaving `scan_verdict` as None, and computing the strength score
  from a default policy rather than the caller's. The two that survive are
  recorded in the code and the test — see below.

- **M7 bite 11 — `sandbox/manager`: backend selection and dispatch.** All eight
  oracle tests ported (`manager.rs:145-217`), 69 assertions. Every module in the
  oracle's M7 sequence — `policy`, `oci`, `kavach_bridge`, spawn, `process`,
  `python`, `manager` — now has a Cyrius counterpart.

  **Dispatch is on the EFFECTIVE isolation level, not the requested minimum.**
  `resolve_backend` forwards to the policy and is easy to test; the dispatch path
  computes the same thing separately, and a version reading `min_isolation` there
  would send a policy that asks for `None` but needs the filesystem straight to
  the passthrough — silently running an unsandboxed tool with no sandbox at all.
  The first test round missed this, because it only exercised `resolve_backend`.

  **`IsolationLevel::None` echoes the input and never touches `argv`**
  (`manager.rs:87-93`). A native tool is already in-process, so there is nothing
  to spawn; the passthrough is what "no sandbox needed" looks like from here. The
  test asserts a marker that would appear if `argv` had run, so the two outcomes
  are distinguishable rather than both looking like success.

  **`max_duration_secs == 0` means "unset", not "unlimited".** The policy's
  deadline wins when set and falls back to the manager's 30 s otherwise
  (`manager.rs:80-84`); the other reading would let a tool run forever, so both
  arms are asserted against a child that would sleep for a minute.

  Seven mutations, all caught: ignoring the policy deadline, treating an unset
  deadline as unlimited, running `argv` on the `None` path, dispatching WASM to a
  backend instead of erroring, skipping OCI image validation, ignoring
  `needs_network`, and dispatching on `min_isolation`.

- **M7 bite 10 — `sandbox/python`: the interpreter bridge.** All five oracle
  tests ported (`python.rs:177-312`), 61 assertions. The third and last consumer
  of the spawn primitive.

  **The tool source travels on stdin, never in the script**, and the test proves
  it against a real interpreter. The wrapper is a constant; the source arrives as
  `__tool_source__` in the JSON payload, so a source carrying `"""` and its own
  `print` cannot close the quoting and append a statement. Mutation-verified by
  rebuilding `execute_tool` in the vulnerable shape — the source interpolated
  into a triple-quoted literal — at which point the injected statement runs and
  the test fails.

  The oracle's module doc (`python.rs:4`) claims "seccomp + Landlock + cgroups
  + network namespace"; the "(future)" on that line is doing all the work, and
  none of it exists. kavach supplies the real confinement here, which is a
  milestone gate rather than something this module quietly does.

  Four mutations, three caught after correction: interpolating the source into
  the script, keeping partial output on timeout, and removing PATH resolution.
  The fourth — swapping the sanitized `envp` for the raw one — cannot be caught,
  because a test process has no `setenv` with which to plant an `LD_PRELOAD`;
  that limitation is written into the suite rather than left implied.

- **M7 bite 9 — `sandbox/oci`'s exec half.** `agnosai_oci_execute` —
  `OciSandbox::execute` (`oci.rs:106-187`) — 100 assertions in the suite. Bite 2
  had already built the argv as a testable value, so this runs that argv through
  the spawn primitive and maps the result.

  **The runtime inherits the server's environment unfiltered, matching the
  oracle.** `execute` has no `env_remove` loop: `SANITIZED_ENV_VARS` belongs to
  the *subprocess* backends (`mod.rs:6`), and a container's environment comes
  from `--env` arguments rather than inheritance. Filtering here would sanitize
  the trusted `docker`/`podman` binary the operator installed and change nothing
  about what the container sees.

  **`timeout_secs` is the oracle's unit and the primitive takes milliseconds.**
  A missing ×1000 would make every container time out a thousand times early;
  the test asserts the elapsed deadline is a second, not a millisecond.

  Four mutations, all caught: dropping the ×1000, keeping partial output on
  timeout, treating a spawn failure as a normal result, and assembling a second
  argv inside `execute` instead of using `build_argv` — which is how the
  `--read-only`, `--tmpfs` and `--network=none` posture would silently vanish.

  The suite writes a small stand-in runtime rather than assuming a container
  runtime exists. The obvious substitutes do not work: `build_argv` puts
  `run --rm -i ...` ahead of everything, so `cat` tries to open a file named
  `run` and `sleep` rejects it as a bad operand.

- **M7 bite 8 — `sandbox/process`: the subprocess sandbox.** All nine oracle
  tests ported (`process.rs:250-366`), 108 assertions in the suite. This is the
  backend `IsolationLevel::Process` resolves to, and the first consumer of the
  finished spawn primitive.

  **`work_dir` and a failure reason were added to `spawn` to serve it.** The
  `chdir` happens in the child between `fork` and `execve` — a parent-side one
  would relocate the whole server — and a directory that cannot be entered fails
  the spawn instead of running the child somewhere else. The errno pipe already
  carried eight bytes the parent read and discarded; naming them distinguishes a
  bad `work_dir` from a missing executable, so an operator's typo no longer
  reports as a generic exec failure.

  **The timeout arm discards partial output, deliberately.** The oracle returns
  `String::new()` for both streams (`process.rs:154-160`) because cancelling
  `wait_with_output` throws the buffers away. The spawn primitive *has* them, so
  the blanking is explicit at this layer rather than implicit below it.

  Six mutations, five caught: keeping the partial output on timeout, taking the
  executable from config in argv mode, dropping the empty-argv guard (aborts on
  `vec: index out of bounds`), applying `config.env` before the base instead of
  over it, and ignoring `clean_env`. The sixth is recorded under Fixed.

- **M7 bite 7 — the spawn deadline: SIGKILL, reap, and an idle loop.** 132
  assertions in the suite; `agnosai_spawn_capture` and
  `agnosai_spawn_capture_input` both take a `timeout_ms`, and the result carries
  `timed_out` alongside the exit code and signal.

  **There is no `kill_on_drop` here.** The oracle gets teardown free from tokio
  (`process.rs:112`, `python.rs:76`), so every early return in Cyrius has to kill
  and reap by hand or leave a zombie holding the pipe ends open — after which the
  next drain waits for an EOF that is never coming.
  `_agnosai_spawn_kill_and_reap` is the one place that does it.

  **SIGKILL, not SIGTERM, and the test now depends on the difference.** The first
  version reported a hardcoded signal 9 on the timeout path, which made swapping
  in SIGTERM undetectable — every mutation passed. The reap now returns the raw
  wait status and the result reports the signal the child *actually* died from,
  and a child running `trap '' TERM; sleep 60` proves an ignorable signal is not
  enough.

  Five mutations, each caught: no reap (a zombie survives `waitpid(WNOHANG)`), no
  deadline check, no idle sleep, SIGTERM for SIGKILL, and `timed_out` pinned to 0.

### Fixed

- **The drain loop burned a full CPU core for as long as a child ran.** Both pipe
  read ends are `O_NONBLOCK`, so a read with nothing available returns
  immediately and the loop shipped in bites 5 and 6 simply retried. Measured
  against a child running `sleep 2`: **100% CPU for 2.006 s** — a server running
  sandboxed tools would have spent a core per concurrent tool doing nothing.

  An iteration that moves no bytes now sleeps 5 ms, which also supplies the tick
  the deadline is checked on. Same probe after the fix: **0% CPU**. The test
  compares the parent's own `CLOCK_PROCESS_CPUTIME_ID` against the wall time it
  waited, so removing the sleep fails rather than merely slowing things down.

- **`agnosai_process_config_set_env` read a `Str` as a C string.** The
  `NAME=value` splitter it reused walks a raw `char*` from `environ`; handed a
  `Str`, it read the 8-byte length header as characters, so setting the same
  variable twice appended a duplicate instead of replacing it and the child got
  two entries to choose between. A `Str`-shaped sibling now sits beside the
  cstr one.

- **A sandboxed child inherited the server's stdin.** `agnosai_spawn_capture` was
  a second copy of the drain loop that never touched fd 0, where the oracle pipes
  stdin on every spawn it makes (`process.rs:109`, `:189`). It is now defined as
  `agnosai_spawn_capture_input` with an empty input — one implementation, which
  cannot drift from itself the way the copy already had.

- **M7 bite 6 — `agnosai_spawn_capture_input`: the stdin feed.** 114 assertions
  in the suite. A 200,000-byte input round-trips through `cat` and comes back
  byte-for-byte.

  **This is a second deadlock, distinct from the stdout/stderr one, and the
  oracle's shape causes it.** `process.rs:133-139` and `python.rs:92-101` write
  the entire input before reading anything — which tokio survives only because
  its reader is a separate task. Reproduced literally on a blocking write, the
  parent fills the child's 64 KiB stdin pipe and blocks, while the child blocks
  on its own full stdout pipe that nobody is draining. Neither moves.

  So the write is non-blocking and takes its turn in the same loop as the two
  reads. Mutation-verified twice, both producing a **hang** rather than a wrong
  answer: writing the whole input first deadlocks the 200 KB case, and failing
  to close stdin on an *empty* input leaves `cat` waiting forever for an EOF
  that never comes.

- **M7 bite 5 — `agnosai_spawn_capture`: fork, three pipes, exec, status
  decode.** The primitive `process`, `python`, `oci`'s exec half and `manager`
  all sit on. 99 assertions total in the suite.

  **Spawn failure is now distinguishable from exit 127**, which is what the
  exec-errno pipe was built for and what three oracle sites require. A real
  program exiting 127 reports `SPAWN_OK` + code 127; `/nonexistent/binary`
  reports `SPAWN_FAILED`.

  **The drain interleaves, and the deadlock it avoids is real.** A child writing
  70,700 bytes to *each* of stdout and stderr — both past the 64 KiB pipe buffer
  — is captured whole. Mutation-verified: switching to drain-stdout-then-stderr
  makes the suite **hang**, because the child blocks writing stderr and so never
  closes stdout.

  **A note on how the CLOEXEC assertion got honest.** The first mutation —
  removing `FD_CLOEXEC` from the errno pipe — *passed all 97 tests*, because the
  errno pipe is read after the drain and EOF arrives anyway once the child
  exits. The flag only bites when a **grandchild** inherits the descriptor and
  outlives its parent: `sh -c 'sleep 30 &'` returns immediately but leaves
  `sleep` holding every inherited fd. With CLOEXEC the write end was closed at
  `execve` and the parent sees EOF at once; without it the parent blocks for 30
  seconds. With that case added, the mutation hangs the suite, which is the
  proof the first version lacked.

  A signalled child reports exit code **-1**, not 0 — matching the oracle's
  `status.code().unwrap_or(-1)`, where 0 would read as success — plus the signal
  number separately. stdout and stderr are captured **separately**, asserted in
  both directions so a port that merged them cannot pass.

- **M7 bite 4 — `sandbox/spawn`, sanitized `envp` + the CLOEXEC primitive.**
  77 assertions. No oracle file corresponds to this module: in Rust the work is
  `Command::env_remove` plus tokio's `Stdio` and `kill_on_drop`, spread across
  three call sites. Cyrius has none of that, so the three backends get one
  primitive underneath them rather than three hand-rolled `fork` loops.

  **The blocker that would have derailed this is resolved, and was proven before
  being designed in.** `fork` + `execve` cannot tell "spawn failed" from "the
  child ran and exited 127" — a failed `execve` leaves the child alive and every
  stdlib path resolves that to `sys_exit(127)`. Three oracle sites need the
  distinction (`oci.rs:219`, `process.rs:331`, `python.rs:87`). The answer is a
  fourth pipe whose write end carries `FD_CLOEXEC`, so the kernel closes it
  exactly when `execve` succeeds: bytes mean the exec failed, EOF means it
  worked. `pipe2` is not wrapped on x86_64, but `sys_pipe` +
  `syscall(SYS_FCNTL, wfd, F_SETFD, FD_CLOEXEC)` is. A probe forking
  `/bin/sh -c 'exit 127'` and `/nonexistent/binary` reported **spawned, exit
  127** for the first and **spawn failed** for the second.

  **Env sanitization matches on the NAME only** — everything before the first
  `=`. A variable whose *value* mentions `LD_PRELOAD` is not the variable
  `LD_PRELOAD`; testing the whole entry would drop innocent variables and, worse,
  would let attacker-supplied data steer which variables the filter removes.
  Mutation-verified: whole-entry matching fails four assertions.

  **The filter also applies to a caller-supplied environment**, not just the
  inherited one — a sanitizer covering only the inherited case is one an
  attacker routes around by passing the variable explicitly. Also
  mutation-verified. `rust-old` has **no test for any of this**; the roadmap
  already lists env sanitization as an untested area carried over from the Rust
  line.

- **M7 bite 3 — `sandbox/kavach_bridge`, the pure half.** Backend mapping,
  config construction, strength scoring, the output scan, and the trust-level
  policy table. 66 assertions; 15 of the oracle's 16 tests port.

  **`scan_output` is a lossy 4→2 collapse, and porting it "better" would be a
  silent divergence in both directions.** kavach's gate produces Pass, Warn,
  Quarantine and Block; Cyrius hands back all four, but Rust's `gate.apply`
  returns a `Result` — `Ok` for {Pass, Warn}, `Err` for {Block, Quarantine} —
  and the oracle maps those to Pass and Block. So the faithful port discards
  information it has: `{PASS,WARN}→PASS`, `{QUARANTINE,BLOCK}→BLOCK`.

  Worth recording *how* that got tested, because the first attempt did not.
  Asserting "the result is never WARN" is **vacuous** if no input produces WARN
  — and removing the collapse entirely still passed all 66. The fix was to find
  an input where the raw and collapsed verdicts genuinely differ: a **JWT** is
  scanned at `Severity.HIGH` (`lib/kavach.cyr:4184`), and the default policy
  quarantines at HIGH, so the raw verdict is QUARANTINE where the oracle answers
  Block. With that case in, removing the collapse fails by name.

  **Two oracle behaviours preserved that look like bugs.** `build_config` never
  reads `max_memory_bytes` — forwarding it would push a limit kavach never
  received in the Rust build. And `to_kavach_policy`'s seccomp branch is dead
  code, because `policy_basic()` already sets both fields; it is kept because
  the *starting point* is load-bearing — starting from `policy_new()` instead
  drops the +5 seccomp modifier and moves the wasm score 75 → 70 silently.
  Mutation-verified: that swap fails two exact-value assertions.

  **The oracle's `strength_ordering_matches_isolation` is more careful than its
  name.** It asserts only `native < wasm` and `native < process` — never
  `wasm < process`, because that is false: kavach scores WASM (65 base) above
  Process (50). A port that "completed" the ordering would fail. Asserted
  explicitly here, in the direction that actually holds.

  **All 16 oracle tests port**, after a same-day upstream round trip.
  `build_config_enables_externalization` was the holdout: Cyrius kavach's
  `SandboxConfig` had nine fields and no `externalization`, so the oracle's
  unconditional `.externalization(...)` had no counterpart and the test had
  nothing to assert against. agnosai filed it; **kavach 3.11.2** added
  `config_externalization(c, p)` (struct 72 → 80 bytes, defaulting to 0 so no
  existing consumer's behaviour changes), and `build_config` now attaches the
  policy exactly as the oracle does — unconditionally, at every isolation level
  including Noop. Mutation-verified.

  kavach carries the policy; it does not apply it. `scan_output` still calls
  `gate_apply` itself. What the field buys is that two sandboxes built for
  different crew trust levels are distinguishable from their configs, which is
  what `policy_for_trust` exists to produce.

- **M7 bite 2 — `sandbox/oci`, the pure half.** Config, image-reference
  validation, and the `docker run` argv. 75 assertions; seven of the oracle's
  eight tests port directly (the eighth needs a real spawn).

  **The argv is built as a VALUE, and that is the point.** The oracle assembles
  its command line inside `execute`, so `--read-only`, `--tmpfs /tmp` and
  `--network=none` — the entire isolation posture — have no test there. Here a
  test reads the vec, and every flag, its argument, and its *order* is pinned:
  `--memory` must be followed by its limit, the image must be last, and
  entrypoint arguments must come after it or the runtime would consume them.
  Mutation-verified — deleting `--network=none` fails a named assertion.

  **`validate_image_ref` is what stands between a caller string and argument
  injection**, so it is tested character-class by character-class rather than
  through the oracle's three examples: each shell metacharacter separately,
  embedded whitespace and newlines, and the leading-`-` flag-injection case
  (`--privileged`) versus a hyphen anywhere else, which is legitimate and must
  still be accepted. Mutation-verified.

  **`is_alphanumeric` is Unicode here too — no divergence.** `"unicode"` joins
  the stdlib deps, and the validator walks **codepoints** via `_uc_decode_utf8`,
  classifying with `unicode_category`: General Category `L*` union `N*`, which
  is what Rust's `is_alphabetic() || is_numeric()` resolves to.

  An ASCII-only validator was written first and was wrong to prefer. The
  argument for it — that a Cyrillic homograph of a registry host is the
  confusion an image validator should prevent — does not survive contact with
  what the string is used for: the reference goes into an **argv element**,
  never a shell string, so the validator's job is flag injection (the leading
  `-`) and shell-significant characters. A homograph is neither; it is a name no
  registry resolves, and docker fails on it either way. Rejecting it early
  bought nothing and cost oracle parity, which is the bar.

  Two things the oracle cannot express and this does: **malformed UTF-8**
  decodes to U+FFFD (category `So`) and is refused, where a Rust `&str` cannot
  hold invalid UTF-8 at all; and a non-ASCII **symbol** (emoji, non-breaking
  space) is still refused, which is the assertion that fails if a port fakes
  Unicode-awareness by accepting "any byte ≥ 0x80". One corner where they
  genuinely differ: Rust's `is_alphabetic` is the Unicode *Alphabetic property*
  (`L*` + `Nl` + `Other_Alphabetic`), and `unicode_category` exposes General
  Category, so a bare combining mark is refused here and accepted by Rust — it
  cannot appear in a resolvable reference and no test in either tree reaches it.

  Also preserved: `#` **is** in the oracle's allowed set (`oci.rs:80`) even
  though the doc comment three lines above omits it; the code is the oracle, and
  it is noted so nobody "fixes" it out.

- **`lib/unicode/` is vendored by hand, and the snapshot gate now recurses.**
  `cyrius lib sync` copies only the top level, so declaring `"unicode"` does not
  bring `lib/unicode/`'s seven files — they were copied manually. Nothing
  upstream keeps them current, so `scripts/check-clean.sh`'s snapshot check was
  made recursive; it is the only thing that notices if they go stale.
  Mutation-verified: editing one byte of `lib/unicode/categories.cyr` now fails
  the gate by name.

- **M7 bite 1 — `sandbox/policy` + the group hub.** Isolation levels, the five
  named policies, `effective_isolation`, the JSON wire, and the shared
  env-sanitization list. All 11 oracle tests port directly; 90 assertions.

  **Two things the oracle's tests do not cover, both pinned here.** First, the
  wire: `IsolationLevel` derives `Serialize` with no serde attributes, so serde
  emits the **variant name** — `"Oci"`, not `3`. The oracle's lone round-trip
  test cannot see the difference, because a port that emitted the discriminant
  would round-trip against itself perfectly; all four spellings are asserted in
  both directions. Second, `effective_isolation` when a tool needs **both**
  filesystem and network — not an oracle case, and the one where checking the
  flags in the other order silently answers `Process` for the tool asking for
  the most access. Both mutation-verified.

  **The port plan's closed blocker #5 — "rename to `AgnSandboxPolicy`" — does
  not apply.** That existed because Rust had two `SandboxPolicy` types in one
  namespace. The Cyrius hazard is sharper and differently shaped: kavach exports
  its constructors **unprefixed** (`policy_new`, `policy_basic`, `policy_strict`
  at `lib/kavach.cyr:2972-3007`), so a module reaching for the short spelling
  would bind to kavach's silently. The `agnosai_*` prefix rule already prevents
  it, and `check-symbols.sh` enforces the rule.

  `SANITIZED_ENV_VARS` has **no oracle test at all** — an untested security
  control the roadmap already lists under *Carried over from the Rust line*. It
  is tested now, before either subprocess backend lands: exact-match only, no
  prefix matching, case-sensitive (matching the loader's own matching, rather
  than implying a protection the loader does not provide), and the macOS pair
  stripped on Linux too.

- **SSE streaming — M6 bite 15c, and the milestone is complete.**
  `GET /api/v1/crews/{id}/stream` streams crew events for real:
  `text/event-stream`, chunked, `Cache-Control: no-cache`, `event:`/`data:`
  frames carrying whole serialised `CrewEvent`s, a 15-second `:ping`
  keep-alive, and the oracle's three termination paths. The deliberate 501 is
  gone from the transport.

  **The plan drafted for this bite was refuted 3/3 on adversarial review, and
  the headline finding is worth keeping.** The tempting justification for
  shipping no concurrency cap — *the oracle's `ConcurrencyLimitLayer(100)`
  starves at 100 streams too* — is **false**. tower holds its permit in
  `ResponseFuture`, which drops when the handler returns a *response*, not when
  the *body* finishes; `crew_stream` has **zero `.await` before `return`**, so
  the permit is held for microseconds and hyper streams the body outside the
  semaphore. The oracle therefore serves effectively **unbounded** concurrent
  streams while the port pins one of 100 pool workers per stream. That is a real
  operational divergence and is now
  [ADR 014](docs/adr/014-sse-stream-holds-a-pooled-worker.md).

  The other findings, each addressed rather than argued away:

  - **`Closed` is a flag on our own subscription struct**, set beside
    `chan_close` at both sites that close one. Bus membership is not a sound
    proxy — `agnosai_event_bus_sender` is get-or-create, so a removed crew id
    can reappear and *un-fire* the terminator, leaving a stream that never ends
    and never releases its worker. Reading `chan`'s own closed byte was also
    rejected: `src/chan_lossy.cyr` already recorded the house position against
    coupling to that layout.
  - **`Lagged` terminates *before* draining.** tokio surfaces it at the gap, and
    the oracle `break`s; here the counter is raised at send time with up to 256
    events still buffered, so the lag check runs **first in each iteration**.
    Draining first would emit 256 frames the oracle discards.
  - **Ids are canonicalised.** `agnosai_uuid_parse` accepts uppercase hex while
    crew ids are minted lowercase, and the oracle's `Path<Uuid>` +
    `to_string()` is case-insensitive by construction. Without
    `agnosai_uuid_canonical` an uppercase id passed the route gate, missed the
    bus, and reported "crew not found" for a running crew.
  - **All three oracle `warn!`s and all three serialisation fallbacks** are
    ported, not two — and they are reachable here, because
    `bayan_json_v_build_a` returns 0 on arena exhaustion where
    `serde_json::to_string` effectively cannot fail.

  23 assertions across four cases, including a live stream driven by a feeder
  thread. Verified end to end against the running binary with `curl -N`.


- **Two gates that close the version-skew class**, both mutation-verified rather
  than asserted.

  `scripts/check-clean.sh` now runs **`cyrius deps --verify`** (lockfile against
  the working `lib/`). Restoring the stale hash makes it print
  `FAIL: lib/kavach.cyr (hash mismatch)` and exit **1**; the clean tree reports
  `105 verified, 0 failed`. One trap worth recording: the exit code must be read
  directly, because piping through `tail` reports *`tail`'s* status and a gate
  written that way reads a real failure as a pass.

  CI gains a **Lockfile is honest** step — `git diff --exit-code -- cyrius.lock`
  immediately after `cyrius deps`. Since a runner resolves tags only, a committed
  lock that disagrees with a clean tag-only resolution *is* the local/CI
  divergence, caught at the one moment it is visible.

  Also recorded, and deliberately not acted on: `cyrius lib sync --full` copies
  **99 `.cyr` files** and does not recurse, so the 6.5.5 snapshot's `lib/unicode/`
  directory never lands. Its only consumer is `niyama.cyr`'s `\p{NAME}` regex
  support, which agnosai does not declare, and the failure mode if it ever did
  would be a loud undefined `unicode_category` at build rather than silent
  misbehaviour.

- **`/metrics` reports real numbers — the ADR 011 producer is wired.**
  [ADR 011](docs/adr/011-metrics-endpoint-serves-agnosai-metrics.md) gave the
  endpoint agnosai's own registry and explicitly staged the recording side as a
  separate `crew_runner` bite; until now it served a well-formed exposition of
  **zeros**. `agnosai_crew_runner_run` records the crew gauge on entry and on
  every exit, and a new `_agnosai_crew_record_metrics` folds each run's results
  into `tasks_completed`, `tasks_failed`, `tokens_total` and `cost_micro_usd`.

  Recorded in **one pass after the workers join**, not at the four
  result-construction sites. Every path lands in `results` — success, tool error,
  LLM error, and the cancellation stub — so one loop cannot miss an arm the way
  four call sites drift, and the token and cost figures are already on each
  result's metadata, so nothing has to be threaded down. The recorders were
  already atomic (`atomic_fetch_add`, plus a CAS loop for the saturating active
  gauge), so worker-thread recording would have been safe; it is simply not needed.

  Note the oracle defines `record_crew_started` / `record_crew_completed` and
  **never calls them** — its `/metrics` reports zero crews too. Wiring them is
  not a new divergence: ADR 011 names "crews created and active" in its decision
  and its Consequences section stages exactly this bite.

- **server_serve (M6 bite 15b) — the sandhi adapter, and the port's first
  `sandhi_server_*` call site.** 80 assertions. Four things had to land
  together: blocker #3's per-request arena, the allocation measurement, the a2a
  callback dispatch bite 12 left open, and the `rate_limit` mounting decision.

  **The handler is tested end to end over a pipe.** `agnosai_serve_handler`
  writes to a raw fd, so a pipe stands in for the socket and the whole adapter
  runs for real — sandhi's request parse, the router, the handler, the response
  encoder — everything but the accept loop. That test is what caught the
  cstring defects below; none of them is visible from reading the module, and
  all three would have shipped as a server that answered nothing correctly.

  **`rate_limit` is NOT mounted by default**, matching the oracle, which never
  installs the middleware. `agnosai_serve_with_rate_limit` is the opt-in path.
  Mounting it silently would be a wire change: clients fine today would start
  seeing 429s at a threshold agnosai chose, not one the oracle documents.

  **The arena covers sandhi's half only.** Every sandhi call threads `_a` and the
  worker rewinds between requests, so the transport half is flat. But
  `bayan_json_v_parse_buf` / `_build` thread no allocator and bayan ships no
  `_a` variants (verified: zero matches for
  `^fn bayan_json_v_(parse_buf_a|build_a)\(` in `lib/bayan.cyr`), so every
  handler that reads a body or builds a JSON response still grows the no-free
  global bump. The honest statement is *the transport is flat; the handlers are
  not* — measured, not asserted, and the residual is a bayan filing rather than
  a claim.

- **server_router (M6 bite 15a) — the route table, path matching, and the auth
  boundary.** 90 assertions against an oracle that has **no `#[cfg(test)]`
  module at all**, so every routing rule is covered for the first time.

  **Split from the sandhi adapter deliberately.** This is the router's
  *decision* — which handler runs, whether auth gates it, what comes back — and
  it touches no sandhi, so it is fully testable now. Bite 15b is the transport:
  `sandhi_server_run_pooled`, the per-worker arena (blocker #3), the
  `alloc_used()`-flat regression test, and the a2a callback dispatch.

  **The auth boundary is the security-critical part, and it is inverted on
  purpose.** `mod.rs:79-88` nests `/api/v1` plus the bare `/mcp` inside the auth
  middleware and merges that into a public router. The port writes the predicate
  as an allow-list of the **public** routes rather than of the protected ones,
  so a route added to the table without thought defaults to **protected** — the
  safe direction. Mutation-verified: flipping that default fails **20**
  assertions, and quietly dropping `/mcp` from the protected set fails 2.

  Three behaviours worth stating rather than discovering:
  - **`/health`, `/ready` and `/metrics` are always public**, even with auth
    enabled. `/metrics` unauthenticated exposes crew counts, task counts and
    inference cost.
  - **`/mcp` is protected but is not under `/api/v1`** — the entry most easily
    missed when transcribing the router.
  - **Routing precedes middleware**, so an unauthenticated request to a
    nonexistent path is **404, not 401** — an information disclosure the oracle
    accepts. And `DefaultBodyLimit` is the *outermost* layer, so an oversized
    body is **413 before routing**, hence before auth, even on an unknown path.

  A known path under an unregistered method is **405, not 404**. Path parameters
  match exactly one non-empty segment and never span `/`, so `/crews//cancel`
  and `/crews/a/b/cancel` both miss; the captured value reaches the handler,
  which is why a malformed crew id is the handler's 422 rather than the router's
  404.

  **`/api/v1/crews/{id}/stream` answers 501, not 404** — the route exists and
  only its handler is missing (SSE is bite 15c); a 404 would tell a client the
  endpoint is not part of the API, which is a different and wrong statement. It
  is still auth-gated.

  **`ConcurrencyLimitLayer` has no sandhi analogue** — tower queues above the
  limit, while sandhi's pooled server bounds work in flight by worker count and
  does not queue. `AGNOSAI_MAX_CONCURRENT_REQUESTS` is carried as a constant so
  bite 15b sizes its pool against the oracle's intent rather than inventing a
  number, and so the divergence is stated rather than dropped.

- **server_hot_config + server_rate_limit (M6 bite 14) — the last two pure
  files of the transport tier.** 28 and 41 assertions against the oracle's 5
  and 7. Both are still `fn(inputs) -> decision`; neither needs sandhi.

  **`ConfigHolder<T>` is monomorphised, and `watch` becomes an atomic pointer
  swap.** The oracle's holder is generic and its tests instantiate it at `u32` /
  `String` / `u64` purely to prove the container round-trips; Cyrius has no
  generics and the tree has exactly one instantiation, so those port as
  `RuntimeConfig` round trips. tokio's `watch` is single-writer/many-reader with
  no reader contention — under `run_pooled` every worker reads this per request,
  so the equivalent is an **atomic store**, not a mutex. A whole config is
  published by one 8-byte pointer store, so a reader sees the old one or the new
  one, never a torn mix; **8 threads × 500 reads against 400 concurrent
  publishes** pin it. The previous config is deliberately not freed — a reader
  may still hold it, which is what the `Arc` was for, and reloads are
  operator-driven so the bound is reload count, not traffic.

  **`RuntimeConfig` has no `#[serde(default)]` on any field**, so `Default`
  applies only when nothing is deserialized at all — a **partial object is a
  failure, not a merge with the defaults**. That is the tempting misreading and
  it would silently accept configs the oracle rejects.

  **`rate` is integer thousandths**, not an f64: majra's `ratelimit_new` takes
  `rate_x1000`, so the oracle's `10.0` is `10000`, and the bucket arithmetic
  stays exact — the same treatment money and throughput already get.

  Two oracle behaviours reproduced with the reasoning written down rather than
  quietly improved: **`"unknown"` is a single shared bucket** for every client
  presenting neither `X-Forwarded-For` nor `X-Real-IP`, so exposed directly one
  noisy client rate-limits everyone (the oracle's own comment says
  "single-bucket for all clients"); and an **empty XFF keys the empty-string
  bucket rather than falling through** to `X-Real-IP`, because
  `s.split(',').next()` always yields at least `""` and the oracle returns it
  trimmed without an emptiness check.

  **A test caught the gate ordering, not the code.** `to_str()`'s
  `is_visible_ascii` admits 0x20-0x7E plus tab, so a header carrying CRLF fails
  it and is treated as **absent** — the trim never runs. My first test expected
  CRLF to be trimmed; the implementation was right and the expectation wrong.
  Now pinned as the interaction: tab is trimmed, CR/LF make the header absent
  and fall through. Trimming first would have silently accepted a
  header-injection shape.

  `rate_limit` is still **not mounted** — `server/mod.rs:47-99` never installs
  it, and the port reproduces that. But `auth_jwt_verify_ok`'s 3.3 ms means a
  core sustains ~300 JWT verifies/second, and the `alg` check sits after the
  signature so a malformed token costs the same — making an unauthenticated
  flood a real amplification vector. Mounting it is a decision for the router
  bite, recorded in state.md.

- **server_routes_mcp (M6 bite 13) — Model Context Protocol over JSON-RPC 2.0.
  The routes tier is complete.** 80 assertions against the oracle's 5.

  **The envelope is built here, not delegated to bote.** The oracle uses
  `bote::protocol::{JsonRpcRequest, JsonRpcResponse}` and
  `bote::registry::{ToolDef, ToolSchema}` **as types only** — it says so at
  `mcp.rs:3-5` and never calls bote's dispatcher. The Cyrius side makes that
  sharper: `lib/bote-core.cyr`'s `dispatcher_dispatch` (`:1713`) hardcodes
  `"serverInfo":{"name":"bote"` in `_build_initialize_result`, where the oracle
  emits `"agnosai"`. Delegating would have changed the wire.

  **The shapes are transcribed from the Rust bote 0.91.0 the oracle pins**, not
  from the Cyrius bundle, because the oracle's wire format is whatever serde
  emits there. That surfaced three `skip_serializing_if` behaviours **no oracle
  test checks**, now pinned: a success **omits** `error` (not null), an error
  **omits** `result`, and the error object **omits** `data`. Likewise
  `ToolSchema`'s `#[serde(rename = "type")]` — a literal transcription of the
  Rust field name would have emitted `schema_type`, which no MCP client parses.

  **The asymmetry most likely to be flattened**, and the mutation that proves it
  is tested: a **missing tool name** is a protocol-level JSON-RPC `-32602`,
  while an **unknown tool** is a JSON-RPC *success* carrying `isError: true`.
  Tool-level fault versus protocol-level fault. Similarly a non-object
  `arguments` yields an empty parameter map rather than an error, so the tool
  runs and reports the fault itself.

  Also pinned: a **string** tool result is emitted bare, not re-quoted as JSON
  (the oracle's own `tools_call_executes_echo_tool` asserts `"hello"`, not
  `"\"hello\""`); every arm is HTTP 200, since JSON-RPC carries faults in the
  body; and `id` is echoed on every arm including errors, defaulting to JSON
  null when absent.

  **agnosai still calls nothing from bote.** This module was its only intended
  consumer and it consumes none of it — worth weighing against the ~93 KB and
  233 fns `[deps.bote]` adds to every build.

- **server_routes_a2a (M6 bite 12) — Agent-to-Agent task delegation.**
  72 assertions against the oracle's 5.

  **The callback's SSRF decision is ported; its dispatch is not, deliberately.**
  The oracle ends `receive` by `tokio::spawn`-ing a fire-and-forget POST to
  `callback_url` under a 30-second timeout, explicitly ignoring the result. This
  module ports the **decision** — `agnosai_route_a2a_callback_allowed`, the SSRF
  gate, which is the security-relevant half and the half all five oracle tests
  cover — and leaves the POST to the transport tier, for two reasons that point
  the same way: outbound HTTP goes through `agnosai_guarded_fetch`, which needs
  the per-request arena the router bite introduces, and spawning a thread per
  callback is a resource decision belonging to whoever owns the thread pool.
  The handler is complete without it — the oracle's own response does not depend
  on the callback either — and a test pins that an **SSRF-rejected URL does not
  fail the request**, matching the oracle's warn-and-fall-through.

  **The failure arms keep the `A2AResponse` shape**, not the routes tier's
  `{"error": ..}`: the oracle types this handler `(StatusCode, Json<A2AResponse>)`,
  so a 400 still carries `task_id`, `status: "failed"`, a null `result` and the
  message in `error`. Pinned, because returning the tier's generic error shape
  is the obvious thing to do and it changes the wire.

  **The metadata cap is measured on the re-serialized value**, matching
  `serde_json::to_vec(&req.metadata)` — so whitespace in the incoming body does
  not count against the 64 KiB limit. `metadata` is the one field with no type
  constraint (`serde_json::Value`), and object, array, scalar and null are all
  tested as valid.

  The oracle has **no test for `receive` at all**, so the length caps, the
  metadata cap, the crew-name construction (`a2a-{domain|general}-{task_id}`),
  the response shape and every rejection arm are new. Its five tests are all
  `is_safe_callback_url`, a one-line delegate to the SSRF module already covered
  by `server_ssrf.tcyr`'s 81 assertions; ported anyway, so a refactor that
  stopped delegating is caught at this level too.

- **server_routes_crews, handlers (M6 bite 11b) — `crews.rs` is now ported
  whole.** `create_crew`, `get_crew`, `cancel_crew`, and the oracle's 4
  `#[tokio::test]`s. **124 assertions across both bites**, against the oracle's
  10.

  **One enum, two spellings, both deliberate and both now pinned.**
  `create_crew` renders statuses with `serde_json::to_value`
  (`crews.rs:207-222`), so this file emits the **snake_case** wire form
  (`completed`), while `dashboard.rs` formats the same enum with `{:?}` and
  emits `Completed`. A test asserts each spelling *and* the absence of the
  other, so collapsing them into one renderer fails loudly.

  **`process` maps through a catch-all, which is why the reader does not
  validate it**: anything that is not exactly `hierarchical` / `dag` /
  `parallel` — absent, empty, or misspelled — runs Sequential. `hierarchical`
  gets a fresh UUID as its manager, matching the oracle's placeholder
  `Uuid::new_v4()` that names no real agent; carried across rather than
  improved, since inventing a real manager would change which agent runs the
  crew. Concurrency follows `unwrap_or(4).clamp(1, 64)`, with all four boundary
  cases tested.

  **Index-based dependencies on the wire become UUID-based in the spec**, in the
  two-pass shape the oracle needs "to avoid simultaneous borrow" and this one
  needs because a task's id does not exist until it is built.

  **A bug caught while reading, not by a test**: `agnosai_orchestrator_cancel_crew`
  follows the port's error convention where **0 is success** and non-zero is the
  error object — the first draft checked `!= 1` and would have answered 404 for
  every successful cancellation. `cancel_crew` has **no oracle test at all**, so
  nothing upstream would have caught it either; it now has five assertions.

  Also new relative to the oracle: `get_crew`'s found path, and that a malformed
  id is **422 rather than 404** on both id-taking routes — axum's `Path<Uuid>`
  extractor rejects before the handler, the same extractor-owns-the-status
  situation `agents.rs` and `approval.rs` have.

  One honest note: the `skip_serializing_if` profile omission is **not reachable
  through this handler**, because `run_crew` always attaches a profile
  (`orch_crew_runner.cyr:1066`). No test isolates it and a mutation rendering
  unconditionally passes the suite; kept for the oracle's shape, and said so.

- **server_routes_crews, validation half (M6 bite 11a) — the request types,
  `validate_crew_request` and the cycle detector.** 73 assertions.

  **Split because the oracle's own tests split.** `crews.rs` is 528 lines, the
  largest remaining handler, and CLAUDE.md's sizing rule says break it up. The
  natural seam is the oracle's: **6 of its 10 tests are plain `#[test]`, not
  `#[tokio::test]`, and all six cover only this half** — so it lands complete
  and verified before any handler exists. `create_crew` / `get_crew` /
  `cancel_crew` are bite 11b.

  **`priority` is validated; `process` deliberately is not.** Both are
  `Option<String>`-ish in shape, and the correct treatments are opposite.
  `TaskPriority` is a typed enum, so serde rejects `"priority":"urgent"` — and
  `agnosai_task_priority_from_wire` would have silently answered Normal, the
  same coercion trap `approval.rs` hit. `process` really is `Option<String>` in
  the oracle, matched *after* deserialization with a `_ => Sequential`
  catch-all (`crews.rs:161-171`), so an unrecognised name is accepted and runs
  sequentially; rejecting it in the reader would have been the divergence.

  **`agents` and `tasks` are required, not defaulted** — neither carries
  `#[serde(default)]` — so an absent one is a 422 with no message while a
  present-but-empty one reaches validation and produces a 400 with a specific
  one. Both paths pinned, because collapsing them is the obvious simplification
  and it changes the wire.

  Error-message text and check *order* are both reproduced: agents are tested
  before tasks, so a request missing both reports the agent message, and every
  dependency index is range- and self-checked before the cycle sweep.

  One honest note in the module header: the cycle detector's two marks carry
  different weight. `== 1` (in-progress) is the correctness property — deleting
  it recurses forever and the suite catches the stack overflow. `== 2` (done) is
  **purely an optimisation**: deleting it changes no answer, so no assertion
  isolates it and a mutation removing it passes the whole suite. It is kept
  because without it the walk is exponential on a graph where each task depends
  on the previous two — 45 such tasks is ~10⁹ visits, inside the oracle's
  1000-task cap and reachable from an unauthenticated body.

- **server_routes_dashboard (M6 bite 10) — crew history and agent performance.**
  39 assertions against the oracle's 2 — **and both of the oracle's are the
  empty case**, so it never renders a single crew or agent. Every populated path
  is covered here for the first time.

  Adds `agnosai_orchestrator_crew_ids` (`src/orchestrator/orchestrator.cyr`), the
  accessor this route needed. **The oracle's read guard does not port**: both
  handlers hold `state.orchestrator.state().read().await` across the whole walk,
  which here would stall every worker's crew lookups for a dashboard render —
  the same trade `tools_registry.list` and the definitions snapshot already
  refused. The ids come out under the lock and the walk runs unlocked, so a crew
  removed mid-walk is skipped rather than rendered. Documented rather than
  glossed: the port is not claiming the oracle's snapshot consistency.

  Two oracle behaviours reproduced rather than tidied, each pinned:
  `format!("{:?}", c.status)` emits the **capitalized** `Debug` variant name —
  `Completed`, not the `completed` every other endpoint emits via
  `agnosai_crew_status_to_wire` — so it gets its own renderer rather than
  sharing one; and **`tool_count` is hardcoded 0** in the oracle, not derived
  from anything, so a dashboard consumer reading a real count would be reading
  something the Rust never sent.

  **The tests caught a real defect before it shipped.** `agent_performance` read
  result metadata with `bayan_json_v_obj_get`, but
  `agnosai_task_result_metadata` is a stdlib Str-keyed `map` whose *values* are
  JSON — mirroring the oracle's `HashMap<String, serde_json::Value>` — so the
  lookup silently found nothing and the endpoint would have returned `[]` for
  every request. Now `map_get`, with the trap written into the accessor's header.

- **server_routes_approval (M6 bite 9) — the human-in-the-loop endpoints.**
  41 assertions against the oracle's 2. The first request type carrying
  `#[serde(deny_unknown_fields)]`, so the first real consumer of
  `agnosai_route_no_unknown_fields`.

  **`ApprovalDecision` is validated, never coerced — and that distinction is the
  whole bite.** `agnosai_approval_decision_from_wire` maps anything unrecognised
  to **Rejected**, which is the right fail-closed answer for its own caller (a
  crew callback, where a garbled decision must not become an approval). Reusing
  it here would have turned `{"decision":"aproved"}` — a typo — into a rejection
  the operator never asked for, answered 200, and cleared the pending approval.
  So the route validates the spelling explicitly and 422s otherwise; a test pins
  that the task is *still pending* afterwards.

  **200 with `delivered: false` for an unknown task**, not 404 — the tempting
  shape and the wrong one; the oracle's own test asserts it. And the message
  carries the capitalized `Debug` variant name (`Decision Approved delivered`)
  even though the request spelled it snake_case, the same `{:?}`-vs-serde
  asymmetry the dashboard has.

  The oracle only ever exercises the undelivered path and an empty pending list,
  so the delivered path, the populated listing, and the whole 400/422 rejection
  surface — malformed JSON, unknown field, missing fields, invalid UUID,
  wrong-typed fields — are new.

- **server_routes_agents (M6 bite 8) — agent-definition listing and creation.**
  The first real consumer of `server_state`'s `definitions` map. 38 assertions
  against the oracle's 5.

  **This handler owns its own deserialization, unlike the rest of the tier.**
  Three of the oracle's five tests assert the status of a body that never
  reaches its handler — axum's `Json<AgentDefinition>` extractor rejects it
  first — so `agnosai_route_create_definition` takes the **raw body** and owns
  the whole contract: **400** for malformed JSON (the oracle's test accepts 400
  or 422; 400 is the more precise for a syntax error), **422** for valid JSON
  that is not an `AgentDefinition`, **500** for the oracle's unreachable
  serialization arm, **201** with the definition echoed back. Splitting it the
  other way would have left the port's most commonly hit failure paths
  untestable until the transport bite. `agnosai_agent_from_value` already gates
  on exactly serde's required set, so the 422 boundary agrees with the oracle by
  construction rather than by a second list kept in sync.

  **The oracle never tests the success path** — it has no test that posts a
  valid definition. That half is covered here for the first time: the 201 body,
  storage keyed by `agent_key` (not by `name`), replace-on-duplicate, optional
  fields surviving the round trip, and create-then-list agreement.

  One honest note in the module header: the `filter_map`-equivalent skip in
  `list_definitions` is **unreachable**, because `agnosai_agent_to_value` has no
  failure path where serde's `to_value` does. It is kept for the oracle's shape
  and because it would matter if that ever changes, but it is documented as
  unreachable rather than implied to fire — a mutation deleting it passes the
  whole suite, which is exactly why the comment says so.

- **server_routes_tools (M6 bite 7) — tool listing, runtime unregistration, and
  preset listing.** 34 assertions against the oracle's 4. `tools.rs` and
  `definitions.rs` land together because the latter is four lines of behaviour.

  **The oracle has no test for `remove_tool`**, so its 204/404 branch — the
  whole substance of that handler — is covered here for the first time,
  including remove-twice, unknown-name, and that a 404 leaves the registry
  untouched.

  **`GET /api/v1/presets` returning `[]` is exact parity, not a stub.** The
  oracle's body is `#[cfg(feature = "definitions")]`-gated and agnosai's
  `default = []` leaves that feature off, so the default cargo build — which is
  what the port targets — returns an empty array, and the oracle's own test
  asserts precisely that. The populated arm arrives with M10.

  Empty collections answer `[]` and never `null`, pinned explicitly: the
  oracle's `Vec` serializes to an empty array, and a handler returning the
  registry's empty vec unconverted would produce `null` and break clients.

- **server_routes + server_routes_health (M6 bite 6) — the routes tier opens.**
  The response vocabulary every handler will speak, the shared
  `deny_unknown_fields` guard, and `health.rs`'s three probes. 42 assertions
  against the oracle's 3.

  **Handlers are `fn(state, inputs) -> response`.** The oracle's are
  `async fn(State<..>, Json<T>) -> impl IntoResponse` and its tests drive them
  through `app.oneshot(..)`, which is why 43 of M6's remaining oracle tests are
  `#[tokio::test]` — almost none because the *logic* is async. All three of
  `health.rs`'s ported as ordinary assertions, as `server_auth`'s ten did.

  **`deny_unknown_fields` is written once, here, not four times later.** serde
  enforces it during deserialization on `TaskRequest` (`crews.rs:14`),
  `CrewRunRequest` (`:32`), `A2ARequest` (`a2a.rs:34`) and `ApprovalSubmission`
  (`approval.rs:12`); bayan has no equivalent, so without it the port would
  **accept request bodies the oracle rejects** — a fail-open divergence that no
  oracle test guards. Pinned by 10 assertions including the empty-allow-list case
  a loop bug would silently pass; mutation-verified.

  **`/metrics` serves agnosai's registry, not hoosh's —
  [ADR 011](docs/adr/011-metrics-endpoint-serves-agnosai-metrics.md).** The
  oracle returns `crate::llm::llm_metrics::gather()`, and `llm/mod.rs:26` is
  `pub use hoosh::metrics` — so in the Rust build the endpoint exposes the
  **hoosh crate's in-process registry**. Under the HTTP seam
  ([ADR 003](docs/adr/003-llm-native-http.md)) there is no in-process hoosh and
  nothing to read, so it serves `server/prometheus.rs`'s port instead. That also
  gives `AgnosMetrics` its first consumer: it has **zero references** anywhere in
  the Rust tree — dead code the oracle carried but never wired. Names are all
  `agnosai_`-prefixed, so scraping agnosai and hoosh into one Prometheus needs no
  relabeling. **Producer side is a separate bite**: the oracle records at
  `crew_runner.rs:810`/`:864` into hoosh's registry, so until the equivalent
  calls land in `src/orchestrator/crew_runner.cyr`, `/metrics` renders a well-formed
  exposition of zeros — which the oracle's own test still accepts, since it
  inspects no metric names.

  `AGNOSAI_VERSION` is the one place the version number is duplicated — Cyrius
  has no `env!("CARGO_PKG_VERSION")` equivalent — and must track the root
  `VERSION` file; CLAUDE.md's work-loop version check covers it.

- **server_state (M6 bite 5) — `AppState`, the keystone for the routes tier.**
  Small file, load-bearing position: **13 of the 18 route entries registered in
  `server/mod.rs:48-99` take `State<SharedState>`**, so no `routes/*` handler can
  be written until it exists. 31 assertions against an oracle that has **no test
  module at all** — `state.rs` is a struct plus a type alias, and every route test
  builds one as a fixture.

  **`Arc<T>` is a raw pointer.** The oracle wraps `tools` and `audit` in `Arc` and
  the struct in `Arc<AppState>`; the port plan already settled that 49 of the
  tree's 52 `Arc<` are process-lifetime shared-immutable state. `AppState` is
  built once at startup and outlives every request, so there is nothing to
  refcount.

  **`http_client` is dropped, deliberately.** `reqwest::Client` is a
  connection-pool handle; agnosai's outbound HTTP goes through
  `agnosai_guarded_fetch(arena, ...)`, which takes a per-request arena and no
  client object. The loss is thinner than it looks: of the twelve `http_client`
  references in `rust-old/src/server/`, **eleven are test fixtures** and the only
  real consumer is `a2a.rs:153`. If pooling is ever wanted it belongs in
  `guarded_fetch`, not in the state struct.

  **`definitions` is a map behind a mutex, and the mutex is the whole bite.** The
  oracle uses `DashMap`, which is lock-free and concurrent; under
  `sandhi_server_run_pooled` every worker is a real OS thread, so an unguarded
  write during a concurrent read corrupts the table. `tools_registry` set the
  precedent and this follows it. That is the one property `DashMap` gave the
  oracle free and this port has to earn, so it is tested with **8 real threads
  inserting 200 disjoint keys each** and asserted for an exact final count —
  removing the lock fails it reproducibly, 3 runs out of 3.

  Two further behaviours are pinned because they are easy to regress silently:
  the key is **cloned** on insert (a caller's Str may borrow from a request
  buffer that does not outlive the handler — the test scribbles over the caller's
  bytes and requires the stored key to survive), and `agnosai_app_state_definitions`
  returns a **detached snapshot** taken under the lock rather than a live view.
  The oracle's `DashMap::iter()` holds per-shard guards while the caller walks it,
  which here would mean holding the mutex across serialization of every entry, on
  a path every worker shares.

- **server_auth (M6 bite 4) — the RS256 JWT half. `auth.rs` is now ported whole.**
  PEM → `(n, e)` decoding, strict base64url, field-based `alg` pinning, signature
  verification, and claim validation. 112 assertions in total across both bites,
  against the oracle's 10.

  **`pem_decode_pubkey` really was ~15 lines of local glue**, as the port plan
  said: `_pem_find` / `_pem_b64_decode` take the label as a parameter and
  `rsa_pubkey_from_der` already accepts SPKI, so only the `PUBLIC KEY` label pair
  was missing. Both it and `RSA PUBLIC KEY` are accepted, matching
  `DecodingKey::from_rsa_pem`.

  **Two maintainer decisions landed, both recorded:**
  - **`iss`/`aud` TIGHTENED** ([ADR 010](docs/adr/010-jwt-require-configured-iss-aud.md)).
    jsonwebtoken's `set_issuer`/`set_audience` set only the expected value and
    never add the claim to `required_spec_claims` (`validation.rs:143-145`), so
    the oracle accepts a token carrying **no `iss` at all** even with an issuer
    configured. Since `JwtConfig` holds one static key with no `kid` routing,
    `iss`/`aud` are the only cross-tenant separation the design has. Now required
    when configured — conditionally, mirroring the oracle's `if let Some` shape,
    so the unconfigured path is unchanged. Zero oracle assertions change.
  - **The 60-second `exp` leeway REPRODUCED** as a named constant citing
    `validation.rs:120`. It is invisible from `auth.rs` — the oracle never sets
    it, it comes from `Validation::new` — so a port written faithfully from the
    oracle *source* would have compared `exp < now` and silently shipped a
    stricter server.
  - Array-valued `aud` is **inherited** as a rejection (fail-closed), including
    the single-element `["agnosai"]` form that Auth0 and Cognito emit.
  - The fixture `exp` is `253402300799` (9999-12-31), replacing the oracle's
    `u64::MAX`, which is `2*i64::MAX+1` and does not fit Cyrius's signed i64.

  **`alg` is pinned as a parsed JSON field, never a substring.** sigil exposes
  only the raw RSA primitive, so there is no `Validation::new(Algorithm::RS256)`
  to inherit; without this the port would ship an `alg:none` bypass the oracle
  does not have, and the oracle's own tests never exercise `alg`, so test parity
  would not have caught it. A vector with `{"alg":"none","kid":"RS256-2024"}`
  pins that a substring scan would not do. Verified by mutation: deleting the
  check fails exactly the three assertions that isolate it.

  **`now` is injectable** (`agnosai_auth_check_at`), which is the only way to
  drive the leeway boundary against a frozen token vector — the suite checks
  exp+30, exp+60 (accepted) and exp+61, exp+90 (rejected).

  **The key is parsed once, not per request.** The oracle rebuilds
  `DecodingKey::from_rsa_pem` inside `validate_jwt` on every authenticated
  request (`auth.rs:120-123`). `agnosai_jwt_config_prepare` hoists it — both the
  performance fix and the fix for a real hazard, since sigil's `_pem_init` guards
  its table build with a plain non-atomic flag and `run_pooled` makes every
  worker a thread. Observable behaviour is unchanged: a PEM that does not parse
  still answers 500 on every request reaching the JWT path.

  **base64url is decoded locally rather than through `bayan_base64url_decode`.**
  bayan's allocates three times per call on the no-free global bump
  (`lib/bayan.cyr:132`, `:150`, `:180`) — a per-request leak against the arena
  discipline the rest of the server follows — and is lax where a token verifier
  must not be: it strips trailing `=` and silently drops the stray character of a
  segment whose length is 1 mod 4. The local decoder allocates nothing, rejects
  both, and rejects non-canonical trailing bits, matching the `base64` crate's
  default that the oracle inherits.

  Frozen vectors live in `tests/server_auth_vectors.cyr`, signed once with the
  oracle's own keypair and confirmed with `openssl dgst -verify` before being
  committed — **agnosai contains no RSA signing and no test needs a private key.**

- **`scripts/check-symbols.sh` + a CI gate.** Two rules the compiler cannot
  enforce: no name defined twice in `src/` across **all** definition kinds (fn,
  var, enum member), and every top-level symbol `agnosai_*`/`_`-prefixed. The
  second rule closes the entire ~180-name unprefixed export surface of
  `lib/bote-core.cyr` at once, with no denylist to maintain. Runs before Build.

### Changed

- **`lib/mabda.cyr` re-synced 4.0.7 → 4.0.8** to match the 6.5.4 pin; `cyrius.lock`
  updated. `lib/` now matches the pinned snapshot exactly — 0 of the stdlib files
  differ — and the build emits no shadow or drift warning. (The remaining
  not-in-snapshot entries are the git deps: ai-hwaccel, bote-core, kavach, libro,
  majra, tyche.)
- **`docs/development/state.md`: two internal contradictions corrected.** The gate
  table said `server` was **20 of 21 files** while the handoff section 400 lines
  later said **6 of 21**; 20 is right. And the git-dep list said sigil 3.12.1 /
  bote 3.1.4 against `cyrius.cyml`'s 3.12.2 / 3.2.1 — the same hand-transcription
  drift the file's own 2026-07-30 handoff note warns about ("regenerate the tables
  from command output rather than editing rows by hand").

- **`src/` now mirrors `rust-old/src/`.** 65 of 71 modules moved out of the flat
  scaffold layout into the oracle's directory shape: `src/server_routes_crews.cyr`
  → `src/server/routes/crews.cyr`, `src/orch_crew_runner.cyr` →
  `src/orchestrator/crew_runner.cyr`, and a group's hub → `mod.cyr`. Directories
  take the oracle's spelling, so `orch_*` lands under `orchestrator/`.

  Nothing forced the flat layout — Cyrius `include` is textual and takes a path,
  and the cyrius compiler's own tree uses `src/backend/x86/emit.cyr`. The scaffold
  default had encoded the oracle's directories into filename prefixes, and
  `CLAUDE.md` then recorded that as if it were a language constraint. It read
  as one for the whole port. The correctness bar here is "matches what Rust did",
  judged file-against-file; the tree now shows that correspondence instead of
  requiring a reviewer to parse prefixes to recover it.

  **Verified by a byte-identical binary** — `sha256` unchanged at
  `dd151e53…f342a8` before and after. `include` is textual, so the same files in
  the same order preprocess to the same source; a hash match is proof the include
  order survived, which is the only way this refactor could have silently broken
  anything (a wrong order can resolve to a *different but still-compiling* symbol
  under last-definition-wins). All other gates unchanged: 1386 top-level
  definitions across 71 files, 57 suites green, coverage 100% (873/873 fns,
  64/64 files). All 65 are `git mv` renames, so `git log --follow` still works.

  Six files needed a decision rather than the rule, each noted where it lands:
  `server_router.cyr` + `server_serve.cyr` split the oracle's single
  `server/mod.rs` (bites 15a/15b), so neither claims `mod.cyr`;
  `server_routes.cyr` → `routes/mod.cyr`; `tools_builtin_basic.cyr` merges the
  oracle's `builtin/echo.rs` + `builtin/json_transform.rs`; `core_json.cyr` and
  `orch_audit.cyr` are port-local with no `rust-old/` counterpart. Port-local
  support modules (`units`, `order`, `id`, `guarded_fetch`, `chan_lossy`) stay at
  `src/` root.

  **Anything walking `src/` must now recurse.** `scripts/check-symbols.sh` and
  `scripts/check-clean.sh` had seven `src/*.cyr` globs that would have matched
  **nothing** after the move and passed — failing open, the dangerous direction.
  Both now use `find src -name '*.cyr'` / `glob(recursive=True)`, confirmed by the
  symbol count reproducing exactly. `cyrius coverage` and `cyrius tests` already
  recursed (`cyrius/cbt/quality.cyr:83`, `dir_walk_with_prunes`).

  No symbol renames: Cyrius has one flat namespace regardless of directory, so
  every `agnosai_*` prefix is untouched.
- **Toolchain pin 6.5.3 → 6.5.4, and sigil 3.12.1 → 3.12.2 with it.** Unlike the
  6.5.3 bump, this one **moves real stdlib source** and needed
  `cyrius lib sync --full`: `cyrius deps` re-layers the git deps but does not
  refresh the stdlib, so `lib/` sat at the 6.5.3 snapshot until the sync ran.
  The sigil pin had to move in the same commit — `cyrius deps` copies each git
  dep's vendored bundle into `lib/` with last-write-wins, so leaving the pin at
  3.12.1 would have overwritten the fold's 3.12.2 back down.

  Three items land on agnosai:
  - **`vec_sort_by` / `vec_select_nth` shipped**, closing agnosai's own filing
    `2026-07-28-agnosai-no-nlogn-sort-in-stdlib`. No collision — `src/order.cyr`
    is entirely `agnosai_*`-prefixed. Measured head-to-head at 100k, the stdlib
    introsort is **3.85× faster** than our heapsort (20.0 ms vs 77.1 ms) and its
    quickselect 1.34× (4.22 ms vs 5.65 ms); migrating is recorded as an open
    decision in state.md rather than taken here.
  - **sandhi 1.9.7 → 1.9.8 changes a return contract** the transport tier will
    depend on: the five serve loops previously spun a core forever on a
    persistent accept error and never returned once listening, and now return 1
    on a dead listener or after 200 consecutive resource failures. Nothing here
    calls `sandhi_server_*` yet, so it is a note for the router bite.
  - **sigil 3.12.2 fixes a 144-byte-per-call `sha256_init` leak** that **never
    affected us**: `_agnosai_auth_secret_eq` uses the banked, allocator-free
    `sha256()` one-shot. Confirmed by measuring the shared-secret path at
    **32 bytes/request** before and after.

  The long-standing `lib/sakshi.cyr` 2.4.3 shadow warning also cleared — it is
  now 2.4.7, matching the bundle. 44/44 suites and 771/771 coverage green after.
- **Toolchain pin 6.5.2 → 6.5.3.** `lib/` is byte-identical between the two tags
  (`git diff 6.5.2 6.5.3 -- lib/` is empty), so the bump moves no stdlib source and
  needed no re-verification beyond a full rebuild. It is bugfix-only upstream —
  correct diagnostic line numbers after an `include`, and an `install.sh` fix — and
  it clears the `manifest-pin: 6.5.2 (drift — wrapper is 6.5.3)` banner the
  installed CLI printed on every invocation. 43/43 suites still green after.

- **toolchain: cyrius `6.4.86` → `6.5.2`** (`cyrius.cyml`), folding in bayan 1.3.0, sandhi 1.9.7
  and sakshi 2.4.7.
  - **bayan 1.3.0 renames the cstr+len parsers `_str` → `_buf`**, so **23 call sites moved from
    `bayan_json_v_parse_str` to `bayan_json_v_parse_buf`** across nine `src/` modules and seven
    suites. The bodies are byte-identical — a pure rename, no semantic change. The rename exists
    because `X_str` is a *reserved overload slot*: Cyrius routes `X(a, …)` to `X_str` whenever `a`
    is Str-typed at the call site, so a cstr+len form may never occupy that name. While it did,
    every bare `bayan_json_v_parse(someStr)` in the ecosystem was silently rewritten into a 1-arg
    call to a 2-arg function and returned 0 for valid JSON. Here it was a compile error rather
    than a silent break, so no call site could be missed.
  - **sandhi 1.9.7 closes port-plan blocker #3, and it has now reached the port.**
    `lib/sandhi.cyr` carries `sandhi_server_options_req_arena` / `_get_req_arena` (a per-worker,
    per-request arena, default off), `sandhi_server_request_arena`, and the allocator-threaded
    `sandhi_router_dispatch_a` / `sandhi_server_router_handler_a` — all five verified present.
    The routing path can now allocate in a rewindable arena instead of the no-free global bump,
    so **M6 can be built against it rather than around it.** Residual, filed upstream and not
    sandhi's to fix: 16 B/response from the `Result` that `lib/net.cyr`'s `sock_send` returns.
  - **sakshi 2.4.7** in the bundle, though `lib/sakshi.cyr` still lands at 2.4.3 and the shadow
    warning persists — each git dep vendors its own sakshi distribution and `cyrius deps` copies
    them last-write-wins (sigil and kavach carry 2.4.3, tyche 2.2.10). Not a correctness problem:
    the diff is three added public verbs plus `_`-prefixed internal churn, and the older bundle is
    a superset of what anything here calls.
  - Two upstream issues filed the same day were **re-verified as still present on 6.5.2** rather
    than assumed fixed: `mutex_unlock`'s unconditional `FUTEX_WAKE` (392 ns, unchanged) and
    `fmt_int_buf`'s `i64::MIN` corruption (still emits `{"n":-}`). Every orchestration benchmark
    re-ran within run-to-run noise of its 6.5.1 value, which independently confirms the mutex
    path did not change.

- **Identifiers are canonical strings, not raw 16-byte UUID buffers.** `agnosai_task_id`,
  `agnosai_crew_id`, `agnosai_message_id`, task dependencies and assigned-agent ids now hold the
  36-char canonical form; `agnosai_uuid_v4_str` and `agnosai_uuid_canonical` are what constructors
  and parsers use. The byte-level verbs (`agnosai_uuid_v4`, `_eq`, `_to_str`, `_parse`) are
  unchanged for callers who genuinely want bytes.

  The buffer form was the natural port of `uuid::Uuid` and it was a standing trap: Cyrius has no
  types to stop one reaching `str_eq` or a `map_new_str` key, where its first eight bytes are read
  as a string length. That is not a compile error and not a clean crash — it is a segfault three
  call layers away, and it cost a full debugging session in `orch_scheduler`, whose `id_to_key`
  map looks like it should take an id directly because the oracle's does
  (`HashMap<TaskId, String>`). Storing the canonical string removes the trap instead of
  documenting it: ids compare with `str_eq`, key a map directly, and serialise with no conversion.

  **The wire form is unchanged** — it was already the canonical string, so every `to_json` /
  `from_json` round trip is byte-identical. Parsing still validates and now also normalises case,
  matching the `uuid` crate (parse any case, Display always lowercase).
  - **orch_budget** — token/cost enforcement checked before every inference call. **The one
    module in the port that does not use micro-USD**: the oracle carries its own unit, 1/10000
    USD, chosen so an atomic counter needs no float — and `BudgetExceeded::Cost` derives
    `Serialize` with `used_units`/`limit_units`, so the divisor is **on the wire** and cannot be
    quietly widened. The two units meet at the constructor, where a micro-USD limit converts with
    a ceil; since one cost unit is exactly 100 micro-USD that is integer ceil-division, making the
    port's conversion *more* exact than the oracle's f64 multiply-then-ceil. Limits bite at `>=`,
    so a tracker that has spent exactly its allowance refuses the next call — the opposite of
    `multi_tenant`'s `>`, and both are the oracle's. The atomics become plain fields; a concurrent
    `record_tokens` pair can lose an update where `fetch_add` would not, which is noted in-module
    rather than hidden and is harmless for a coarse ceiling.
  - **orch_approval** — human-in-the-loop gates for High-risk (and optionally Medium-risk) task
    results. **Every failure mode rejects**: a timeout, a cancelled gate, a gate at capacity, and
    an unrecognised decision spelling all come back `Rejected`, which is the oracle's behaviour
    across three separate arms and the only safe default for a gate whose job is to stop something
    unreviewed. `Rejected` is deliberately 0 so a zeroed field is a refusal, not an approval.

    `oneshot::Sender/Receiver` becomes a capacity-1 channel — exact, since a oneshot *is* a
    one-slot channel — and `tokio::time::timeout` becomes a polling wait with a 25 ms interval,
    because there is no runtime to race a sleep against a future. That change forced one ordering
    inversion worth naming: `submit_decision` sends **before** clearing the pending entry, the
    reverse of the oracle. The oracle's waiter awaits a future so the map entry is irrelevant to
    it; this waiter polls and uses the entry as its liveness signal, so removing first would let a
    poll landing between the two calls see an empty channel *and* no pending entry, conclude the
    gate was cancelled, and reject a decision that was about to arrive.
  - **orch_plan_cache** — an LRU+TTL cache of agent assignments, task ordering and model choices,
    keyed on a normalised hash of the crew spec. **The hash algorithm is not the contract; the
    normalisation is** — the oracle keys on `std::hash::DefaultHasher`, an explicitly unstable std
    detail, and `PlanKey` derives no `Serialize`, so the value never leaves the process. What is
    observable, and is reproduced, is that reordering a spec does not change its key.

    **One deliberate divergence closes a real collision the oracle has.** The oracle delimits each
    individual string but nothing delimits the agent section from the task section, so
    `(["a","b"], ["c"], m)` and `(["a"], ["b","c"], m)` feed the hasher identical bytes and
    collide — needing only an agent key that reads like a task description. That is not a
    hash-quality nit: two different crews share a cache entry, so one gets the *other's* agent
    assignments and task ordering. This port folds each section's element count in first. It is
    free, because nothing outside the process can observe the value. Found by an assertion written
    to check the property rather than to confirm the implementation.

    Re-inserting an existing key replaces rather than appends — the oracle gets that from
    `HashMap::insert`, and without it a hot key would fill the cache with copies of itself. An
    expired entry is removed on read, and eviction takes the *first* minimum `last_accessed`, so
    entries sharing a coarse-clock timestamp evict earliest-inserted first, matching `min_by_key`.
  - **orch_memory** — a per-agent conversation buffer for tasks needing more than one round trip,
    with three eviction strategies. Two asymmetries pinned because they read like bugs and are
    not: **`Full` ignores a configured cap entirely** (the cap is inert unless a trimming strategy
    is chosen), and **`HeadTail` at `max_messages == 1` keeps the LAST message, not the first** —
    sacrificing the head the strategy is named for, since there is no room for both ends. The trim
    guard is `<=`, so a buffer sitting exactly at its cap is untouched, and trimming runs on every
    push so the buffer is never observed over its cap.
  - **orch_hierarchical** — manager-driven delegation, one assignment per task in task order.
    **The manager is the fallback, never a candidate**: it is excluded from the worker pool so it
    cannot win a task on score, but with an empty pool it takes every task itself — so a crew with
    only a manager still runs rather than erroring. A test pins the sharp version of that: a
    perfectly-matched manager loses to a poorly-matched worker, which is the whole point of the
    mode. Each task is ranked independently, so one agent can take several and there is no
    round-robin or capacity limit.
  - **orch_orchestrator** — the crew registry and lifecycle, **completing M5's 15 modules**.
    Accepts a spec, audits `crew_accepted` **before** registering it, registers it Pending, runs it
    through a `CrewRunner`, audits `crew_finished`, stores the final state, then removes the cancel
    token and the crew's event channel. That order is the contract: getting it wrong still produces
    a working crew run and a broken audit trail, so the tests pin the sequence rather than the
    outcome.
    A **cyclic spec never reaches the registry** — it audits only the acceptance and returns no
    state, because the oracle's `?` propagates before anything can be recorded as finished.
    Cancelling an **unknown** crew is an error rather than a silent no-op.
    Eviction at `MAX_RETAINED_CREWS` takes only **finished** crews, so a registry full of running
    ones grows past the cap rather than dropping live state.
    The seam removes what was never agnosai's: the shared `ResponseCache` and `CostTracker` are
    gone, and the `OnceLock` lazy client init with them — the port's client is two Strs, so there
    is nothing expensive to defer.
  - **orch_crew_runner** (bites 2 and 3 of 3) — `execute_task` and the `CrewRunner`, completing
    **M5**. The runner carries the crew spec plus the optional client, event sender, cancel flag
    and audit chain, and dispatches to the three process modes.
    **Parallel and DAG waves use real OS threads** — `alloc` has been thread-safe since cyrius
    6.0.64, which is what makes that viable. There is no semaphore in the port, so the batch size
    *is* the concurrency limit: tasks run in batches of `max_concurrency`, every thread joined
    before the next batch, none left detached. A thread that fails to spawn runs inline rather than
    dropping the task, because a missing result would silently shorten the crew's output.
    Cancellation is a shared flag pointer, checked before each sequential task and again inside
    each worker — so a crew cancelled mid-wave does not start work that was merely queued.
    Behaviours pinned because they are easy to get wrong: an **empty crew completes** (`all()` over
    an empty set is true, so it must not read as failed); a **cyclic DAG returns no state at all**,
    only an error, so a consumer can tell "the spec was wrong" from "the work failed"; only
    **successful** tasks enter the DAG's completed set, which is what makes a failure cascade;
    **hierarchical falls back to sequential** with a warning, matching the oracle's unimplemented
    Phase 2 rather than wiring in `orch_hierarchical`'s delegation; and the **parallel path does
    not audit**, reproducing the oracle's asymmetry rather than "fixing" what a consumer's trail
    contains.
    `execute_task` carries the placeholder arm, the prompt-guard sanitisation of all four
    user-supplied fields, the retry seam via `callptr`, and the output-schema validation loop —
    which rebuilds each retry prompt from the **original**, never the accumulated one, so the
    prompt cannot grow exponentially. `metadata` reports **`cost_micro_usd`**, not the oracle's
    f64 `cost_usd`; the key is **omitted entirely** when the gateway reports no cost, because 0 is
    a real cost for a local model and a fabricated zero would be indistinguishable from a free
    inference.
  - **orch_audit** — a tamper-evident HMAC-SHA256 hash chain for crew and task events.
    agnosai owns this rather than delegating across the seam, and not by preference: hoosh's
    `/v1/audit` is **GET-only** and its `audit_record` has **no metadata slot**, so every agnosai
    event's payload would be discarded. That is parity, not divergence — in the Rust build the two
    chains were already separate instances with separate keys.
    **One deliberate fix to the Cyrius hoosh**, which resets `expect_prev` to genesis
    unconditionally in `verify` and so reports any evicted chain invalid forever. The Rust oracle
    carries a `first_valid_hash` forward on eviction; that is what is ported, and a test drives the
    ring past its cap to prove the chain still verifies. Where the two hoosh implementations
    disagree, the Rust one is the oracle.
    The entry hash uses the oracle's **sorted** key order (`BTreeMap`), not declaration order —
    getting that wrong yields a chain that verifies against itself and nothing else.
  - **llm_hoosh** — speaks hoosh **2.6.0**: `usage.cost_micro_usd`, `usage.provider`, and the
    `X-Hoosh-Cache` response header, surfaced as `agnosai_inference_response_cost_micro_usd`,
    `_provider` and `_cache`.
    **This deletes a planned module.** M5 bite 15b was going to port hoosh's pricing table into
    `src/llm/pricing.cyr` — 16 rows, per-provider fallbacks and a truncating cost expression copied
    verbatim so the numbers would reconcile against `/v1/costs`. A copy of another project's price
    list, guaranteed to drift the first time hoosh changed one. The gateway now reports the figure
    it already computed, so the port reads it instead. Filed as a hoosh issue on 2026-07-29, fixed
    upstream in 2.6.0, consumed here the same day.
    Two representation decisions that a caller can get wrong:
    an absent cost is **`AGNOSAI_NO_LIMIT` (-1), never 0** — a local model served through Ollama is
    genuinely free, so treating 0 as "unknown" would under-report every local inference; and
    `AGNOSAI_HOOSH_CACHE_UNKNOWN` is **distinct from `_MISS`** — "this was a real inference" and
    "this gateway is too old to tell me" are different facts, and only the first justifies billing.
    An unrecognised header value, including a cache tier a future hoosh might add, reads as UNKNOWN
    rather than MISS, so a new tier can never be mistaken for billable work.
  - **server_prompt_guard** — **pulled forward from M6**, the third module to come across that way
    after `server_ssrf` and `server_sse`. It is a hard blocker for `execute_task`, which calls it
    five times: `wrap_system_prompt` once and `sanitize` four times (context, task_description,
    expected_output, failed_output). 31 injection patterns, matched ASCII-case-blind over raw
    bytes, first match in table order wins.
    Output is **byte-exact**, and the reason is new since the oracle was written: hoosh caches
    responses server-side keyed on a hash of the whole request body, so this module's wrappers are
    now part of the cache key and a single byte of drift silently drops the hit rate to zero
    rather than failing anything. Every literal is pinned by a full-string assertion.
    **The port cannot panic where the oracle can.** The oracle truncates with
    `&text[..MAX_INPUT_LENGTH]`, and slicing a Rust `str` off a UTF-8 boundary panics — reachable
    from a user-supplied task description longer than 50,000 bytes whose 50,000th byte lands
    mid-codepoint. Cyrius Strs are byte slices, so the port truncates and carries on with one
    mangled character. A test covers exactly that input.
    Two byte-oriented bypasses are reproduced rather than fixed, because the oracle's own tests pin
    them as expected: a zero-width space or a newline between the words of a pattern defeats it.
  - **orch_crew_runner** (bite 1 of 3) — the module's **pure leaves**:
    `pick_best_agent`, `infer_provider`, `build_system_prompt`,
    `strip_provider_prefix`, `select_model`. crew_runner is 1468 lines, the largest in the port, so
    it goes in verified bites: `execute_task` next, then the runner struct and the three process
    modes.
    **Two of the seven leaves are deliberately not written.** `topological_sort` is a one-line
    delegation to the scheduler, which the port already has as `agnosai_topological_sort_tasks` —
    a second sorter would be two implementations of one algorithm that drift.
    `mood_adjusted_temperature` is unreachable: it needs a bhava `PersonalityProfile`, and the
    ported `AgentDefinition` has no personality field at all, so porting the f64 clamp arithmetic
    now would mean code no caller can reach and no test can honestly exercise.
    `pick_best_agent` **reuses `agnosai_rank_agents`** rather than scoring again — `rust-old`'s own
    benchmark benchmarks it as `rank_agents(...).first()`, which is both the licence and the proof.
    One visible consequence, recorded because sakshi is an audit trail here: on a malformed
    `required_tools` the oracle emits one warning per agent and this emits exactly one, because
    `rank_agents` hoists the extraction the oracle repeats per agent.
    Three provider vocabularies and two complexity vocabularies are documented as **deliberately
    different lists** in the module header, because unifying any pair is a silent divergence:
    `deepseek` is one word as a model needle and a strip segment but `deep_seek` on the wire, and
    an agent with `complexity = "simple"` correctly routes as Simple for model selection while
    scoring as medium for agent selection.
  - **orch_durable_state** — one pretty-printed JSON snapshot per crew at
    `{base_dir}/{crew_id}.json`, plus the `CrewState` (de)serialisers.
    `bayan_json_v_build_pretty(v, 2)` turns out to be **byte-identical** to
    `serde_json::to_vec_pretty` for this shape — 95 bytes for the oracle's own sample, 2-space
    indent, no trailing newline — so the snapshot format is exact rather than approximated.
    **Not built on patra**, contrary to the port plan's `durable_state (→ patra)`: patra is a full
    embedded SQL database over its own paged format with no export verb, and its `jsonl` mode is
    append-only, so it cannot produce the overwritable readable file the oracle's own tests assert.
    Plan line corrected; **no M5 module touches patra.** `StateStore` is not ported either — it is
    RPITIT, so not even `dyn`-compatible, with one implementor and zero callers tree-wide.
    Three stdlib gaps were filled locally: a recursive `mkdir -p` (the stdlib has only single-level
    `sys_mkdir`), a whole-file read that keeps `Err(EISDIR)` distinct from `Ok(vec![])` (which
    `file_read_all` collapses to 0, along with silently truncating), and a portable `mkdir` wrapper
    (`sys_mkdir`'s second argument is the mode on Linux and the path length on agnos — same name,
    and it compiles either way). Both stdlib gaps filed upstream.
    Two deliberate divergences, both tested: `crew_id` is validated
    ([ADR 008](docs/adr/008-durable-state-crew-id-validation.md)) because the oracle validates
    nothing and `save`/`load` are otherwise an arbitrary write and an arbitrary read for a caller
    passing a wire-supplied id; and `agnosai_deserialize_crew_state` requires `status` and
    `results`, which `serde` does and `agnosai_crew_state_from_value` does not — it defaults a
    missing `status` to `Pending` and maps an unknown spelling to `Pending`, silently rewriting a
    corrupt snapshot into a plausible one.
  - **server_sse** (`CrewEvent`, `EventBus`) — **pulled forward from M6**, the way `server/ssrf`
    was for M4: `crew_runner` holds a `broadcast::Sender<CrewEvent>` and `orchestrator` holds an
    `EventBus`, so neither of M5's two largest modules compiles without them. `event_stream`,
    which wraps a receiver in an axum SSE response, stays with M6.
    A `broadcast` channel becomes a **vec of per-subscriber channels**, the same forced shape
    pubsub took, since Cyrius channels are single-consumer. Three tokio behaviours a port loses
    silently are pinned by tests: a receiver starts at the ring's **tail** (events sent before it
    subscribed are not replayed), a send with **no receivers drops the event** rather than
    buffering it for a future subscriber, and a send **never blocks** — a subscriber that has
    stopped reading loses its oldest events. The last of those is why the receiver is a struct
    rather than a bare channel: it carries the lag count that tokio reports as `Lagged(n)`, and
    `agnosai_event_sub_lagged` takes-and-clears to match that error being delivered once.
    `drop(rx)` becomes `agnosai_event_sender_unsubscribe`, without which `cleanup_orphans` would
    be permanently inert.
- **chan_lossy** — **this closes port-plan blocker #4.** `agnosai_chan_push_lossy` gives
  `tokio::sync::broadcast::Sender::send`'s three properties that a blocking `chan_send` lacks: it
  never blocks, never fails for lack of room, and evicts the *oldest* entry when the ring is full.
  A 1:1 port of `tx.send(...)` onto `chan_send` would have converted never-block-lossy into
  block-forever — a crew whose event stream has no live reader would wedge the thread publishing
  to it. Built from the public channel verbs (`chan_try_send` reports -2 on full, `chan_try_recv`
  discards the oldest) rather than reaching into the 56-byte channel layout, which two separate
  thread backends implement. `orch_pubsub` is the first consumer; `EventBus` will be the second.
- **guarded_fetch** — the shared implementation of
  [ADR 007](docs/adr/007-audit-redirect-revalidation.md): an HTTP fetch that re-runs
  `agnosai_is_safe_url` on **every redirect hop**, refuses an https→http downgrade, fails closed
  on a `Location` it cannot resolve confidently, and bounds the whole chain by one deadline
  rather than re-arming per hop. Extracted from `tools_builtin_security_audit` at the **second**
  instance rather than the third, deliberately: two copies of a security control drift, and the
  drift is silent. `tools_remote_registry` is the second consumer, and the ADR named it when it
  was written. The 200 security_audit assertions pass unchanged across the move.
- **tools_remote_registry** — `agnosai_fetch_package`: an SSRF-guarded GET with the oracle's
  10 MB cap and 30s timeout, returning size, content type and bytes.

  **The oracle's module doc overstates the oracle.** It claims the module "fetches `.agpkg` ZIP
  bundles or raw WASM modules … validates them, and registers the contained tools in the
  `ToolRegistry`". The file contains no ZIP reader, no WASM parser and no registration, and it is
  `pub mod` with zero consumers anywhere in the Rust tree. So this is a **complete** port of the
  unit, not one waiting on `.agpkg` and WASM support — those formats gate the unwritten half of a
  doc comment, not any behaviour that exists to be matched. The roadmap's "can only deliver a
  guarded fetch" was right about the outcome and wrong about the reason.

  Both of the oracle's size checks are reproduced — the `Content-Length` pre-check and the
  post-download check against what actually arrived — because the second exists precisely to catch
  a server that under-declares. `content_type` keeps `Option<String>` semantics: absent is 0,
  which stays distinct from an empty value. Two divergences, both documented in-module: `HTTP 404`
  rather than the oracle's `HTTP 404 Not Found`, since sandhi carries the code but not the reason
  phrase and inventing a reason table would be guessing at what the server sent; and the response
  cap is set one byte above the package limit so that an exactly-10 MB package — which the
  oracle accepts, its check being `>` — is not turned into a transport error by sandhi.
- **server_ssrf** — `agnosai_is_safe_url` / `agnosai_is_private_host` / `agnosai_is_private_ipv4`
  / `agnosai_is_private_ipv6`. **Pulled forward from M6** because two M4 modules gate on it
  (`builtin/load_testing.rs` and `remote_registry.rs` both guard their outbound request with it).
  Hardened past a literal reading of the oracle: Rust gets octal / hex / short-form /
  decimal-integer host normalisation free from the `url` crate's WHATWG parser, so
  `http://0177.0.0.1/`, `http://0x7f000001/`, `http://2130706433/` and `http://127.1/` all resolve
  to loopback before the private-range check runs. A naive dotted-quad port would have classified
  every one of those as a hostname and let them through — the classic SSRF bypass. The trigger for
  the permissive parse is an all-numeric final label, which RFC 1123 forbids in a real domain, and
  a host that must be an address literal but will not parse as one fails closed.
- **order** — `agnosai_sort` (iterative in-place heapsort) and `agnosai_select_nth` (Hoare
  quickselect, median-of-3), plus `agnosai_percentile_i64`. **This closes port plan blocker #8**
  and a standing Phase 0 gate. Rust had `sort_unstable` / `select_nth_unstable`; Cyrius's stdlib
  has neither, and the plan measured an O(n^2) insertion sort over agnosai's 100k-entry
  percentile vector at 52.6 s.
- **llm** (M3, Phase 2) — **complete**. `src/llm/mod.cyr` hub plus three submodules:
  - **llm_router** — `agnosai_route` / `agnosai_default_model` / `agnosai_parse_complexity`:
    task-complexity model routing over ModelTier, TaskType, Complexity and TaskProfile.
  - **llm_retry** — `agnosai_with_retry` / `agnosai_compute_delay` / `agnosai_is_retryable`:
    exponential backoff with jitter, and the retryable-error classifier. The oracle's async
    generic `with_retry` becomes a function pointer plus opaque context with a zero-allocation
    result contract — Cyrius has no futures, and a tagged `Result` per attempt would allocate on
    the bump allocator on the hot inference path.
  - **llm_hoosh** — the hoosh seam client. Replaces the oracle's `pub use hoosh::…` facade, which
    cannot survive the port: hoosh in Cyrius is a binary with no `dist/`, so it is consumed as a
    remote HTTP seam (per `thoth/src/hoosh.cyr`). Defines the inference types agnosai consumes
    locally (`agnosai_chat_*`, `agnosai_inference_request_*`, `agnosai_inference_response_*`,
    ProviderType), builds the OpenAI-compatible request body, extracts content / deltas / usage /
    errors / the model catalogue, frames SSE `data:` lines, and does the round trip over sandhi.
    One I/O call (`agnosai_hoosh_chat`); everything else is pure and unit-tested offline.
- **scripts/stack.sh** — brings up the AGNOS services agnosai needs for live testing (today hoosh
  only; daimon and bote hooks marked for M4/M6) and `check` drives the live round trip. Modelled
  on `thoth/scripts/stack.sh`, sharing the same `$STACK_HOME` so both can drive one gateway.
- **tests/smcyr/llm_live.smcyr** — the M3 exit check: a live chat-completion round trip through
  `agnosai_hoosh_chat`, not curl, so it exercises agnosai's own client. SKIPs (exit 0) when no
  gateway is reachable; fails loudly when one answers and the exchange is wrong.
- **units** — the shared `AGNOSAI_NS_PER_SEC` / `_MS` / `_US` time constants. No oracle module;
  extracted once `learning_profile` and `core_error` had each grown their own — under two
  different names for the same value — and `llm_retry` would have been the third consumer.
- **id** — `agnosai_uuid_*`: UUID v4 and v5 (RFC 4122) over the stdlib's kernel-entropy
  `random_bytes` plus `sha1`. This closes a Phase 0 scaffold gate. It exists rather than being a
  dependency because **mneme is unusable** — no lib block, no `dist/` bundle, and AGPL-3.0 against
  agnosai's GPL-3.0-only. No mneme text was copied. Verified against the published
  v5(DNS, "www.example.com") vector.
- **core** (M2, Phase 1) — **complete**. `src/core/mod.cyr` hub plus all six oracle submodules:
  - **core_error** — `agnosai_error_*`: all 15 `AgnosaiError` variants with byte-exact `Display`
    parity, including a reimplementation of Rust's `Duration` `Debug` rendering for `Timeout`
    (`30s`, `1.5s`, `100ms`, `1.5µs`, `100ns`).
  - **core_message** — `agnosai_message_*`: `Message` and `MessageTarget` over bayan's JSON value
    tree, with serde's externally-tagged snake_case wire forms and declaration-order fields.
    Timestamps reproduce chrono's serde output exactly (RFC3339, `SecondsFormat::AutoSi` — 0, 3, 6
    or 9 fractional digits), which `lib/chrono.cyr`'s second-precision `iso8601` cannot do alone;
    without it a `Utc::now()` timestamp would not survive a round trip.
  - **core_task** — `agnosai_task_*`: `Task`, `TaskResult`, `TaskDAG`, `ProcessMode` and the three
    enums. `TaskPriority` keeps the oracle's explicit discriminants because it derives `Ord`, so
    the tier ordering is observable behaviour rather than an implementation detail.
  - **core_resource** — `agnosai_hw_*` / `agnosai_resource_budget_*` / `agnosai_accelerator_*`:
    devices, requirements, inventories, placement matching and budgets.
  - **core_agent** — `agnosai_agent_*`: `AgentDefinition` and `AgentState`, including the
    `hardware_requirement()` precedence rule (explicit `hardware` field over the legacy GPU
    fields, with `gpu_memory_min_mb` only applying when `gpu_required` is set).
  - **core_crew** — `agnosai_crew_*`: `CrewSpec`, `CrewState`, `CrewProfile`, `CrewStatus`.
  - **core_json** — shared JSON field helpers. No oracle module; extracted once task, resource and
    agent all needed the same `Option`/map/bool plumbing that serde's derives had provided.
- **id** — `agnosai_uuid_*` (listed above) also unblocked `core_message`, `core_task` and
  `core_crew`, all of which key on `Uuid`.
- **scripts/bench-history.sh** — rewritten to drive `cyrius bench` and append to a fresh root
  `bench-history.csv`. `cyrius bench` already handles discovery, timing and unit formatting, so
  only the unit normalisation and date/version stamping remain — the criterion name/timing
  pairing logic is gone. The Rust-era harness is preserved verbatim at
  `rust-old/scripts/bench-history.sh`.
- **learning** — the first real Cyrius code of the port (M2 beachhead, Phase 1). All five
  submodules of `rust-old/src/learning/` ported, with `src/learning/mod.cyr` as the hub mirroring
  `mod.rs`:
  - **learning_capability** — `agnosai_capability_scorer_*`: confidence scoring over a Str-keyed
    map, with the bounded 64-observation recent window and the 5-observation trend verdict.
  - **learning_profile** — `agnosai_profile_*`: per-agent success rates and durations, with the
    10,000-record-per-agent eviction cap.
  - **learning_strategy** — `agnosai_ucb1_*`: UCB1 bandit, `mean + sqrt(2 * ln(N) / n)` over the
    `f64_sqrt` / `f64_ln` builtins.
  - **learning_replay** — `agnosai_replay_buffer_*`: prioritized experience replay sampling over
    tyche's `rng_uniform`, with lowest-priority eviction and the zero/NaN fallback path.
  - **learning_optimizer** — `agnosai_qlearner_*`: tabular Q-learning over a u64-keyed table with
    an interned-string front end.
- **tests** — 112 assertions across five `.tcyr` suites, covering all 35 `#[cfg(test)]` tests of
  the oracle plus branches the oracle never reaches: the UCB1 formula itself, the `max_by`
  tie rule, replay's zero-priority and NaN fallbacks, and the Q-table's packed-key distinctness.
  `cyrius coverage` reports 100% reference coverage (56/56 fns), against the 80% gate.
- **benches/learning.bcyr** — the 10 benchmark shapes of `rust-old/benches/learning.rs`, starting
  the Cyrius baseline. Not comparable to the frozen Rust CSV.

- **Money is integer micro-USD** across the cost path (`ResourceBudget::max_cost_usd`,
  `CrewProfile::cost_usd` and both per-key cost breakdowns), per the 2026-07-28 decision.
  Amounts accumulate exactly with no float drift. Serialization still routes through an f64
  under the original `*_usd` wire names, so bayan's Grisu2 emits the shortest round-tripping
  form — `0.0025`, `5.0`, `0.000001` — byte-identical to serde. **This corrects the port plan's
  prediction** that micro-USD would cost a `0.002500` vs `0.0025` textual divergence: converting
  only at the wire boundary avoids it entirely.
- **core** — divergences from the Rust API, each documented at the top of its module:
  `Option<T>` numeric fields use a `-1` sentinel (`AGNOSAI_NO_LIMIT`); `Option<String>` fields use
  `0`; `from_json` returns `0` in place of `Result::Err`; `HashMap<Uuid, _>` keys become the
  canonical UUID string, which is what serde emitted. Every `skip_serializing_if` in the oracle is
  honoured exactly, since those omissions are wire-visible.
- **core_agent** — `personality` is not ported (bhava is post-v2), but the field still serializes
  as `"personality": null`, which is what the default Rust build emitted. Incoming values are
  accepted and ignored. This resolves port plan open question 2 the conservative way, preserving
  byte-exact default-build wire parity; say so if you want the field dropped from the wire instead.
- **core_resource** — the `#[cfg(feature = "hwaccel")]` half is not ported (ai-hwaccel re-exports,
  `TrainingMemoryEstimate`, the `detect`/`from_hwaccel` probes). `hwaccel` is not in the default
  build, so it sits outside the v2.0.0 parity bar alongside bhava. 19 of the oracle's 28
  resource tests port; the 9 hwaccel-gated ones defer with the feature.
- **learning** — three deliberate shape divergences from the Rust API, each documented at the top
  of its module. `Option<T>` returns become presence-return plus an out-param, keeping the query
  paths allocation-free where a tagged `Option` would heap-allocate. `Duration` becomes an i64
  nanosecond count and `DateTime<Utc>` becomes epoch nanoseconds. `CapabilityScorer::all_scores`
  splits into `agnosai_capability_scorer_keys` + `_score`, which together cover the same surface
  without minting a pair per entry. Wire behaviour is unchanged; `learning` has no consumers
  outside itself (verified by the port plan's grep), so no downstream code is affected.
- **tests/agnosai.tcyr**: replaced the stock `proj-tcyr` epilogue with the clamp-safe form. The
  stock epilogue passes the raw failure count to `exit`, which the kernel masks `& 0xFF` — so
  exactly 256, 512 or 768 failures would have scored as PASS.

- Final Rust release line before the Cyrius port. `bench-history.csv` is frozen at this point and
  moves to `rust-old/`; the Cyrius tree starts a fresh baseline. tokio-era numbers are **not**
  comparable across the port — see `docs/development/cyrius-port-plan.md`.

### Fixed

- **An unauthenticated SIGSEGV on `GET /api/v1/crews/{malformed}/stream`**,
  found by the test written for it. `agnosai_route_resolve` matches
  `/api/v1/crews/*/stream` on *shape* — it never parses the `*` — and every
  other crew route validates in its own handler. The stream path did not, so a
  non-UUID segment reached `agnosai_uuid_canonical`, which answered 0, and
  `str_clone(0)` faulted. Any unauthenticated client could crash the process
  with one request.

  Fixed at both layers: the transport now rejects with **422** before streaming
  (matching `agnosai_route_get_crew` and the oracle's `Path<Uuid>` extractor),
  and `agnosai_sse_crew_stream` no longer faults on an unparseable id even if a
  caller skips the gate. Mutation-verified — removing the gate turns the 422
  assertion red instead of crashing, which is the second layer doing its job.

- **Graceful shutdown — the last gap in bite 16, closed by an upstream fix
  agnosai filed itself.** `./build/agnosai` now drains on SIGINT and SIGTERM,
  logging `"received shutdown signal, draining"` then the oracle's
  `"server shut down gracefully"` — a line that until now had nothing true to
  report. [ADR 013](docs/adr/013-graceful-shutdown-via-signalfd-and-stop-flag.md)
  supersedes [012](docs/adr/012-no-graceful-shutdown-on-sandhi.md), which shipped
  earlier the same day recording that this was *impossible*.

  It was impossible, and the reason was never missing signal support — that was
  available all along. A `sandhi_server_run*` loop simply could not be made to
  return: it read no flag, its only exit was a fatal accept, and its listen fd
  was loop-local and never published. ADR 012 named the one upstream change that
  would reverse it; agnosai filed it, **sandhi 1.9.9** implemented it, and
  **cyrius 6.5.6** vendors it.

  **Three orderings are load-bearing, and each is a real failure if inverted.**
  (1) `sys_sigprocmask` sets the *calling thread's* mask and new threads inherit
  it, so signals are blocked **before** `run_pooled` spawns workers — installed
  after, SIGTERM would kill a worker mid-request instead of draining. (2) The
  block must precede the `signalfd`, or the signal is delivered conventionally
  and kills the process. (3) sandhi closes the handoff channel **before** the
  listen fd, so workers' `chan_recv` returns 0 and they exit rather than parking
  on a channel nobody will feed.

  `agnosai_serve` gains a third return meaning: **0 = asked to stop**, 1 =
  failed. Callers written against the old "any return is fatal" contract still
  behave correctly, since the failure value is unchanged.

  Installing signals is **not** folded into `agnosai_serve` — the suites call it
  with an unbindable address to prove a failed bind returns 1, and should not
  each leave a process-wide signal mask and a parked thread behind. A failed
  install warns and boots anyway: a server that cannot drain beats no server,
  and the oracle has no corresponding refusal.

  Verified live: both signals exit **0** in ~100 ms, and a request racing the
  shutdown still completes **200**. The in-process test signals itself with
  `sys_kill(sys_getpid(), SIGTERM)` and polls the flag — which doubles as proof
  the mask is installed, since without it that line would terminate the suite
  rather than fail an assertion.

- **`_agnosai_exit_process` now composes `sys_exit_group`** instead of a
  hand-rolled `syscall(SYS_EXIT_GROUP, …)`. The wrapper landed in cyrius 6.5.6
  from agnosai's filing. The `#ifdef CYRIUS_TARGET_LINUX` guard stays and is
  still load-bearing: `syscalls_linux_common.cyr` is included only by the two
  Linux target files, so the wrapper does not exist on agnos.

- **`main` binds and serves — M6 bite 16, and the first time the binary is a
  server.** `./build/agnosai` printed `agnosai ready` and exited; it now builds
  the event bus, orchestrator, tool registry and auth config, hands them to
  `agnosai_app_state_new`, and calls `agnosai_serve` on `INADDR_ANY:PORT`.
  Verified live rather than inferred: `/health` → 200 `{"status":"ok"}`,
  `/metrics` renders the registry, `/api/v1/tools` lists all four builtins, and
  `/api/v1/crews/{id}/stream` returns the deliberate 501 that bite 15c will
  replace.

  **`agnosai_serve_parse_port` is public while the rest of the env plumbing is
  not**, and the asymmetry is the point: nothing in `src/main.cyr` is reachable
  from a `.tcyr` — that file runs `main()` at include time — and the `u16` parse
  is the one piece with a real silent-divergence risk. Neither stdlib parser
  matches Rust, in *opposite* directions: `str_to_int` (`lib/str.cyr:280`) skips
  non-digits, so `"80a80"` answers 8080, and `atoi` (`lib/string.cyr:132`) stops
  at the first, answering 80. Neither can report failure at all. Both would bind
  a port the operator never asked for.

  Overflow is checked **per digit against 65535, never by capping digit count**.
  An earlier draft used a 5-digit cap and that is not `u16::from_str`'s grammar:
  Rust bounds the *value* through `checked_mul`/`checked_add` and accepts
  unbounded leading zeros, so `PORT=065535` is `Ok(65535)` there and the cap
  would have silently fallen back to 8080. Both spellings are now pinned by
  assertions and confirmed against the running binary.

  **`PORT=` set-but-empty does not fall through to `AGNOSAI_PORT`.** `.or_else`
  fires on `Err`, and `getenv` already distinguishes the cases — unset returns
  0, `FOO=` returns a non-zero pointer to `""` (`lib/io.cyr:621`), which is
  exactly `Err(NotPresent)` vs `Ok("")`. A `strlen(v) == 0` test in the first
  branch would have diverged. Eight port cases and nine auth cases were each run
  against the binary; the same distinction is why `AGNOSAI_JWT_PUBLIC_KEY=`
  builds no JwtConfig (the oracle's `.filter(|k| !k.is_empty())`).

  Two calls the oracle does not make, both deliberate. The resource budget is
  `agnosai_resource_budget_default()` rather than the `0` every existing suite
  passes as a shortcut — `agnosai_orchestrator_timeout_secs` dereferences it, so
  a `0` faults the moment a crew runs. And the JWT key is decoded eagerly via
  `agnosai_jwt_config_prepare`, which memoizes both outcomes and, because
  `_pem_init` guards its table with a plain non-atomic flag, removes a
  first-request race between worker threads. A bad key logs and boots anyway,
  matching the oracle's answer-500-per-request behaviour rather than refusing to
  start.


- **`SYS_EXIT` exits one thread, not the process — corrected before it could
  bite.** `src/main.cyr`'s epilogue ended `syscall(SYS_EXIT, code)`, which is
  `exit(2)`. That was harmless while `main` did nothing and stops being harmless
  the moment `agnosai_serve` runs: `sandhi_server_run_pooled` returns 1 from
  three places (`lib/sandhi.cyr:14192`, `:14203`, `:14213`), and the last two
  return into a process that already has up to 100 worker threads alive — some
  parked in `chan_recv`, some mid-request. Exiting only the main thread there
  leaves a process running with no acceptor: a hang, not a crash.

  Now `_agnosai_exit_process` calls `exit_group(2)` behind a target guard. The
  guard is load-bearing rather than decorative — the constant exists on every
  Linux target (231 x86_64, 94 on the aarch64 cross build named in
  `cyrius.cyml [release].cross_bins`) but **not on agnos**, which defines
  `SYS_EXIT` alone. Verified end to end: a privileged-port bind as a normal user
  returns and the process exits **1**, rather than hanging.

- **`tests/server_serve.tcyr` passed its bind-failure test for the wrong
  reason.** Three sites handed `str_from("192.0.2.1")` to `agnosai_serve`, whose
  `addr` is a **network-order IPv4 u32**, not a string — it goes unmodified to
  `sock_bind` → `sockaddr_in` → `store32(sa + 4, addr)` (`lib/net.cyr:99`). What
  actually landed in `sin_addr` was the low half of a 16-byte heap `Str` header
  pointer, so the assertions held against a garbage address while the comment
  claimed they held against TEST-NET-1. Replaced with `0x010200C0` (the same
  byte order as `INADDR_LOOPBACK()` = `0x0100007F`), and `agnosai_serve`'s doc
  now states the contract so the next caller cannot repeat it.

  This one mattered more than a tidy-up: the test is safe **only** because the
  bind fails before `thread_create`. A version that accidentally bound would
  spawn 100 workers, each reserving a 10 MiB request buffer, and then never
  return — `cyrius tests tests` would hang forever.

- **The dependency pins named versions nobody was building.** `cyrius.cyml`
  pinned **bote 3.2.1** and **kavach 3.9.3** while `lib/` held **bote 3.3.0** and
  **kavach 3.11.0** — both vendored bundles byte-identical to their upstream tag
  dists, verified by sha256 against `git show <tag>:dist/...`. The pins now say
  3.3.0 and 3.11.0, which is what was already being compiled and tested.

  **The mechanism matters more than the two numbers.** Every `[deps.NAME]`
  carries `path = "../NAME"` alongside `git` + `tag`, and **the local path
  wins**. A developer whose sibling checkout has moved ahead silently builds a
  version the manifest does not name; CI, which has no sibling checkouts,
  resolves the *tag* and builds something else. Here that was kavach **3.11.0
  locally against 3.9.3 in CI**, and neither skew was same-session: the
  `~/.cyrius/deps/kavach/3.11.0/` clone is dated **2026-08-02**, and `lib/`
  carried bote 3.3.0 from its **2026-07-31** release onward, while `state.md`
  went on recording it as "released and not yet pinned".

  This is the **inverse** of the sigil rule already on the books, and both are
  real: a stale tag can *overwrite* a newer folded copy (sigil's case) or be
  quietly *overridden* by a newer local path (kavach's case). The lockfile did
  not catch the second — `cyrius.lock` recorded 3.9.3's sha256 against a 3.11.0
  file on disk and nothing surfaced it, because every other gate reads `src/`
  and the build compiles whatever bytes `lib/` holds.

  **Neither bump changes any path agnosai executes**, which is why the tests
  stayed green through a version skew nobody had noticed. kavach 3.10.0/3.11.0
  are `--agnos` target build fixes — nine additive `kv_*` shims (`kv_unlink`,
  `kv_rmdir`, `kv_waitpid`, `kv_getgid`, `kv_lstat`, `kv_fork`, `kv_dup2`,
  `kv_execve`, `kv_setsid`) — and agnosai calls only `score_agent`,
  `score_agent_with_tools`, `sandbox_display` and `sandbox_strength`, none of
  which the diff touches. bote 3.3.0 adds `dispatcher_set_server_info` and is
  additive by construction: an unconfigured dispatcher emits the pre-3.3.0 wire
  byte for byte. Duplicate-fn warnings held at **35**, all lib-vs-lib; 57 suites
  and coverage 100% unchanged.


- **A cyclic DAG ratcheted the `crews_active` gauge upward forever.** Introduced
  and caught within this change: the first cut recorded `crew_started` before the
  DAG-cycle early return, which exits without recording a completion — so one
  malformed spec permanently inflated the gauge for the life of the process. The
  error path now balances it. It still emits no `crew_completed` **event** (a
  cyclic spec is an error, not a crew that failed); the event stream and the
  gauge are different contracts and only the event one is suppressed. Pinned by a
  mutation-verified assertion in `tests/orch_crew_runner.tcyr` — deleting the
  balancing call fails it.
- **`agnosai_chan_push_lossy` reported a dropped event as delivered.** When the
  post-eviction retry also came back full — another producer refilled the ring
  between the two calls — it fell through to `return 1`, which the contract
  defines as "stored, after evicting the oldest". Nothing was stored. The single
  consumer of that distinction is `agnosai_event_sender_send`, whose whole job is
  counting what a slow SSE reader lost, so the one caller that exists to measure
  loss was told a lost message had landed.

  New `AGNOSAI_CHAN_DROPPED` (-2), distinct from `AGNOSAI_CHAN_CLOSED` (-1) and
  from 1. `agnosai_event_sender_send` now counts **both** 1 and
  `AGNOSAI_CHAN_DROPPED` toward `AGN_ER_LAGGED`, because a message was lost
  either way — testing only `== 1` would have under-reported the worse of the two.

  Only reachable with concurrent producers on one topic: a single producer always
  wins the slot its own eviction freed. That is exactly why it was worth writing
  down rather than discovering later from a lag count that did not add up. Pinned
  by four asserts in `tests/orch_pubsub.tcyr` on the contract (the three non-zero
  returns are mutually distinct, and the ordinary success path still returns 0).

- **server_serve — sandhi's accessors return NUL-terminated cstrings, not `Str`,
  and the adapter passed all three straight through.** `sandhi_server_get_method`,
  `_get_path`, and `_find_header` each `alloc_via` a NUL-terminated copy
  (`lib/sandhi.cyr:12358-12427`); reading one as a `Str` reads its first eight
  bytes as a data pointer and the next eight as a length. The method compare
  silently answered "no method" — **every request would have been 405** — and
  `str_len(path)` returned 21815634, faulting in the router. Fixed by wrapping
  with `str_from_a` (which borrows the bytes, no copy) and comparing the method
  with `streq` rather than `str_eq`. All three are mutation-verified: reverting
  any one fails the end-to-end suite.
- **server_router — path matching re-split every pattern on every request.** The
  matcher built a vec of `Str` for both sides, so each of the 18 patterns was
  re-segmented per call and a request matching nothing walked all of them.
  Rewritten to walk both sides in place, allocating only the captured parameter
  on the one pattern that matches. A segment must now match in full — mutation
  testing found `/heal` reaching `/health` had no covering test.
- **The doc, lint, and coverage gates were never in CI.** `.github/workflows/ci.yml`
  ran the symbol check, build, and test — not `fmt`, `lint`, `doc`, `vet`,
  `deny`, or `coverage`, despite CLAUDE.md's work loop specifying them at steps
  2 and 6 and calling coverage out as "its own CI step". The drift was real:
  **31 undocumented public symbols** across five modules and four untracked lint
  deferrals, none of which any pipeline would have reported. All 35 fixed, and
  `scripts/check-clean.sh` now gates the class — verified to fail on an
  undocumented symbol, a formatting violation, and an untracked deferral.
- **`cyrius.cyml` pinned `ai-hwaccel = "2.3.15"` while `lib/` and `cyrius.lock`
  carried 2.3.16.** The manifest was the only stale copy, so a clean checkout would
  have resolved **2.3.15 — the version that still carries the bayan-1.3.0
  `json_v_parse_str` break** this project filed and consumed the fix for. The build
  in the working tree was correct; it simply was not reproducible from the manifest.
  Now pinned 2.3.16, matching upstream's current tag.
- **docs/development/state.md — table drift.** The gates all reproduced exactly
  (2684 assertions across 43 files, 752/752 coverage, fmt/vet/deny clean), but every
  hand-transcribed table had drifted: six per-suite assertion rows (`id` 26→37,
  `llm_hoosh` 120→124, `orch_audit` 52→54, `orch_crew_runner` 184→188,
  `orch_orchestrator` 51→49, `server_output_filter` 67→63 — the deltas happened to
  cancel, which is why the headline stayed right), the locked-dep count (79→105),
  libro's version (2.8.2→2.8.4), and the duplicate-fn count (35→36).
- **`path_exists` duplicate-fn verdict was inverted.** state.md said kavach's wins
  and that the two are "same contract, different implementation". Both are wrong,
  and both were disproved by running a probe: **ai-hwaccel's wins** (it is included
  later), and the contracts genuinely differ — kavach's `sys_access(path, 0)` tests
  existence only, while ai-hwaccel's delegates to `file_exists`, which opens
  `O_RDONLY`. A path that exists but is unreadable answers 1 under one and 0 under
  the other. agnosai has no `path_exists` call sites, so nothing misbehaves today.
- **`_agnosai_is_digit` is defined twice in our own source** —
  `src/server/ssrf.cyr:39` and `src/server/output_filter.cyr:140` — and is the 36th
  duplicate-fn warning, the only one that is not a dep's. The bodies are
  semantically identical today, so nothing misbehaves, but two copies of a scanner
  that agree by accident is the condition ADR 007 exists to prevent. Documented for
  hoisting at the next touch of either module.
- **docs/development/roadmap.md** still described M5 as "16 of 18 bites" with
  `durable_state (→ patra)`, a mapping the port plan corrected on 2026-07-29 and
  which the roadmap never picked up. M5 is complete and touches no patra.
- **CLAUDE.md work-loop step 2 said bare `cyrius lint`**, which takes a file — bare
  it prints usage and exits 1, so a gate written that way lints nothing. Step 11
  gated on a "recipe" file that exists nowhere in the repo; it now names the real
  sync set, and flags that `scripts/version-bump.sh` is the un-ported Rust-era
  script (it still edits a root `Cargo.toml` that no longer exists).
- **docs/development/cyrius-port-plan.md** was still headed "Phase 0 in progress"
  and listed the `vec_sort_by` / `vec_select_nth` ask as "still to file" — it had
  been filed the same day it was written (`2026-07-28-agnosai-no-nlogn-sort-in-stdlib.md`).

- **Four duplicated top-level constants in `src/`, three with different values —
  and the compiler warns about none of them.** Found by a flat-namespace audit
  run as the prerequisite for porting `mcp.rs`.

  Cyrius has one global symbol table and last-definition-wins. It emits
  `warning: duplicate fn` for a repeated **fn** and is **silent** for a repeated
  `var` or enum member — so `grep "duplicate fn"` on the build log, the obvious
  check, structurally cannot catch this class.

  | constant | | |
  |---|---|---|
  | `AGN_AC_SIZE` | `server_auth.cyr` = **24** | `orch_audit.cyr` = **48** |
  | `AGN_CE_SIZE` | `server_sse.cyr` = **24** | `orch_plan_cache.cyr` = **32** |
  | `AGN_RR_SIZE` | `server_routes.cyr` = **24** | `tools_remote_registry.cyr` = **40** |
  | `AGN_REQ_SIZE` | `core_resource.cyr` = 40 | `llm_hoosh.cyr` = 40 |

  Three of the four are **struct sizes passed straight to `alloc()`**. Nothing
  misbehaved, but only by accident of include order: each file's own `alloc()`
  happens to be parsed after its own definition and before the redefinition.
  Reordering `src/main.cyr`'s includes, or adding a module that used one of these
  names, would have silently under-allocated a heap struct with no diagnostic.
  All eight now carry module-unique names; behaviour is unchanged (52/52 suites,
  837/837 coverage, before and after).

- **`_agnosai_is_digit` hoisted into `src/units.cyr`.** It was defined
  byte-identically in both `server_ssrf.cyr` and `server_output_filter.cyr` — a
  silent last-definition-wins pair, benign only while the bodies agreed. This was
  documented as "hoist at the next touch" and the new gate forced the issue.
  agnosai's own duplicate-fn warnings are now **zero** (build total 36 → 35; the
  remaining 35 are all lib-vs-lib).

- **`src/main.cyr`'s entry-point `var r` renamed** to `_agnosai_exit_code`. A
  bare single-letter top-level `var` is a global in the flat namespace.

- **orchestrator/crew_runner**: `cargo check --no-default-features --features kavach` failed to
  compile. The `sandbox_strength` block was gated on `kavach` alone but reaches into
  `crate::sandbox::`, which `lib.rs:27` gates on `sandbox`; only the `full` feature (which enables
  both) hid the breakage. Gate is now `all(feature = "kavach", feature = "sandbox")`. This was
  blocker #7 of the Cyrius port plan — the Rust tree must be green before it can serve as the
  port's parity oracle.
- **server/ssrf**: collapsed the private-IP `match` into a single boolean so the IPv4 and IPv6
  arms share one return path (clears `clippy::collapsible_match` on Rust 1.96).
- **orchestrator/scheduler**: `ready_tasks` sorts with `sort_by_key(Reverse(priority))` instead of
  a hand-written comparator (clears `clippy::unnecessary_sort_by` on Rust 1.96). Ordering is
  unchanged — both are stable sorts, highest priority first.

### Security

- **server_auth — six defects found by an adversarial review of the first cut of
  the JWT half, all fixed and all pinned by a test that fails if the fix is
  removed** (verified by mutation, not assumed). Recorded in full because five of
  the six were introduced in this release and would otherwise leave no trace.
  - **Unauthenticated heap exhaustion, ~53× amplification.** The header was
    parsed *before* the signature was verified, and `bayan_json_v_parse_buf`
    builds its tree on the no-free global bump. A 1,164-byte header segment
    leaked **62,248 bytes per request** on a path returning 401 — no credential
    required, and nothing reclaims it. Fixed by verifying the signature first,
    which is cryptographically safe here because the algorithm is never *chosen*
    from the header: this path always runs RSASSA-PKCS1-v1.5/SHA-256 with the
    configured key, so a token declaring `alg:none` still needs a valid RSA
    signature to get anywhere. Measured after: **32 bytes, flat**, independent of
    header size, and pinned by `_t_jwt_preauth_allocation_is_bounded`.
  - **A second unauthenticated leak, 536 bytes/request.** `agnosai_jwt_config_prepare`
    memoized success but not failure, so `AGNOSAI_JWT_KEY_BAD` was written and
    never read: a PEM that base64-decoded and then failed RSA parsing was
    re-decoded on every request. One mistyped `AGNOSAI_JWT_PUBLIC_KEY` was enough.
  - **`exp` overflow, fail-open.** bayan's `_jp_atoi` computes `n = n*10 + digit`
    in wrapping i64 with no overflow detection and still tags the result
    `JTAG_INT`, so the `is_int` gate did not catch it. A payload carrying
    `"exp":20000000000000000000` wrapped to `1553255926290448384` — a
    year-51-billion timestamp — and the token was **accepted** where the oracle
    answers 401. Now range-guarded to `[0, 253402300799]`.
  - **Weak keys accepted.** The oracle verifies through ring's
    `RSA_PKCS1_2048_8192_SHA256`, which refuses any modulus under 2048 bits;
    sigil enforces no minimum at all. A **512-bit** key was accepted and its
    tokens verified. Now floored at 2048-bit.
  - **A zero clock silently disabled expiry.** `clock_epoch_secs` is documented
    to return 0 when the RTC is unreadable — "unknown", not 1970 — and on the
    agnos target it is a bare `sys_time_unix` with no retry. Fed through, the
    expiry test became `exp < -60`, false for every non-negative `exp`. Now
    refused with a 500. Note this one initially had a test that *looked* right
    and caught nothing: on a host with a working clock the branch is unreachable,
    so the guard was split into `agnosai_auth_check_clocked` to make it drivable.
  - **Claim types unchecked.** The oracle deserializes the payload into a typed
    `Claims` before validating, so any type mismatch is a 401; the port read it
    untyped and accepted `"sub":123`, a negative `iat`, and a non-string `scope`
    or `iss`. Now type-checked against every field the oracle declares.

  Still divergent and **documented rather than fixed**: duplicate JSON members
  resolve first-wins where serde errors; unknown JWS header members are not
  type-checked; the modulus ceiling is 4096-bit against the oracle's 8192-bit,
  because sigil's `_rsa_recover_em` refuses anything wider.

- **server_auth (M6 bite 3) — the shared-secret half of `auth.rs`.** `AuthConfig`,
  `JwtConfig` and its builders, case-sensitive `Bearer ` extraction, the
  `HeaderValue::to_str()` visible-ASCII gate, and the shared-secret comparison.
  All five of the oracle's shared-secret tests port directly, plus 47 assertions
  the oracle has no equivalent for — 52 in total.

  **Shaped as `fn(config, inputs) -> status`, not as a transport handler.** The
  oracle's five tests are `#[tokio::test]` + axum `oneshot` only because its
  middleware signature is async; the decision it makes is synchronous. Writing it
  as a pure function makes the whole thing testable before any sandhi adapter
  exists, and it is the pattern the remaining `routes/*` bites should follow —
  most of M6's 43 remaining `#[tokio::test]`s are async for the same incidental
  reason.

  **The secret comparison is constant time; the oracle's is not.** `constant_time_eq`
  (`auth.rs:18-31`) bounds its loop with `a.len().max(b.len())` while its own doc
  comment claims "no early return on length mismatch that would leak secret
  length" — the content compare is constant time, the loop bound is not, so an
  attacker who controls the token length can recover the secret's by timing.
  `ct_eq_bytes_lens` is not the fix either; it early-returns on a length mismatch
  (`lib/ct.cyr:76`), a sharper signal of the same fact. The port compares SHA-256
  digests over a fixed 32 bytes instead. **This is not a wire divergence** — the
  accept/reject set is byte-identical, since `sha256(a) == sha256(b)` iff `a == b`
  — only the timing leak is gone. Recorded as
  [ADR 009](docs/adr/009-auth-constant-time-secret-compare.md).

  **The JWT branch is a loud 500, never a silent pass.** `validate_jwt` is bite 4.
  A stub returning 401 would be indistinguishable from a working rejection and one
  returning 200 would be an authentication bypass, so the unported path answers
  `HTTP_INTERNAL` and `_t_jwt_path_is_a_loud_stub` pins that it is never `HTTP_OK`.
  Read state.md's "Four decisions waiting on the maintainer" before writing bite 4:
  `iss`/`aud`-absent-passes, the `exp: u64::MAX` fixture, the array-`aud` 401, and
  jsonwebtoken's 60-second default leeway are all deliberate calls.

  Three oracle behaviours reproduced rather than fixed, each pinned by a test: the
  `Bearer ` prefix is **case-sensitive** (RFC 7235 says the scheme is not, but the
  oracle's `starts_with` is, so `bearer ` is a 401 in Rust today); `AuthConfig`'s
  default is **fail-open**; and a header failing `to_str()` takes the
  missing-header arm rather than being compared.

- **M6 (`server`) — first bite.**
  - **server_prometheus** — six counters plus the Prometheus text exposition `/metrics` serves.
    **Atomics, not a mutex.** The oracle's counters are `AtomicU64`/`Relaxed`, and the port uses
    `atomic_fetch_add` for the same reason rather than locking: the crew runner's parallel and DAG
    modes record from real worker threads, and an uncontended mutex pair costs ~394 ns here against
    a measured **5 ns** for the atomic — ~79× on a path that fires once per task. The one
    non-additive operation, the active-crews decrement, is a CAS loop, since Cyrius has no
    `fetch_update`; it saturates at zero, because a plain decrement would *wrap* and the gauge would
    read as nonsense rather than merely wrong.
    **Cost is integer micro-USD end to end.** The oracle already stores micro-USD, but its entry
    point takes an f64 USD and multiplies while `gather` divides back to format `{:.6}` — two float
    conversions bracketing an integer store. The port takes micro directly (the one signature
    change) and formats by splitting the integer, so the value that arrives is the value stored and
    printed. That matters because hoosh 2.6.0 reports `usage.cost_micro_usd` as an integer and the
    port carries micro-USD everywhere: the f64 round trip would have been the *only* place in the
    cost path where representation error could enter. Tests pin `0.000001`, `0.999999`, `2.000000`
    and `1234.567890` rendering exactly.
  - **server_output_filter** — the return leg of `server_prompt_guard`: that guards what goes *to*
    the model, this scans what comes *back*. Detection and redaction of system-prompt leakage, ten
    API-key prefixes, and PII (email, phone, SSN). Substring-based rather than regex, which the
    port has no choice about since cyrius 6.5.0 removed the `regex_*` surface — and which is what
    the oracle chose anyway.
    **Three oracle behaviours are reproduced rather than fixed**, each pinned by a test so a
    tidy-up fails loudly: a system prompt of **50 bytes or fewer is never checked** (the window
    loop's range is empty at that length, and the oracle's own test asserts this as intended); the
    **last window is never checked**, so leaking exactly the prompt's tail goes unseen; and
    **`Bearer ` redacts only itself**, because its own trailing space is the first whitespace the
    span-bounding scan finds — the token survives and is only removed if it happens to match
    another prefix like `sk-`.
    **One divergence, and it is a fix.** The oracle's SSN redactor walks bytes and pushes each as a
    `char`, silently mangling any multi-byte UTF-8 that passes through — its email redactor does
    not, because it walks `chars`. Cyrius Strs are byte slices with no re-encoding step, so
    non-ASCII survives; a test drives a two-byte character through redaction to prove it.

- **tools** (M4, Phase 3, in progress) — `src/tools/mod.cyr` hub plus two submodules:
  - **tools_native** — `agnosai_tool_*`: ParameterSchema, ToolSchema, ToolInput, ToolOutput, and
    the tool itself. The oracle's `NativeTool` **trait** becomes a function-pointer vtable
    (schema/execute plus an opaque ctx, dispatched with `callptr`) since Cyrius has no traits,
    and `execute` becomes **synchronous** — there are no futures, and under
    `sandhi_server_run_pooled` a blocking tool body on a worker thread is the direct equivalent
    of an awaited future on a tokio task.
  - **tools_registry** — `agnosai_tool_registry_*`: registration, lookup, allow-list gating.
    The oracle's lock-free `DashMap` becomes a hashmap behind a **futex mutex**, which is
    mandatory rather than optional: `run_pooled` makes every worker its own OS thread, so an
    unguarded write during a concurrent read would corrupt the table. Schema callbacks run
    outside the lock, since a tool's `schema_fp` is arbitrary user code.
- **tools_builtin_basic** — the `echo` and `json_transform` builtins, registering through the
  registry and gated by the allow-list. `echo` returns the whole JSON value rather than a string,
  matching the oracle's `Value` clone.
- **tools_builtin_load_testing** — the `load_testing` builtin: HTTP load generation against a
  target URL with concurrent users, reporting throughput, error rate, status-code histogram and
  min/avg/p50/p95/p99 latency. **The first production user of the port plan's blocker #3 arena
  pattern.** One OS thread per simulated user — a load generator that ran sequentially would not
  be one — with each worker owning two arenas: a persistent one, sized from its request budget,
  holding its latency samples, and a scratch one `reset_via`'d after every request. The scratch
  arena is load-bearing, not a refinement: a single arena would accumulate every response body
  for the whole run, which is unbounded growth the oracle does not have, since Rust drops each
  response as it goes.

  Three deliberate divergences, all documented in-module:
  - The percentile index is the oracle's `(len * p / 100).min(len - 1)`, **not**
    `order.cyr`'s nearest-rank convention. For n=100 they differ — index 50 against 49 — and the
    reported figure has to be the oracle's.
  - Throughput and error rate are carried as integers (thousandths of a request/second, parts per
    million) and converted to float only at the wire boundary, the same treatment money gets.
  - Status counts live in a vec of `[code, count]` pairs rather than a map, because the stdlib has
    no `map_u64_keys`. Benchmarked rather than assumed: see **Performance**.

  The worker loop checks `vec_push_a`'s return value. The arena sizing has ~2.5x headroom, so
  exhaustion is unreachable through the public constructor — but `vec_push_a` returns -1 *and does
  not push* when an arena is full, and the loop exits on `vec_len(latencies) >= budget`. Ignoring
  the failure would mean spinning until the deadline issuing real HTTP requests whose results are
  all discarded: maximum load generated, nothing measured.

  The SSRF guard runs before anything touches the network, which means the tool cannot be aimed at
  loopback. That is deliberate, and it is why the oracle's two axum-mock-server tests do not port
  directly — the suite drives the real thread fan-out against a synthetic executor instead, and
  `scripts/stack.sh check` covers the network seam separately.
- **tools_builtin_security_audit** — the `security_audit` builtin: HTTP security-header analysis,
  a CORS probe via OPTIONS, information-disclosure detection, scoring and a risk band. Split at
  the network boundary — `agnosai_audit_analyze` takes two already-fetched header sets and
  `agnosai_run_security_audit` is the thin shell that fetches them — which is what makes the
  oracle's five loopback-mock-server tests portable, since the tool's own SSRF guard rightly
  refuses loopback. Scores are carried as integer percentages and converted to f64 only at the
  wire boundary, the same treatment money and load_testing's throughput get; the oracle's
  arithmetic is integral at every step, so an f64 carrier could only drift.

  **Redirect handling deliberately diverges from the oracle in both directions —
  [ADR 007](docs/adr/007-audit-redirect-revalidation.md).** reqwest follows up to 10 redirects
  and validates only the URL the caller supplied, so a target that passes `is_safe_url` and then
  answers `302 Location: http://169.254.169.254/` walks the oracle into the cloud metadata
  service and reports its headers back — an SSRF bypass in a tool whose job is finding them.
  sandhi's opposite default (never follow) would have been differently wrong: auditing
  `http://example.com` when it redirects to HTTPS would score the redirect stub and report a
  well-configured site as 0/7, critical. The port follows hops and re-runs the guard on each one,
  refuses an https→http downgrade, fails closed on a `Location` it cannot resolve confidently,
  and reports a refused hop as a distinct error rather than a generic failure.

  Three inherited defaults were corrected rather than absorbed, each of which would have produced
  a silently wrong answer:
  - `max_response_bytes` is raised off sandhi's 256 KiB, which treats an over-cap response as a
    hard protocol error. The oracle cannot fail that way at all — reqwest's `send()` resolves on
    the response head and never reads the body — so any homepage over 256 KiB would have returned
    "security audit failed" where the oracle returns a full result.
  - The 15s budget spans the whole redirect chain, matching `Client::timeout`, rather than being
    re-armed per hop. Per-hop would have allowed 165 seconds against the oracle's 15, twice over.
  - Scheme comparison on the security paths is case-insensitive, because `sandhi_url_parse` is and
    therefore `is_safe_url` accepts `HTTPS://`. A byte-exact test would have skipped the downgrade
    refusal and sliced the origin one byte short, resolving a relative `Location` against
    `HTTPS:/` and pointing the next request at a different host.

  Information disclosure honours the oracle's `let Ok(v) = val.to_str()` gate: a header value
  carrying a non-visible-ASCII byte is skipped, so it raises no vulnerability and costs no points.
  Without the gate such a target would score 5 below the oracle.
- **tools_agnos** — the shared client behind the nine AGNOS ecosystem tools. synapse, mneme and
  delta are nine tools with one shape (a cloned `reqwest::Client`, a `base_url`, a JSON GET or
  POST, and two fixed error strings); the Rust side factored out only the `OnceLock<Client>`
  because everything else was cheap to repeat behind a derive. Repeating it nine times in Cyrius
  is not cheap, and this is the third instance, which is where CLAUDE.md says the abstraction is
  earned. Carries the `application/x-www-form-urlencoded` serialiser reqwest's `.query()` gave
  the oracle for free — the stdlib has no percent-encoder — and the
  `contains('/') || contains("..")` path-segment guard mneme and delta both apply.

  **The transport is a function pointer**, so the tests drive all nine tools end to end —
  parameter extraction, URL construction, query encoding, body construction, the traversal
  guards, the response reshaping — with no service running. The oracle's own suites test only
  names, descriptions and schemas, because every execute path there needs a live loopback service.

  **These tools deliberately do NOT run the SSRF guard.** They target AGNOS services on loopback
  by design, so `agnosai_is_safe_url` would reject all three default base URLs; the test asserts
  exactly that, so the omission reads as a decision rather than an oversight. The guard belongs
  on tools that fetch a URL the *caller* chose. What the caller does control — the path segments
  — is guarded where the oracle guards it.

  Two inherited defaults corrected: a 30s timeout, where reqwest's `Client::new()` applies none
  at all and a hung service would hang the agent forever; and `max_response_bytes` raised off
  sandhi's 256 KiB for the same reason as in security_audit.
- **tools_builtin_synapse** — `synapse_infer`, `synapse_list_models`, `synapse_status` against the
  OpenAI-compatible controller on :8420. `synapse_infer`'s completion extraction reproduces the
  oracle's `.unwrap_or("")` tolerance exactly: a missing `choices`, an empty array, a missing
  `message`, a non-string `content`, or a response that is not an object at all all yield an empty
  completion rather than an error, because the raw response ships alongside it.
- **tools_builtin_mneme** — `mneme_search`, `mneme_get_note`, `mneme_create_note` against the note
  store on :8400. `tags` is forwarded whatever its JSON type, matching the oracle's
  `parameters.get("tags").cloned()`, which never type-checks; validating would reject a request
  the oracle accepts.
- **tools_builtin_delta** — `delta_list_repos`, `delta_trigger_pipeline`, `delta_get_pipeline`
  against the code platform on :8070. `delta_trigger_pipeline` sends `{}` when no branch is given:
  the parameter's own description says "defaults to main", but the oracle inserts nothing and the
  code is what ships. Guard order is the oracle's array order, so with both `owner` and `repo`
  invalid it is `owner` that is named.
- **orch** (M5, Phase 4, in progress) — `src/orchestrator/mod.cyr` hub. Two modules so far:
  - **orch_output_validation** — the structured-output check a task's `output_schema` drives, plus
    the retry prompt built from a failure. `ValidationResult` flattens to the port's
    `Option<String>` convention, so **0 means Valid**. The fence extractor reproduces two
    behaviours that are one character apart in Rust: the `?` on the closing-fence lookup abandons
    the whole search rather than trying the next opening marker, while an *empty* block does fall
    through — and the fall-through's re-scan can capture a block that still contains a fence,
    which is pinned as-is rather than tidied. Divergences are message text only: the parse error
    carries bayan's detail behind the oracle's wrapper wording, and the schema renders in
    insertion order where serde_json (BTreeMap-backed, no `preserve_order`) sorts keys.
  - **orch_pubsub** — topic pub/sub with `*` (one segment) and `#` (zero or more) wildcards.
    A pattern maps to a **vec of per-subscriber channels** rather than the oracle's single
    broadcast sender, because Cyrius channels are single-consumer: a value one receiver takes is
    gone for the rest. The observable contract is unchanged — every subscriber sees every matching
    message, and `pattern_count` still counts patterns, which is what the 10,000 cap is expressed
    in. The oracle's 16-entry stack-array fast path is not reproduced; it is an allocation
    optimisation with no observable difference.
  - **orch_multi_tenant** — per-tenant token/cost/concurrency limits and the check that enforces
    them. `max_cost_usd` becomes integer micro-USD, which lands more cleanly here than anywhere
    else it has been applied: `TenantBudget` derives no `Serialize`, so there is no wire boundary
    to convert at and the field exists purely to be compared. Every limit is breached by
    *exceeding* it, never by reaching it — all the oracle's comparisons are `>`, and the check
    order (unknown tenant, tokens, cost, concurrency) is observable when several are breached at
    once.
  - **orch_ipc** — Unix-socket IPC, 4-byte big-endian length prefix then JSON. Connection setup
    delegates to majra's `ipc_bind`/`ipc_accept`/`ipc_connect`, which own the `sockaddr_un`
    construction and the agnos fail-closed path. **The framing does not**, for two reasons that
    would both have been silent: majra caps a frame at 1 MiB where the oracle allows 16 MiB — and
    the oracle has a test for a >64 KiB payload precisely because large frames are expected — and
    majra collapses every failure into one error where the oracle distinguishes six, two of which
    a caller acts on differently (a clean peer disconnect is not a fault; an over-cap frame is a
    misbehaving peer). The port also keeps the oracle's zero-length-frame rejection, which majra
    lacks; without it a peer can hold a reader in a loop that consumes four bytes and yields
    nothing.
  - **orch_scoring** — five weighted factors scoring an agent's fit for a task. The weights are
    the **constants**, not the rustdoc: `score_agent`'s doc claims 0.40/0.30/0.15/0.15 over four
    factors while the `WEIGHT_*` constants are 0.35/0.25/0.10/0.15/0.15 over five, and the
    oracle's own `expected_score` test helper recomputes from the constants. **Personality always
    scores the neutral 0.5** — that is the oracle's own `personality: None` arm, which is the only
    value the default Rust build ever produced and what its test helper hardcodes; the
    bhava-backed trait arms defer with bhava, and `agnosai_personality_score` is the single
    function to fill in when it lands. A perfect match therefore scores 0.925, not 1.0.
    `rank_agents` breaks ties on ascending index because the oracle sorts with `sort_by`, a
    **stable** merge sort, while `order.cyr`'s heapsort is not stable — without the tie-break,
    which of two equally-good agents gets the task would vary with the sort's internal swaps.
  - **orch_scheduler** — five FIFO priority tiers plus DAG-aware ordering, Kahn's algorithm for
    both. Determinism runs in two directions here and both are reproduced deliberately.
    `kahn_sort`'s two sorts — the zero-in-degree seed and each node's successors — exist so a
    HashMap's arbitrary iteration order cannot leak into the output, including the detail that
    later waves are *appended* without re-sorting, so the result is sorted within each wave rather
    than globally. `ready_tasks` and `topological_sort_tasks` are the opposite: the oracle leaves
    their tie order genuinely unspecified (a HashMap collect, and a `BinaryHeap` breaking ties on
    raw UUID bytes), so the port picks a stable documented order instead — reproducible run to
    run, which the oracle is not, and consistent with its contract either way. The adjacency
    values are sets, not lists: a duplicated edge must not double-count an in-degree, or the
    target never becomes ready.

### Performance

- **The whole `core` group builds on a per-request arena — a 10-agent, 10-task
  crew serialization drops 44,032 → 0 bytes on the global bump**, and runs 11%
  faster (171 → 152 µs). `core/json`, `core/task`, `core/resource`, `core/agent`,
  `core/message` and `core/crew` are threaded end to end: 27 `_a` forms, each with
  the bare name delegating through `default_alloc()`.

  Every `_a` form is pinned as **agreeing byte-for-byte with its global twin** —
  that is the correctness claim the whole conversion rests on, and it is the only
  assertion that would catch a substitution which silently changed a *value*
  rather than just where it was allocated.

  **Two bugs found doing it, both worth recording:**

  1. **`fn agnosai_agent_to_value_a(a, a)` — Cyrius accepted a duplicate parameter
     name silently.** The original parameter was already `a` (the agent pointer),
     and prepending an allocator also called `a` compiled clean; every
     `load64(a + AGN_AGENT_OFFSET)` then read the *allocator* and the suite
     SIGSEGV'd with no assertion output. The conversion now picks a non-colliding
     allocator name. This is the sharp edge of one flat namespace plus no arity or
     shadowing diagnostic — a rename that looks mechanical is not.
  2. **`map_keys` is the recurring residue.** It materialises a key vec through
     `vec_new()` on the global bump and has no `_a` form, so it survives every
     other substitution and silently caps the win. It appeared again in
     `agnosai_task_dag_to_value` and in crew's two cost/int map helpers after the
     first fix. `src/core/json.cyr` now exposes `_agnosai_map_slots` /
     `_slot_live` / `_slot_key` / `_slot_val` over the documented hashmap layout
     (`lib/hashmap.cyr:22-35`), guarded on `key_type == 2`, so the layout has one
     place to be wrong instead of four. Expect it in any module that serialises a
     map.

- **A task response can now be built entirely on a per-request arena — 1944 → 0
  bytes on the global bump.** Toolchain pin **6.5.4 → 6.5.5**, which folds
  **bayan 1.4.0** and its completed `_a` JSON surface. `lib/` matches the pin
  exactly (0 of 99 stdlib files differ, 0 drift warnings).

  Measured same-box, `agnosai_task_to_json` over 20k iterations:

  | path | bytes/response | ns/response |
  |---|---|---|
  | global (back-compat wrapper) | 1792 | 7758 |
  | arena + `reset_via` per response | **0** | **6922** |

  Wire is **byte-identical** between the two paths — asserted, not assumed.

  Threaded: the five allocating helpers in `src/core/json.cyr`, the three
  `*_to_wire` spellings, `agnosai_task_to_value` and `agnosai_task_to_json`, each
  as an `_a` body with the bare name delegating through `default_alloc()` — the
  stdlib's own convention (`str_from_a`, `alloc_via`).

  **The last 152 bytes were `map_keys`.** After everything else moved,
  `_agnosai_map_to_value` still called it, and it materialises a key vec through
  `vec_new()` on the global bump with no `_a` form to thread. It now walks the
  map's slots directly — that is the **documented public layout**
  (`lib/hashmap.cyr:22-35`: header `{entries_ptr, capacity, count, key_type}`,
  slot `{key_ptr, value, state}`, 24 bytes, `state == 1` occupied), not a reach
  into internals, and it skips the intermediate vec entirely so it helps the
  global path too — that is why the non-arena row above reads 1792 rather than
  the previously measured 1944. Guarded on `key_type == 2`: the u64 map has a
  16-byte slot and no state field, and the same header notes `map_keys` /
  `map_values` / `map_iter` do not work on it either.

  Pinned by assertions in `tests/core_task.tcyr` and **mutation-verified twice** —
  putting a single key Str back on the global bump fails the zero-growth
  assertion, and so does restoring the `map_keys` call.

  This is one module. 48 more `*_to_value` fns and ~645 constructor call sites
  remain; `core/json` + `core/task` was the first bite because it is the one with
  an existing benchmark to measure against.
- **`src/order.cyr` now delegates to the stdlib sort — 184 → 98 lines.**
  `vec_sort_by` / `vec_select_nth` shipped in cyrius **6.5.4**, closing agnosai's
  own filing (`2026-07-28-agnosai-no-nlogn-sort-in-stdlib`). The vendored
  heapsort, Hoare quickselect, median-of-3, partition and swap are deleted.

  Measured same-box before/after (`benches/order.bcyr`):

  | benchmark | vendored | stdlib | |
  |---|---|---|---|
  | `sort_100k` | 79.6 ms | **20.3 ms** | 3.9× |
  | `sort_10k` | 6.30 ms | **1.71 ms** | 3.7× |
  | `sort_100k_already_sorted` | 79.1 ms | **3.31 ms** | **23.9×** |
  | `three_percentiles_100k` | 10.7 ms | **7.81 ms** | 1.4× |
  | `select_nth_100k` | 6.89 ms | **5.09 ms** | 1.4× |

  The already-sorted row is a difference in kind, not degree: heapsort's worst
  case equals its average, so it had no fast path at all. Introsort checks for
  pre-sorted input first, and a latency vector that arrives roughly ordered —
  common — now costs a scan instead of a full sort. `builtin/load_testing` is the
  consumer that pays this on every run.

  **The public API and its bounds contract are unchanged, deliberately.** This is
  a wrapper, not a rename: `vec_select_nth` **aborts the process** (`_vec_die()`)
  on `k < 0` or `k >= len`, where `agnosai_select_nth` returns 0 — a contract
  three assertions in `tests/order.tcyr` already pinned (empty vec, past-the-end,
  negative k). An empty latency vector is an ordinary state for a load test that
  recorded no samples, not a reason to kill the server. The guards stay in front;
  only the sorting is delegated.

  Bench labels lost their now-wrong `_heapsort` suffix. 57 suites green, all 48
  order assertions unchanged.
- **86 `str_eq(x, str_from("lit"))` comparisons → `str_eq_cstr(x, "lit")`.** Each
  of those sites allocated a fresh 16-byte `Str` header on the **no-free global
  bump** just to compare against a compile-time constant, and never released it.
  Measured on the `core/task` wire-decode path (same box, same toolchain, same
  session, `HEAD` vs working tree, 200k rounds of three decodes):

  | | ns / 3-decode round | bytes / round |
  |---|---|---|
  | before | 482 | 128 |
  | after | **213** | **0** |

  2.26× faster and the leak is gone outright, not reduced.

  **This is a Rust reflex, not a Cyrius one.** In Rust `"medium"` is a zero-cost
  `&'static str` and `s == "medium"` allocates nothing, so the shape is free there
  and invisible on review. In Cyrius `str_from` is a heap constructor and `alloc()`
  never frees an individual allocation. The density says the same thing: 910
  `str_from("` sites in 19,671 lines is 4.6 per 100 lines, against **0.064** in the
  cyrius stdlib (96 in 150,822) and 0.31 in vidya.

  **`str_eq_cstr` already existed** (`lib/str.cyr:617`) — length guard then
  `memeq`, zero allocation, and it derives the literal's length with `strlen` so
  there are no hand-written lengths to get wrong. No local helper was needed; the
  gap was in reading the stdlib, not in the stdlib. Equivalence was proved over
  the edge cases before any site was touched — exact match, prefix either way,
  both-empty, either-empty, and a `Str` carrying an embedded NUL (where `Str`'s
  explicit length and a cstr's NUL terminator could have disagreed): 8/8 identical,
  0 bytes allocated across 2000 calls.

  Rewritten by a balance-scanning pass rather than a regex — three sites have a
  call in the first argument and one of those (`str_new(d + start, len - start)`,
  `llm/hoosh.cyr:594`) contains a comma that a naive `[^,]*` pattern would have
  split through.

  `src/` drops from 910 `str_from("` sites to 824. The remaining classes are
  separate bites: 149 `return str_from("lit")` constant returns, and the in-loop
  hoists. The 380 sites under `tests/` are deliberately left — a test binary is
  short-lived, so the leak is inert there, and rewriting assertions is churn
  against no measurable cost.

- **Route resolution: 4352 → 48 bytes per request (−99%).** A full-table miss was
  the expensive case at 4304 B, twelve times a hit; it is now 352 B end to end,
  the same as a hit. `/health` end to end: 720 → 352 B (−51%); `/api/v1/tools`:
  4808 → 1920 B (−60%). Measured with `alloc_used()` over 64 iterations after
  warm-up. Writing bite 15b's allocation test is what surfaced it — routing cost
  six times the handler it was dispatching to.

- **server_auth (JWT)**: `auth_jwt_verify_ok` **3.31 ms**, of which the raw
  `rsa_pkcs1v15_verify_sha256` is **3.29 ms** — measured in isolation, so the
  port's own parsing, base64 and JSON work is the remaining ~20 µs.
  `auth_jwt_key_prepare` is **10.7 µs**, which is the per-request cost the oracle
  pays and this port does not.

  **The RSA figure is a sigil finding, not an agnosai one, and it is large.**
  OpenSSL on this box does an RSA-2048 verify in **14 µs** (`openssl speed
  rsa2048`, 70,445/s) — sigil is **~235× slower**. Part is inherent (a portable
  bignum against hand-tuned assembly), but part is not:
  `bn_mont_modexp` (`lib/sigil.cyr:10790`) runs a **constant-time always-multiply
  ladder over the full `exp_blen * 8` bit range**, with no leading-zero skip —
  where the sibling `bn_modexp` (`:10508`) does locate the high bit first. For
  the public exponent 65537 that is 24 iterations × 2 multiplies = 48, against
  the ~17 a conditional ladder needs, and the call site's own comment
  (`lib/sigil.cyr:17632-17636`) says the operands are public and "Montgomery is
  used purely for speed, not for the side-channel posture (no secret to protect
  on the verify path)" — so it is paying ~2.8× for protection it states it does
  not need. Worth filing against sigil.

  **The operational consequence is agnosai's**: at 3.3 ms a core sustains only
  ~300 JWT verifies/second. `auth_jwt_reject_bad_alg` is **3.29 ms** — the same
  cost — because the `alg` check deliberately sits *after* signature
  verification, so a rejected token pays the modexp too. An earlier ordering
  rejected in 3.75 µs but parsed attacker-controlled JSON before authenticating,
  which measured as a ~53x unauthenticated heap amplification (see **Security**).
  Permanent memory exhaustion is the worse failure, so the CPU cost is accepted
  and the answer to a flood is a rate limiter rather than check ordering. That
  makes `rate_limit.rs` materially more important to M6 than its never-mounted
  status in `server/mod.rs` suggests.
- **server_auth**: the full auth decision — `Bearer ` extraction, the visible-ASCII
  gate over the whole header, two SHA-256 digests and a 32-byte constant-time
  compare — is `auth_check_secret_ok` **945 ns**. The disabled short-circuit is
  `auth_check_disabled` **6 ns**, so a deployment that has not configured auth pays
  essentially nothing.

  **The three secret-compare rows are the evidence for [ADR 009](docs/adr/009-auth-constant-time-secret-compare.md),
  not padding**: accept is 945 ns, reject 955 ns, and a 1-byte token against the
  same 9-byte secret 917 ns — within 4% of each other. The oracle's
  `max(a.len(), b.len())` loop would have made that last row track the *secret's*
  length, which is the leak the ADR closes. The residual ~28 ns spread tracks the
  **token's** length, which the attacker chose and already knows.
- **order**: the 100k-entry percentile workload from `builtin/load_testing.rs`, against the
  52.6 s O(n^2) baseline the port plan measured — `sort_100k_heapsort` **78.1 ms** (~670x),
  `three_percentiles_100k` **10.6 ms** (~5,000x). Both beat the plan's predictions (87 ms and
  ~21 ms respectively), and each timed round includes a full 100k copy, so the algorithms alone
  are faster still. The adversarial guards hold: `sort_100k_already_sorted` is 77.7 ms, the same
  as random input (heapsort has no worst case), and `select_nth_100k_already_sorted` is 4.12 ms,
  *faster* than random — median-of-3 keeps sorted input off quickselect's O(n^2) path.
- **tools_builtin_load_testing**: the post-join aggregation at the 100k request cap is
  `lt_aggregate_100k_10workers` **79.2 ms**, of which the 74.6 ms sort is nearly all of it — the
  cross-worker merge costs ~5 ms. Spreading the same 100k samples over 500 workers instead of 10
  costs 2.3 ms more (**81.5 ms**), confirming the merge is O(total) rather than O(workers), which
  matters because each worker owns an arena freed with it, so aggregate must copy rather than
  alias.
- **tools_builtin_load_testing**: `lt_aggregate_100k_200codes` **149 ms** puts a number on the
  decision to keep status counts in a linear pair vec rather than a map. 200 distinct codes cost
  1.9x — but HTTP defines ~60 codes and a real run sees one to five, so this row is the documented
  ceiling rather than an expected cost.
- **server_ssrf**: `is_safe_url_public_host` **1.30 µs**, `is_safe_url_octal_host` **1.38 µs**.
  Every load test pays one of these before it touches the network; the numeric-host path, which
  must try four different address spellings before it can decide, costs only 6% more than a plain
  hostname.
- **tools**: `tool_registry_get` **467 ns** (hashmap hit behind the futex mutex),
  `tool_execute_echo` **973 ns** for a full call through the vtable including input construction.
- **tools_agnos**: `agnos_segment_ok` **281 ns** and `agnos_form_encode_52b` **1.15 µs** over a
  52-byte query. Both are per-call costs on the ecosystem tools, and both are dwarfed by the
  network exchange that follows them.
- **orch** (new `benches/orch.bcyr`, first numbers for the orchestration group):
  `conv_buffer_push_sliding_32` **120 ns**, `pattern_match_wildcard` **803 ns**,
  `event_round_trip_1_sub` **1.99 µs**, `plan_cache_get_hit` **2.11 µs**,
  `pubsub_publish_4_patterns` **5.72 µs**, `plan_key_16x16` **11.7 µs**, `rank_agents_16`
  **12.8 µs**, `kahn_sort_64_nodes` **57.6 µs**, `event_fanout_64_subs` **101 µs**,
  `delegate_16_tasks_16_agents` **204 µs**.
  **These are futex-bound, not algorithm-bound**, and finding that out is what the benchmarks
  bought: `mutex_lock` + `mutex_unlock` costs **394 ns uncontended**, because `lib/sync.cyr`'s
  two-state mutex issues `FUTEX_WAKE` on every release whether or not a waiter is parked. A
  scratch build with that single line deleted measures **46 ns** — an 8.6× gap — and
  `chan_try_send` + `chan_try_recv` at **1.59 µs** is about four mutex pairs. So
  `event_round_trip_1_sub` is three locks and almost nothing else. Filed upstream in the cyrius
  repo as `docs/development/issues/2026-07-29-mutex-unlock-unconditional-futex-wake.md` with a
  repro; nothing is worked around here, so a stdlib fix lands as a straight improvement.
- **orch_audit**: `audit_record` **27.9 µs** (a uuid, a JSON build, a SHA-256 and an HMAC-SHA256
  per entry — one per sequential task), `audit_verify_256` **2.65 ms** for a full 256-entry chain,
  which re-hashes and re-signs every entry and is an auditor-triggered operation rather than a hot
  path.
- **server_prompt_guard**: `prompt_scan_clean_67b` **8.04 µs**, `prompt_scan_clean_4k`
  **555 µs → 273 µs (−51%)**. The scan is O(len × 31 patterns) and `execute_task` runs it on up to
  four fields per task, so the naive form cost ~27 ms of CPU for a task at the 50,000-byte field
  cap. Hoisting a first-byte guard — compare the needle's folded first byte before entering the
  inner comparison — halves it with nothing observable changed. Deliberately not optimised further;
  the module header records why, and what the next step would be if it ever matters.
- **orch_crew_runner**: `crew_select_model_routed` **301 ns** (the non-override path, so it pays
  `parse_complexity` plus the routing matrix on every task), `crew_infer_provider_fallthrough`
  **594 ns** (the worst case — a lowercase fold plus all nine anchored prefix tests),
  `crew_build_system_prompt` **1.47 µs** for a fully-populated agent, the only allocating leaf.
- **orch_durable_state**: `durable_serialize_crew_state` **3.88 µs**,
  `durable_deserialize_crew_state` **2.68 µs**, `durable_load_hit` **4.43 µs**,
  `durable_load_miss` **2.80 µs**, `durable_save_atomic` **21.5 µs** (fsync-bound by construction —
  `file_write_atomic` writes a temp, fsyncs, renames).
- **orch_durable_state**: `durable_mkdir_p_existing_4deep` **43.0 µs → 6.0 µs (−86%)**, and
  `durable_save_atomic` **39.1 µs → 21.5 µs (−45%)** with it, since every save pays one. The first
  implementation walked every path component unconditionally — two syscalls each, even when the whole
  tree already existed, which made the directory check cost more than the fsync'd write after it.
  `std::fs::create_dir_all` tries `mkdir` on the **full path first** and only walks parents on
  `ENOENT`; adopting that ordering is both faster and closer to the oracle.
- **server_sse**: `event_send_evicting` **2.40 µs** against `event_round_trip_1_sub` **1.99 µs**
  is the number blocker #4 was about — a subscriber that has stopped reading costs **one extra
  channel operation** to serve, not an unbounded stall. It loses events instead of wedging the
  crew publishing to it, which a blocking `chan_send` would have done.

## [1.1.0] — 2026-04-02

### Changed

#### License
- AGPL-3.0-only → GPL-3.0-only

#### Dependencies
- bhava: 1.8.0 → 2.0.0
- bote: local path dep → 0.91.0 from crates.io
- serde_yaml 0.9 (deprecated) → serde_yaml_ng 0.10 (maintained fork)

#### Infrastructure
- **scripts/version-bump.sh**: now updates all crate Cargo.tomls (root, SDK, examples) from VERSION
- **supply-chain/config.toml**: added publisher trust for 12 maintainers/orgs, pruned stale exemptions
- Version parity enforced: agnosai, agnosai-tool-sdk, and hello-tool all track VERSION

### Fixed
- **fleet/registry**: `usize → u32` GPU count cast now uses `try_from` with saturation instead of silent truncation
- **orchestrator/budget**: cost rounding uses `ceil()` to prevent budget underflow from floating-point truncation
- **llm/retry**: removed dead `last_err` variable and replaced `.expect("unreachable")` with `unreachable!()` for clarity
- **sandbox/wasm**: `extract_exit_code` now uses debug formatting to match fuel/epoch keywords in wasmtime error chain
- **orchestrator/ipc**: corrected misleading TOCTOU comment on socket bind
- **benches/server**: added missing `definitions` field to `AppState` construction
- **scripts/bench-history.sh**: fixed median extraction parsing — was capturing unit suffix instead of value, causing all CSV entries to be 0
- **docs**: updated stale version refs, test counts, benchmark dates, scoring weights, and serde_yaml→serde_yaml_ng across 8 doc files

### Observability
- **orchestrator/output_validation**: `warn!()` on all validation failure paths (invalid JSON, type mismatch, missing fields)
- **orchestrator/crew_runner**: `debug!()` logging in `pick_best_agent()` with agent key, score, and task ID
- **sandbox**: `#[tracing::instrument]` on `manager::execute_argv`, `process::execute_argv`, `python::execute_script`, `oci::execute`

### Performance
- `#[inline]` on 8 hot-path accessors: `BudgetTracker::{tokens_used, cost_usd, has_limits}`, `ApprovalGate::pending_count`, `Scheduler::{len, is_empty}`, `PubSub::pattern_count`

### Tests (863 total, up from 824)
- **LoadTestingTool**: +5 tests (mock server execution, error status codes, connection refused, SSRF gate, trait-level SSRF)
- **SecurityAuditTool**: +7 tests (missing headers, good headers, CORS wildcard+credentials, information disclosure, HTTPS recommendation, trait-level SSRF)
- **SSE EventBus**: +7 tests (orphan cleanup, capacity boundary, broadcast overflow/lagged, concurrent subscribers, crew isolation, sender idempotency, has/remove)
- **Prompt injection adversarial**: +10 tests (mixed case, buried injection, multiple patterns, empty input, unicode padding, newline splitting, all 30 patterns, boundary markers, anti-injection directive, exact max length)
- **WASM sandbox escape**: +4 tests (fuel exhaustion, epoch timeout, valid module execution, zero-length input)
- **Telemetry**: +6 tests (record_usage, all attr constants, OTel prefix, agnosai prefix, guard lifecycle, env filter)

## [1.0.2] — 2026-03-29

### Changed

#### Dependencies
- hoosh: 1.0.0 → 1.1.0

## [1.0.1] — 2026-03-28

### Changed

#### Dependencies
- majra: 1.0.1 → 1.0.2
- rustc-hash: 2.1.1 → 2.1.2 (transitive)
- zerocopy: 0.8.47 → 0.8.48 (transitive)
- zerocopy-derive: 0.8.47 → 0.8.48 (transitive)

## [1.0.0] — 2026-03-27

### Added

#### Fixed
- **Four duplicated top-level constants in `src/`, three with different values —
  and the compiler warns about none of them.** Found by a flat-namespace audit
  run as the prerequisite for porting `mcp.rs`.

  Cyrius has one global symbol table and last-definition-wins. It emits
  `warning: duplicate fn` for a repeated **fn** and is **silent** for a repeated
  `var` or enum member — so `grep "duplicate fn"` on the build log, the obvious
  check, structurally cannot catch this class.

  | constant | | |
  |---|---|---|
  | `AGN_AC_SIZE` | `server_auth.cyr` = **24** | `orch_audit.cyr` = **48** |
  | `AGN_CE_SIZE` | `server_sse.cyr` = **24** | `orch_plan_cache.cyr` = **32** |
  | `AGN_RR_SIZE` | `server_routes.cyr` = **24** | `tools_remote_registry.cyr` = **40** |
  | `AGN_REQ_SIZE` | `core_resource.cyr` = 40 | `llm_hoosh.cyr` = 40 |

  Three of the four are **struct sizes passed straight to `alloc()`**. Nothing
  misbehaved, but only by accident of include order: each file's own `alloc()`
  happens to be parsed after its own definition and before the redefinition.
  Reordering `src/main.cyr`'s includes, or adding a module that used one of these
  names, would have silently under-allocated a heap struct with no diagnostic.
  All eight now carry module-unique names; behaviour is unchanged (52/52 suites,
  837/837 coverage, before and after).

- **`_agnosai_is_digit` hoisted into `src/units.cyr`.** It was defined
  byte-identically in both `server_ssrf.cyr` and `server_output_filter.cyr` — a
  silent last-definition-wins pair, benign only while the bodies agreed. This was
  documented as "hoist at the next touch" and the new gate forced the issue.
  agnosai's own duplicate-fn warnings are now **zero** (build total 36 → 35; the
  remaining 35 are all lib-vs-lib).

- **`src/main.cyr`'s entry-point `var r` renamed** to `_agnosai_exit_code`. A
  bare single-letter top-level `var` is a global in the flat namespace.

### Added
- **`scripts/check-symbols.sh` + a CI gate.** Two rules the compiler cannot
  enforce: no name defined twice in `src/` across **all** definition kinds (fn,
  var, enum member), and every top-level symbol `agnosai_*`/`_`-prefixed. The
  second rule closes the entire ~180-name unprefixed export surface of
  `lib/bote-core.cyr` at once, with no denylist to maintain. Runs before Build.

### Security — Prompt Injection & Tool Allow-Lists
- **Prompt injection detection** (`server::prompt_guard`): heuristic scanner for 30+ injection patterns (instruction override, role hijack, prompt leak, delimiter injection) with case-insensitive matching
- **Input sanitization**: `sanitize()` truncates inputs to 50K chars, wraps in `<user_input>` boundary markers, logs warnings on suspicious content
- **System prompt hardening**: `wrap_system_prompt()` adds `<system_instructions>` delimiters and anti-injection directive to all LLM system prompts
- **Per-agent tool allow-list enforcement**: `ToolRegistry::get_allowed()` validates tool calls against agent's `tools` field before execution; empty list means "all tools"
- `ToolRegistry::is_tool_allowed()` static helper for allow-list checks

#### Structured Output Validation
- **Output validation module** (`orchestrator::output_validation`): validates LLM responses against JSON Schema (`type` and `required` field checks)
- **Retry-on-parse-failure**: when `Task.output_schema` is set, failed validation triggers up to 2 retries with error feedback injected into the prompt and temperature forced to 0.1
- **Markdown fence extraction**: `extract_and_validate()` automatically extracts JSON from ````json` code blocks in LLM responses
- `Task.output_schema` field — optional JSON Schema for output validation with retry

#### Human-in-the-Loop Approval Gates
- **Approval gate module** (`orchestrator::approval`): suspends crew runner via oneshot channels, resumes on HTTP callback
- `ApprovalGate` with configurable timeout (default 5 min), max 1,000 pending approvals, capacity enforcement
- `TaskRisk` enum (Low/Medium/High) on `Task` — determines whether human approval is required
- `ApprovalGate::requires_approval()` — configurable per-risk-level gating
- **REST endpoints**: `POST /api/v1/approvals` (submit decision), `GET /api/v1/approvals` (list pending)
- `ApprovalDecision` enum (Approved/Rejected) with serde support
- `AppState.approval_gate` — shared approval gate accessible from all route handlers

#### Kavach Integration (`kavach` feature flag)
- **`sandbox::kavach_bridge`** — bridge module mapping AgnosAI sandbox policies to kavach sandboxes
- `map_backend()` — maps `IsolationLevel` (None/Wasm/Process/Oci) to kavach `Backend`
- `build_config()` — converts `SandboxPolicy` to kavach `SandboxConfig` with externalization gate, seccomp, and agent ID
- `strength_for_policy()` — computes kavach `StrengthScore` (0–100) for any sandbox policy
- `execute()` — full lifecycle: create → start → exec → stop → destroy, with tracing and security metadata
- `scan_output()` — standalone externalization gate for scanning native tool outputs (secrets, code violations, PII)
- `policy_for_trust()` — maps crew trust levels ("minimal"/"strict"/"basic") to kavach `ExternalizationPolicy` presets
- `KavachToolResult` — result struct carrying output, exit code, strength score, and scan verdict
- kavach 1.0.1 as optional dependency with `process` feature (seccomp, Landlock, credential scanning)
- **Sandbox strength in crew metadata**: `CrewProfile.sandbox_strength` — kavach strength score (0–100) carried in crew execution results
- **Per-crew isolation policy**: `CrewSpec.trust_level` ("minimal"/"basic"/"strict") — controls externalization gate thresholds via `policy_for_trust()`

#### Resilience & Context (P1)
- **LLM inference retry with exponential backoff** (`llm::retry`): configurable `RetryConfig` (max retries, base delay, max delay, jitter), `with_retry()` async wrapper, `is_retryable()` heuristic for transient errors (rate limits, 503s, timeouts, connection resets), wired into crew runner inference path
- **Token/cost budget enforcement** (`orchestrator::budget`): `BudgetTracker` with atomic counters, `check()` validates before inference, `record_tokens()`/`record_cost()` after, `BudgetExceeded` error enum (Tokens/Cost variants)
- **Multi-turn conversation memory** (`orchestrator::memory`): `ConversationBuffer` with three strategies — `Full` (unlimited), `SlidingWindow` (evict oldest), `HeadTail` (keep first + last N), per-agent context accumulation
- **OTel GenAI semantic convention spans** (`telemetry::genai`): `inference_span()`, `tool_span()`, `crew_span()` helpers emitting standardized attributes per OTel v1.37 (`gen_ai.operation.name`, `gen_ai.agent.name`, `gen_ai.usage.input_tokens`, `gen_ai.response.model`, etc.)
- **Per-task cost attribution**: `CrewProfile.task_cost_usd` (per-task) and `CrewProfile.agent_cost_usd` (per-agent) cost breakdowns populated from TaskResult metadata

#### Majra Integration (`majra` feature flag)
- **Priority inference queue** (`llm::inference_queue`): `InferenceQueue` backed by majra's `ConcurrentPriorityQueue` — enqueue inference requests at 5 priority tiers (Critical→Background), async worker loop dispatches in priority order, oneshot reply channels
- `map_priority()` — maps AgnosAI `TaskPriority` to majra `Priority`
- `InferenceQueue::spawn_worker()` — background task that pops and executes queued inference requests
- **Per-endpoint rate limiting** (`server::rate_limit`): `RateLimitState` backed by majra's token bucket `RateLimiter` — per-IP rate limiting with X-Forwarded-For/X-Real-IP extraction, stale key eviction, HTTP 429 middleware
- majra 1.0.1 as optional dependency with `queue`, `ratelimit`, `pubsub` features

#### Medium-Priority Batch — Ecosystem, Observability, Durability
- **Topology-aware fleet scheduling** (`fleet::topology`): `NodeTopology`, `DeviceLink`, `InterconnectType` (PCIe/NVLink/XGMI/CXL), `topology_score()` for multi-GPU placement, `supports_tensor_parallel()` check
- **Cost-aware crew planning** (`fleet::cost_planning`): `GpuPricing` with per-hour rates for 5 GPU types, `estimate_crew_cost()`, `select_cheapest_model()` budget-constrained selection
- **Container/VM environment detection** (`fleet::environment`): `RuntimeEnvironment` enum (Bare/Container/Vm/Kubernetes/Unknown), `detect()` via cgroup/hypervisor/env inspection, `resource_limits()` from cgroup v1/v2
- **Multi-node fleet discovery** (`fleet::discovery`): `DiscoveryBackend` trait, `StaticDiscovery` impl, `DnsDiscovery` stub for DNS SRV
- **Prometheus metrics** (`server::prometheus`): `AgnosMetrics` with atomic counters (crews, tasks, tokens, cost), `gather()` in Prometheus exposition format
- **Multi-tenancy** (`orchestrator::multi_tenant`): `TenantRegistry` with DashMap, `TenantBudget`, per-tenant budget checking
- **Durable crew state** (`orchestrator::durable_state`): `StateStore` trait, `FileStateStore` impl (JSON to disk), `serialize_crew_state()` / `deserialize_crew_state()`
- **Hierarchical process mode** (`orchestrator::hierarchical`): `delegate_tasks()` using scoring module to assign tasks to best-fit agents, replaces sequential fallback
- **Sensitive information output filter** (`server::output_filter`): `OutputFilter` scanning for system prompt leakage, API keys (AWS/GitHub/Bearer), PII (email/phone/SSN), `scan()` + `redact()`

#### Low-Priority Batch
- **Hot-reload tool registration**: `DELETE /api/v1/tools/{name}` for runtime tool unregistration
- **Dashboard API**: `GET /api/v1/dashboard/crews` (crew history summaries), `GET /api/v1/dashboard/agents` (agent performance from recent runs)
- **Remote WASM tool registry** (`tools::remote_registry`): `fetch_package()` downloads tool packages from URL with SSRF protection and 10 MB size limit
- **Hot-reload configuration** (`server::hot_config`): `ConfigHolder<T>` backed by `tokio::sync::watch` — zero-contention reads, instant propagation, `RuntimeConfig` struct with reloadable settings
- **Plan caching** (`orchestrator::plan_cache`): `PlanCache` with LRU eviction (256 max), TTL expiry, order-independent crew spec hashing via `PlanKey`
- **Kubernetes CRD types** (`definitions::k8s_crd`): `CrewCrd`, `AgentCrdSpec`, `TaskCrdSpec` with `agnosai.io/v1` API group — serde-compatible, no k8s client dependency

#### Infrastructure
- **Graceful shutdown** in `main.rs` — handles SIGTERM and SIGINT via `tokio::signal`, logs shutdown reason
- **`scripts/bench-history.sh`** — runs all benchmarks and appends median times to `bench-history.csv`

### Changed
- `main.rs`: HTTP client build uses `?` instead of `.expect()` (no longer panics on TLS init failure)
- Crew runner: system prompts wrapped with anti-injection boundaries via `prompt_guard::wrap_system_prompt()`
- Crew runner: task descriptions and context values sanitized via `prompt_guard::sanitize()` before LLM submission
- Crew runner: output validation retry loop when `Task.output_schema` is set

#### `#[must_use]` additions (26 methods)
- `fleet::registry`: `get`, `list`, `list_online`, `count`, `count_online`, `find_by_capability`
- `fleet::placement`: `place`, `rank_nodes`
- `fleet::gpu`: `compute_devices`, `devices`, `devices_of_type`, `total_memory_mb`, `available_memory_mb`, `total_vram_mb`, `available_vram_mb`, `best_device`, `allocations`, `vram_available_mb`
- `fleet::state`: `get`, `active_runs`, `overall_progress`
- `fleet::coordinator`: `tasks_for_node`, `is_complete`, `completion_pct`, `pending_reassignment`, `state_manager`
- `definitions::versioning`: `get`, `latest`, `list_versions`

### Fixed
- **Four duplicated top-level constants in `src/`, three with different values —
  and the compiler warns about none of them.** Found by a flat-namespace audit
  run as the prerequisite for porting `mcp.rs`.

  Cyrius has one global symbol table and last-definition-wins. It emits
  `warning: duplicate fn` for a repeated **fn** and is **silent** for a repeated
  `var` or enum member — so `grep "duplicate fn"` on the build log, the obvious
  check, structurally cannot catch this class.

  | constant | | |
  |---|---|---|
  | `AGN_AC_SIZE` | `server_auth.cyr` = **24** | `orch_audit.cyr` = **48** |
  | `AGN_CE_SIZE` | `server_sse.cyr` = **24** | `orch_plan_cache.cyr` = **32** |
  | `AGN_RR_SIZE` | `server_routes.cyr` = **24** | `tools_remote_registry.cyr` = **40** |
  | `AGN_REQ_SIZE` | `core_resource.cyr` = 40 | `llm_hoosh.cyr` = 40 |

  Three of the four are **struct sizes passed straight to `alloc()`**. Nothing
  misbehaved, but only by accident of include order: each file's own `alloc()`
  happens to be parsed after its own definition and before the redefinition.
  Reordering `src/main.cyr`'s includes, or adding a module that used one of these
  names, would have silently under-allocated a heap struct with no diagnostic.
  All eight now carry module-unique names; behaviour is unchanged (52/52 suites,
  837/837 coverage, before and after).

- **`_agnosai_is_digit` hoisted into `src/units.cyr`.** It was defined
  byte-identically in both `server_ssrf.cyr` and `server_output_filter.cyr` — a
  silent last-definition-wins pair, benign only while the bodies agreed. This was
  documented as "hoist at the next touch" and the new gate forced the issue.
  agnosai's own duplicate-fn warnings are now **zero** (build total 36 → 35; the
  remaining 35 are all lib-vs-lib).

- **`src/main.cyr`'s entry-point `var r` renamed** to `_agnosai_exit_code`. A
  bare single-letter top-level `var` is a global in the flat namespace.

### Added
- **`scripts/check-symbols.sh` + a CI gate.** Two rules the compiler cannot
  enforce: no name defined twice in `src/` across **all** definition kinds (fn,
  var, enum member), and every top-level symbol `agnosai_*`/`_`-prefixed. The
  second rule closes the entire ~180-name unprefixed export surface of
  `lib/bote-core.cyr` at once, with no denylist to maintain. Runs before Build.

### Security
- **Prompt injection defence-in-depth**: boundary markers, anti-injection directives, heuristic scanning
- **Tool call allow-list**: prevents LLM from invoking tools outside agent's declared tool set
- **VersionStore bounded growth**: capped at 500 versions per agent with oldest-first eviction
- **Load testing tool request cap**: total requests capped at 100K across all concurrent users

### Fixed
- **Output validation retry prompt injection**: failed LLM outputs are now sanitized via `prompt_guard::sanitize()` before inclusion in retry prompts
- **Output validation retry prompt growth**: retry prompts now use the original prompt as base, preventing exponential accumulation
- **JSON fence extraction**: closing delimiter now requires newline prefix (`\n`````), preventing false termination on literal triple backticks inside JSON string values
- `#[non_exhaustive]` added to `WasmToolManifest`

### Performance
- **`rank_agents` (10 agents)**: 2.95 µs → 870 ns (−71%) — pre-extract `required_tools` once per task instead of re-deserializing per agent
- **Crew cancel/update**: O(n) → O(1) — `active_crews` changed from `Vec<CrewState>` to `HashMap<CrewId, CrewState>`
- **DAG topological sort**: O(n² log n) → O(n log n) — replaced Vec + sort() with BinaryHeap for priority ordering
- **`scan_input` prompt guard**: zero-alloc — replaced `to_ascii_lowercase()` with `eq_ignore_ascii_case` byte-window search
- **`rank_agents` scoring loop**: single `extract_required_tools()` call shared across all agents (was N calls)
- **Server endpoints**: GET /health −43%, POST /mcp −40%, EchoTool −37%

### Observability
- `llm::router::route()` — `tracing::debug` on model tier routing decisions
- `tools::builtin::load_testing` — `tracing::info` on test start/completion with metrics
- `learning::profile` — `tracing::debug` on action recording
- `learning::optimizer` — `tracing::debug` on Q-value updates
- `learning::capability` — `tracing::debug` on capability success/failure with confidence and trend

### Tests (823 total, up from 620)
- Prompt guard: 12 tests (injection patterns, sanitization, boundary wrapping)
- Output validation: 12 tests (JSON parsing, type checks, required fields, fence extraction, retry prompts, backtick edge case)
- Approval gate: 7 tests (approve/reject flow, timeout, capacity, cancel, listing)
- Tool allow-list: 5 tests (empty list, allow/block, missing tool)
- Kavach bridge: 16 tests (backend mapping, strength scoring, config building, externalization gate, trust policies)
- Crew trust/strength: 5 tests (default trust, custom trust, strength serialization, serde roundtrip)
- LLM retry: 11 tests (exponential backoff, retryable detection, transient recovery, exhaustion, non-retryable skip)
- Budget tracker: 6 tests (token/cost enforcement, accumulation, display)
- Conversation memory: 8 tests (full/sliding/head-tail strategies, clear, serde)
- GenAI spans: 4 tests (attribute naming, span creation)
- Inference queue: 4 tests (creation, priority mapping, enqueue, background)
- Rate limiter: 7 tests (burst, separate keys, stats, eviction, header extraction)
- Topology scheduling: 7 tests (single GPU, no links, full NVLink, partial, tensor parallel)
- Cost planning: 8 tests (estimation, model selection, budget constraints)
- Environment detection: 7 tests (enum variants, resource limits, detection)
- Fleet discovery: 7 tests (static backend, discovered node, trait impl)
- Prometheus metrics: 7 tests (counters, gauges, gather format)
- Multi-tenancy: 11 tests (registration, budget check, concurrent access)
- Durable state: 7 tests (serialize/deserialize, file store, tempdir)
- Hierarchical mode: 6 tests (task delegation, scoring-based assignment)
- Output filter: 16 tests (API keys, PII, system prompt leak, redaction)
- Plan cache: 7 tests (insert/get, order-independent hashing, TTL expiry, LRU eviction)
- K8s CRD types: 4 tests (serde roundtrip, YAML compat, defaults, API constants)
- Hot config: 5 tests (initial value, update, receiver, runtime config defaults, serde)
- Remote registry: 3 tests (SSRF rejection, localhost rejection, size constant)
- VersionStore eviction: 1 test

## [0.24.3] — 2026-03-24

### Added

#### Features
- **OpenTelemetry tracing spans** (`otel` feature flag): `src/telemetry.rs` with `init_tracing()`, OTLP gRPC export, `TracingGuard`, env var auto-detection (`OTEL_EXPORTER_OTLP_ENDPOINT`, `OTEL_SERVICE_NAME`)
- **`#[tracing::instrument]`** on `Orchestrator::run_crew`, `cancel_crew`, `CrewRunner::run/run_sequential/run_parallel/run_dag`, `execute_task`, `score_agent`, `create_crew`, `a2a::receive`, `mcp_handler`
- **Crew cancellation**: `cancel_crew()` stops running crews via `AtomicBool` token — sequential breaks between tasks, parallel aborts pre-semaphore, DAG halts between waves
- **Cryptographic audit chain**: HMAC-SHA256 tamper-proof event logging via `hoosh::audit::AuditChain` — records `crew_accepted`, `crew_finished`, `crew_cancelled`, `task_completed` with metadata
- **SSRF protection module**: `server::ssrf` shared utilities — `is_safe_url()`, `is_private_ip()`, `is_private_ipv4()` — used by A2A callbacks, `LoadTestingTool`, and `SecurityAuditTool`
- **Configurable parallel concurrency**: `CrewRunRequest.max_concurrency` field (default 4, clamped 1–64)
- Constructors/builders for `ComputeDevice`, `HardwareInventory`, `HardwareRequirement`, `TaskDAG`, `ResourceBudget`, `Experience`, `RelayMessage`, `PlacementRequest`, `TaskProfile`, `TeamMember`, `ToolInput`
- `#[non_exhaustive]` on 48+ public structs across core, server, sandbox, fleet, learning, definitions
- `#[must_use]` on 30+ pure functions across scoring, learning, SSE, pubsub, tools, router
- `#[inline]` on 20+ hot-path accessors

#### Tests (620 total, up from 323)
- SSRF validation: 27 tests (IPv4/IPv6/mapped/localhost/schemes/metadata)
- Crew validation: 8 tests (cycle detection, self-deps, DAG mode)
- Fleet federation: 8 tests (election, roles, eviction)
- Fleet registry: 7 tests (heartbeat, capability search, online filtering)
- Scheduler `topological_sort_tasks`: 7 tests (chain, diamond, cycle, priority)
- Route handlers: SSE (3), tools (3), agents (3), definitions (1)
- WASM tool: 8 tests (manifest serde, output parsing)
- Python tool: 10 tests (JSON protocol, error handling)
- Audit chain: 3 tests (lifecycle, per-task events, cancel event)
- Telemetry: 2 tests

#### Benchmarks (106 across 17 files, up from 85 across 9)
- New: `orchestrator` (5), `llm_router` (10), `definitions` (3), `audit` (7), `server` (6), `sandbox` (4), `ipc` (3), `fleet` (7)
- Extended: `scoring` (+3), `relay` (+2), `tools` (+5)

### Changed

#### Dependencies
- hoosh: 0.22.3 → 0.23.4, now from crates.io (was local path)
- bhava: 0.23.3 → 1.0.0, now from crates.io, **always-on** (no longer optional)
- ai-hwaccel: 0.21.3 → 0.23.3
- wasmtime/wasmtime-wasi: 42 → 43
- `personality` feature flag **removed** — bhava is a required dependency
- Scoring weights permanently personality-aware (tool: 0.35, complexity: 0.25, GPU: 0.10, domain: 0.15, personality: 0.15)
- GPL-3.0 / GPL-3.0-only added to `deny.toml` license allowlist

#### API
- `PubSub::subscribe()` → returns `Option` (capped at 10,000 patterns)
- `Ucb1::select()` / `best_arm()` → return `Option<usize>`
- `SandboxManager::execute()` replaced by `execute_argv()` (no shell interpretation)
- `OrchestratorState` → `pub(crate)` (internal state no longer leaked)
- `AgentDefinition.personality` always compiled (was `#[cfg(feature = "personality")]`)
- MCP server reports `CARGO_PKG_VERSION`
- Domain scoring uses case-insensitive comparison
- Duplicate `topological_sort` in crew_runner eliminated — delegates to `scheduler::topological_sort_tasks()`
- Shared `reqwest::Client` via `OnceLock` in synapse/mneme/delta tools (was per-instance)

### Fixed
- **Four duplicated top-level constants in `src/`, three with different values —
  and the compiler warns about none of them.** Found by a flat-namespace audit
  run as the prerequisite for porting `mcp.rs`.

  Cyrius has one global symbol table and last-definition-wins. It emits
  `warning: duplicate fn` for a repeated **fn** and is **silent** for a repeated
  `var` or enum member — so `grep "duplicate fn"` on the build log, the obvious
  check, structurally cannot catch this class.

  | constant | | |
  |---|---|---|
  | `AGN_AC_SIZE` | `server_auth.cyr` = **24** | `orch_audit.cyr` = **48** |
  | `AGN_CE_SIZE` | `server_sse.cyr` = **24** | `orch_plan_cache.cyr` = **32** |
  | `AGN_RR_SIZE` | `server_routes.cyr` = **24** | `tools_remote_registry.cyr` = **40** |
  | `AGN_REQ_SIZE` | `core_resource.cyr` = 40 | `llm_hoosh.cyr` = 40 |

  Three of the four are **struct sizes passed straight to `alloc()`**. Nothing
  misbehaved, but only by accident of include order: each file's own `alloc()`
  happens to be parsed after its own definition and before the redefinition.
  Reordering `src/main.cyr`'s includes, or adding a module that used one of these
  names, would have silently under-allocated a heap struct with no diagnostic.
  All eight now carry module-unique names; behaviour is unchanged (52/52 suites,
  837/837 coverage, before and after).

- **`_agnosai_is_digit` hoisted into `src/units.cyr`.** It was defined
  byte-identically in both `server_ssrf.cyr` and `server_output_filter.cyr` — a
  silent last-definition-wins pair, benign only while the bodies agreed. This was
  documented as "hoist at the next touch" and the new gate forced the issue.
  agnosai's own duplicate-fn warnings are now **zero** (build total 36 → 35; the
  remaining 35 are all lib-vs-lib).

- **`src/main.cyr`'s entry-point `var r` renamed** to `_agnosai_exit_code`. A
  bare single-letter top-level `var` is a global in the flat namespace.

### Added
- **`scripts/check-symbols.sh` + a CI gate.** Two rules the compiler cannot
  enforce: no name defined twice in `src/` across **all** definition kinds (fn,
  var, enum member), and every top-level symbol `agnosai_*`/`_`-prefixed. The
  second rule closes the entire ~180-name unprefixed export surface of
  `lib/bote-core.cyr` at once, with no denylist to maintain. Runs before Build.

### Security
- **Constant-time comparison**: length comparison uses full `usize` (was truncated to `u8`)
- **SSRF hardening**: IPv6 private ranges (fc00::/7, fe80::/10), IPv6-mapped IPv4 (::ffff:x.x.x.x), bracketed IPv6 URL parsing via `url::Host`
- **SSRF on tools**: `LoadTestingTool` and `SecurityAuditTool` reject private/internal target URLs
- **URL path traversal**: mneme `note_id`, delta `owner`/`repo`/`pipeline_id` reject `/` and `..`
- **A2A callback timeout**: 30s limit on fire-and-forget callbacks
- **Process sandbox env sanitization**: `execute()` strips `LD_PRELOAD`/`LD_LIBRARY_PATH`/`DYLD_*`
- **PubSub DoS**: subscription patterns capped at 10,000
- **EventBus DoS**: channel count monitored with orphan cleanup
- **Fleet unbounded growth**: `CrewStateManager` evicts at 1,000 completed runs, `FleetCoordinator` evicts at 10,000 completed tasks
- **Replay buffer**: fixed biased weighted sampling
- **StringInterner**: `checked_add` on u32 ID allocation

### Fixed
- **DAG priority ordering**: sort ascending for `pop()` (was inverted — highest priority processed last)
- **Double inference call**: streaming now emits captured response instead of re-invoking LLM
- **Wrong crew_id in streaming events**: was using task_id
- **JoinError in parallel/DAG**: synthesizes Failed `TaskResult` (was silently dropped)
- **`is_zero` NaN masking**: corrupt cost data now serialized (was silently dropped)
- **`ComputeDevice.memory_available_mb`**: kept in sync on allocate/release (was stale after first alloc)
- **`remove_node` barrier deadlock**: removing a node auto-satisfies pending barriers
- **`declare_coordinator` stale role**: resets all clusters to Follower before setting new coordinator
- **IPC TOCTOU race**: socket removal uses unconditional `remove_file` + ignore NotFound
- **SSE serialization failure**: emits error JSON instead of empty string
- **DAG failure propagation**: failed tasks no longer treated as completed dependencies

### Performance
- `complexity_level` / `parse_complexity` / `domain_score`: zero-alloc via `eq_ignore_ascii_case`
- `format!` → `write!` on system prompt construction, error messages, expected output
- `#[inline]` on scoring hot paths, tool accessors, fleet GPU methods
- `CapabilityScore::recent` bounded to 64 entries
- `PerformanceProfile` records bounded to 10,000 per agent
- DAG priority lookup: O(1) HashMap (was quadratic scan)
- Consolidated `use std::fmt::Write` import in crew_runner

## [0.22.3] — 2026-03-23

### Added
- `personality` feature flag — optional bhava integration for agent personality modeling
- `AgentDefinition.personality` field — attach a `PersonalityProfile` to any agent (feature-gated)
- `with_personality()` builder method on `AgentDefinition`
- `build_system_prompt()` injects personality behavioral disposition into system prompts when personality is set
- Mood-driven temperature adjustment — `mood_adjusted_temperature()` maps creativity/curiosity/precision/risk traits to inference temperature (0.1–1.5)
- Personality-aware agent scoring — `personality_score()` factors trait groups and specific trait levels into task-agent assignment (15% weight)
- Task context fields: `personality_group` and `personality_trait` for personality-based agent selection
- bhava 0.22.3 as optional dependency (15-trait personality system, mood vectors, sentiment analysis)

### Changed
- hoosh dependency updated to 0.22.3 (with sentiment analysis support)
- Scoring weights redistributed when `personality` feature enabled (tool: 0.35, complexity: 0.25, GPU: 0.10, domain: 0.15, personality: 0.15)
- `full` feature now includes `personality`

## [0.21.3] — 2026-03-21

### Added
- Lazy LLM provider initialisation — `HooshClient` created on first inference via `OnceLock`, not at server startup
- Crew execution profiling — `CrewProfile` on every `CrewState` with wall time and per-task `task_duration_ms` metadata
- Inference response caching — hoosh `ResponseCache` (TTL + LRU eviction) wired into `execute_task`, shared across crews
- Dockerfile (multi-stage build, `rust:1.89-bookworm` builder, `debian:bookworm-slim` runtime)
- `strip_provider_prefix()` — normalises LiteLLM-style `provider/model` identifiers for inference

### Changed
- hoosh dependency updated from 0.20 to 0.21.3
- `Orchestrator::with_llm_url()` replaces eager `with_llm(Arc<HooshClient>)` as primary init path
- Server startup no longer creates LLM client — deferred to first crew execution

## [0.20.3] — 2026-03-18

### Added

#### Core (`agnosai-core`)
- `AgentDefinition` with JSON/YAML deserialization, default complexity, GPU fields
- `Task` with priority (5-tier), status lifecycle, dependency tracking, context map
- `TaskDAG` with `ProcessMode` variants: Sequential, Parallel, DAG, Hierarchical
- `CrewSpec` and `CrewState` for crew lifecycle management
- `Message` with topic-based targeting (Agent, Topic, Broadcast)
- `ResourceBudget` with token, cost, duration, and concurrency limits
- `GpuDevice` type for VRAM tracking
- `AgnosaiError` enum (13 variants) with `thiserror` derives and `From` impls

#### Orchestrator (`agnosai-orchestrator`)
- `Orchestrator` with `Arc<RwLock<State>>`, delegates to `CrewRunner`
- `Scheduler` — priority queue (5-tier VecDeque) + DAG topological sort (Kahn's algorithm) with cycle detection
- `CrewRunner` — full crew lifecycle: Sequential, Parallel (semaphore-bounded), DAG (wave execution), Hierarchical (sequential fallback)
- Agent scoring — 4-factor weighted (tool coverage 0.40, complexity 0.30, GPU 0.15, domain 0.15)
- Topic pub/sub with wildcard matching (`*` one segment, `#` zero or more), broadcast channels, DashMap
- IPC — Unix socket server/client with length-prefixed framing (4-byte BE u32 + JSON payload, 16 MiB max)

#### LLM (`agnosai-llm`)
- `LlmProvider` trait with `infer()` and `list_models()`
- 8 providers: OpenAI, Anthropic (direct HTTP), Ollama, DeepSeek, Mistral, Groq, LM Studio, hoosh
- OpenAI-compatible providers delegate to `OpenAiProvider` via newtype pattern
- Model router — task-complexity scoring across 7 task types × 3 complexity levels → Fast/Capable/Premium
- `ProviderHealth` — 5-point ring buffer, 3 consecutive failures → unhealthy, one success resets
- `ResponseCache` — LRU with TTL expiration, deterministic cache keys
- `TokenBudget` — per-agent + global token accounting with `BudgetExceeded` errors
- `RateLimiter` — semaphore-based concurrent request limiting

#### Tools (`agnosai-tools`)
- `NativeTool` trait (object-safe with `Pin<Box<dyn Future>>`)
- `ToolRegistry` — thread-safe DashMap-backed tool storage
- Built-in tools: `EchoTool`, `JsonTransformTool`
- AGNOS ecosystem tools (optional HTTP clients, not hard dependencies):
  - Synapse: `synapse_infer`, `synapse_list_models`, `synapse_status`
  - Mneme: `mneme_search`, `mneme_get_note`, `mneme_create_note`
  - Delta: `delta_list_repos`, `delta_trigger_pipeline`, `delta_get_pipeline`

#### Sandbox (`agnosai-sandbox`)
- WASM sandbox via wasmtime — WASI preview 1, fuel-based CPU limits, epoch interruption for timeouts, memory caps, no filesystem/network
- Python subprocess bridge — stdin/stdout JSON protocol, `tokio::time::timeout`, kill-on-drop, tool wrapper script generation

#### Fleet (`agnosai-fleet`)
- `NodeRegistry` — node inventory with heartbeat TTL, status transitions (Online → Suspect → Offline), capability search
- `PlacementEngine` — 5 scheduling policies: GpuAffinity, Balanced, Locality, Cost, Manual
- `GpuScheduler` — device management, VRAM tracking, best-fit allocation/release
- `CrewStateManager` — distributed crew phases, barrier sync (per-node arrival tracking), named checkpoints, progress aggregation
- `FleetCoordinator` — task fan-out with node assignments, completion/failure tracking, retry with configurable max, reassignment

#### Learning (`agnosai-learning`)
- `PerformanceProfile` — per-agent action recording, success rates, duration averages
- `Ucb1` — multi-armed bandit strategy selection with UCB1 formula
- `ReplayBuffer` — prioritized experience replay with weighted sampling, lowest-priority eviction
- `CapabilityScorer` — dynamic confidence scoring with trend detection (Improving/Stable/Declining)
- `QLearner` — tabular Q-learning with configurable learning rate and discount factor

#### Definitions (`agnosai-definitions`)
- JSON/YAML loader — `load_from_file` (auto-detect), `load_all_from_dir`
- `assemble_team` — match `TeamMember` specs to agent definitions via role/tool/complexity scoring
- `VersionStore` — definition versioning with auto-incrementing version numbers, rollback

#### Server (`agnosai-server`)
- axum HTTP server with health/ready probes
- `POST /api/v1/crews` — create and execute a crew (index-based dependency mapping)
- `GET /api/v1/tools` — list registered tools
- Agent definition and preset placeholder endpoints
- `AppState` with shared `Orchestrator` + `ToolRegistry`

#### Documentation
- ADRs: separate repo, ecosystem tools, native HTTP providers, concurrency model
- Architecture overview with system context diagram and crate dependency graph
- Developer guides: getting started, adding providers, adding tools
- Contributing guide with commit conventions

#### Project
- Single-crate layout (edition 2024, MSRV 1.89)
- `rust-toolchain.toml` (stable channel)
- Release profile: `lto = "fat"`, `strip = true`, `panic = "abort"`, `codegen-units = 1`
- AGPL-3.0-only license
- 323 tests passing

#### Server — MCP, A2A, SSE, Auth
- MCP server (JSON-RPC 2.0 over HTTP POST): `initialize`, `tools/list`, `tools/call` with ToolRegistry integration
- A2A protocol: `POST /api/v1/a2a/receive` — webhook-based crew delegation with optional callback URL
- SSE streaming: `GET /api/v1/crews/:id/stream` — event stream endpoint with `CrewEvent` types
- Auth middleware: shared-secret Bearer token validation, configurable enable/disable

#### Definitions — Presets & Packaging
- 18 built-in presets (6 domains × 3 sizes): quality, software-engineering, devops, data-engineering, design, security
- `PresetSpec` type with `builtin_presets()`, `load_preset_from_json()`, `load_preset_from_file()`, `load_all_presets()`
- `.agpkg` ZIP packaging with decompression bomb protection (1 MiB per file, 100 entries max, path traversal rejection)
- `GET /api/v1/presets` returns built-in presets (feature-gated on `definitions`)

#### Auth — Full JWT (RS256)
- RS256 JWT validation with configurable issuer, audience, and expiry
- Constant-time shared-secret comparison (no timing or length leaks)
- Defense-in-depth: explicit `exp` claim requirement after decode
- Environment configuration: `AGNOSAI_AUTH_ENABLED`, `AGNOSAI_AUTH_SECRET`, `AGNOSAI_JWT_PUBLIC_KEY`
- `AuthConfig::with_secret()`, `AuthConfig::with_jwt()`, `JwtConfig::new()` builder methods

#### SSE — Full CrewRunner Integration
- `EventBus` with per-crew broadcast channels, lazy creation, orphan cleanup
- `CrewRunner` emits `crew_started`, `task_started`, `task_completed`, `crew_completed` events
- `Orchestrator` wires event bus to runners, cleans up channels on completion
- SSE endpoint handles lagged receivers (warns + notifies client)
- Unknown crew IDs return error event instead of leaking EventBus channels

#### Tools — Ported from Python + Community SDK
- `LoadTestingTool` — concurrent HTTP load generation with p50/p95/p99 latency, throughput, status codes
- `SecurityAuditTool` — HTTP header analysis, CORS detection, information disclosure, security scoring
- `agnosai-tool-sdk` crate for building WASM tools (ToolInput, ToolResult, run_tool)
- `wasm_loader` — load manifest.json + .wasm tool packages from directories
- Example WASM tool: `examples/wasm-tools/hello-tool/`

#### Agnostic Migration (Phase 5)
- Backend abstraction: `agents/backend/` package with `CrewBackend` trait, `CrewAIBackend`, `AgnosAIBackend`
- Feature flag: `AGNOSTIC_BACKEND=agnosai|crewai` routes crew execution
- Fleet shim: delegates fleet operations to AgnosAI via HTTP when backend is `agnosai`
- Docker Compose: `agnosai-server` service with `agnosai` and `e2e` profiles
- Dual-backend test infrastructure (unit + E2E)

### Changed
- License corrected from Apache-2.0 to AGPL-3.0-only in README
- Architecture diagram updated from fake workspace to actual single-crate structure
- Quick start commands and usage imports corrected
- `CONTRIBUTING.md` rewritten for actual single-crate structure
- Configurable server port via `PORT` / `AGNOSAI_PORT` env vars (was hardcoded 8080)

### Fixed
- **Four duplicated top-level constants in `src/`, three with different values —
  and the compiler warns about none of them.** Found by a flat-namespace audit
  run as the prerequisite for porting `mcp.rs`.

  Cyrius has one global symbol table and last-definition-wins. It emits
  `warning: duplicate fn` for a repeated **fn** and is **silent** for a repeated
  `var` or enum member — so `grep "duplicate fn"` on the build log, the obvious
  check, structurally cannot catch this class.

  | constant | | |
  |---|---|---|
  | `AGN_AC_SIZE` | `server_auth.cyr` = **24** | `orch_audit.cyr` = **48** |
  | `AGN_CE_SIZE` | `server_sse.cyr` = **24** | `orch_plan_cache.cyr` = **32** |
  | `AGN_RR_SIZE` | `server_routes.cyr` = **24** | `tools_remote_registry.cyr` = **40** |
  | `AGN_REQ_SIZE` | `core_resource.cyr` = 40 | `llm_hoosh.cyr` = 40 |

  Three of the four are **struct sizes passed straight to `alloc()`**. Nothing
  misbehaved, but only by accident of include order: each file's own `alloc()`
  happens to be parsed after its own definition and before the redefinition.
  Reordering `src/main.cyr`'s includes, or adding a module that used one of these
  names, would have silently under-allocated a heap struct with no diagnostic.
  All eight now carry module-unique names; behaviour is unchanged (52/52 suites,
  837/837 coverage, before and after).

- **`_agnosai_is_digit` hoisted into `src/units.cyr`.** It was defined
  byte-identically in both `server_ssrf.cyr` and `server_output_filter.cyr` — a
  silent last-definition-wins pair, benign only while the bodies agreed. This was
  documented as "hoist at the next touch" and the new gate forced the issue.
  agnosai's own duplicate-fn warnings are now **zero** (build total 36 → 35; the
  remaining 35 are all lib-vs-lib).

- **`src/main.cyr`'s entry-point `var r` renamed** to `_agnosai_exit_code`. A
  bare single-letter top-level `var` is a global in the flat namespace.

### Added
- **`scripts/check-symbols.sh` + a CI gate.** Two rules the compiler cannot
  enforce: no name defined twice in `src/` across **all** definition kinds (fn,
  var, enum member), and every top-level symbol `agnosai_*`/`_`-prefixed. The
  second rule closes the entire ~180-name unprefixed export surface of
  `lib/bote-core.cyr` at once, with no denylist to maintain. Runs before Build.

### Security
- Constant-time auth comparison (prevents timing attacks on shared secret)
- JWT expiry enforcement (defense-in-depth, rejects tokens without `exp` claim)
- `#[serde(deny_unknown_fields)]` on all API input types (TaskRequest, CrewRunRequest, A2ARequest, JsonRpcRequest)
- ZIP bomb protection in definition packaging (size limits, entry count, path traversal)
- NaN panic fix in replay buffer (`partial_cmp` with fallback)
- Load test duration clamped to 1-300 seconds (prevents division by zero)
- Environment sanitization: `LD_PRELOAD`, `LD_LIBRARY_PATH`, `DYLD_*` stripped from all sandboxed subprocesses
- Unbounded `active_crews` growth fixed (capped at 1000 with eviction)
- Concurrent crew limit enforced via semaphore (from `ResourceBudget.max_concurrent_tasks`)
- Crew execution timeout via `tokio::time::timeout` (from `ResourceBudget.max_duration_secs`)
- PubSub recursion depth limit (MAX_MATCH_DEPTH=32) prevents stack overflow
- IPC zero-length frame rejection
- IPC EOF vs truncated frame distinction in error messages
- Fleet barrier deadlock prevention (`force_barrier()`, `remove_node()`)
- Fleet checkpoint phase isolation (`is_checkpointing` flag)
- Fleet relay poisoned mutex recovery (resets seen-map instead of using corrupted data)
- A2A field validation (string length 10k, metadata 64 KiB)
- A2A DNS rebinding protection (blocks `.local`, `.internal`, `.localhost` suffixes)
- A2A shared HTTP client with 30s timeout (was creating new client per callback)
- Request concurrency limit (100 concurrent requests via tower)
- Scoring penalizes malformed `required_tools` context (0.5 instead of 1.0)
- Crew dependency cycle detection at API level (DFS before orchestrator)
- Error leakage prevention (internal errors logged at ERROR, generic message returned to client)

### Infrastructure
- `.gitignore`: `**/target/` (catches SDK/example build dirs), `.claude/`
- `SECURITY.md`, `CODE_OF_CONDUCT.md` added
- `deny.toml` for cargo-deny (license allowlist, ban wildcards, crates.io only)
- `supply-chain/config.toml` for cargo-vet (imports Mozilla audits)
- `docs/development/threat-model.md` — 6 attack surfaces mapped
- `docs/guides/adding-wasm-tools.md` — community SDK guide
- Fuzz testing: 4 targets (agent_definition, crew_request, preset_json, tool_input)
- CI: cargo-vet job, coverage job (≥55% gate), benchmark job, fuzz job (5 min), feature matrix testing, MSRV validation
- Makefile: `audit`, `deny`, `vet`, `bench`, `fuzz`, `coverage` targets
- `Cargo.toml`: `homepage`, `documentation`, `keywords`, `categories`, `exclude` fields
- Comprehensive structured logging (auth, orchestrator, crews, MCP, A2A)
- `#[must_use]` on `Result<T>` type alias
- Doc comments on all public types, enums, type aliases, and struct fields
