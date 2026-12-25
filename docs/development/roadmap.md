# AgnosAI — Roadmap

> **Forward-facing only.** Open work, in the order it can ship, in plain words. What shipped is in
> [`CHANGELOG.md`](../../CHANGELOG.md) and leaves this file when it ships. Why a design was chosen is in the
> [ADRs](../adr/). What is true right now (versions, pins, test counts, sizes) is in [`state.md`](state.md).
> [`cyrius-port-plan.md`](cyrius-port-plan.md) is the port's reasoning archive, and
> [`known-unreachable.md`](known-unreachable.md) records code kept for oracle shape.

**Status as of 2.9.1 (2026-12-24).** No release is planned by number. Nothing agnosai started is left open: what cyrius
6.7.24 brought is taken up, and so is the label for outside text. What can ship next is under [Start here](#start-here).
The rest waits on another project, or on a decision of the user's.

**Building and testing.** `cyrius build src/main.cyr build/agnosai`, `cyrius test tests`, `cyrius coverage --min 80`. A
release goes through `scripts/gate.py`; [the guide to testing](../guides/testing.md) says how to read it, and
[`CLAUDE.md`](../../CLAUDE.md) has the rules a change must meet.

**How releases are ordered.** A release holds only work that can ship now. Work that waits on another project is not
given a number: it is listed under [*Waiting on another project*](#waiting-on-another-project), with its filed issue,
and takes the next free release once the fix ships. A pin can move, but it moves here, on purpose. agnostic's roadmap
leans on the minor lines (2.3 tools, 2.4 approvals and budgets, 2.5 the durable log, 2.6 MCP and A2A), so a line's
theme does not change without telling it. It leans on nothing from 2.7 on.

## What agnosai is

Provider-agnostic agent orchestration in Cyrius: crews, tasks, tools, delegation. Ported from the Rust line,
at parity with it and past it. A library with a binary (design principle 5), and every deliberate
divergence from the Rust line's wire carries an ADR.

**There is no carve-out.** An agent's `personality` was the only item the user ever set aside, until bhava had a Cyrius
port, and 2.7.0 brought it over.

## Design principles

1. **Wire compatibility** — the REST/MCP/A2A surface matches the Rust line's, which is in git history
   (`git show 2.7.0:rust-old/<path>`). Every deliberate divergence carries an ADR.
2. **Sandbox by default** — untrusted code never runs unsandboxed
3. **Single binary** — no container orchestration for single-node deployments
4. **Concurrency via `sandhi_server_run_pooled`** — follow daimon, not hoosh (see port plan, "The concurrency decision")
5. **Library first** — agnosai is a library with a binary, not a framework
6. **Lockstep with ai-hwaccel** — aligned versioning, shared practices, same CI rigor

## Performance targets

Carried from the Rust line as *goals*, not as comparisons: the Cyrius baseline starts fresh (see CLAUDE.md).

| Metric | Target |
|--------|--------|
| Boot to ready | <2s |
| Memory (idle) | <100 MB |
| Crew creation | <10ms |
| Concurrent crews | 100+ |
| Fleet msg overhead | <1ms |

## Start here

Each of these can ship by itself, and none is needed by another. The first is worth the most.

### Have Anthropic keep a tool loop's prompt

A task with tools sends its whole transcript again on every turn, up to 17 times. Anthropic reads a part it has kept at a
tenth of the price, and charges a quarter more to keep it. hoosh passes a top-level `cache_control` on
since 2.13.0, to Anthropic and OpenRouter (its ADR 017), and leaves it to the client to ask. agnosai never does.

- **How.** A field on the inference request (`src/llm/hoosh.cyr`), set for a request that carries tools
  (`src/tool_loop.cyr`), from the first turn on.
- **Done when** a test sees the field on every turn of a tool loop and on no request without tools, and the cost of a loop of
  several turns is written down before and after, against the real provider, which needs the user's key.

### Let an agent say how much its model may write

Every request asks for 4,096 tokens at most (`AGNOSAI_CREW_MAX_TOKENS`), and a model's thinking counts. Since 2.9.0 a task
whose model spends them all before it answers fails and says so, and there is no setting that would help it.

- **How.** `max_tokens` on an agent, in the library, the crew request and a definition file, held to a sane range, with
  today's number when it is not set.
- **Done when** the request carries it, a wrong one is refused as an agent's other fields are (ADR 045), and it survives a
  crew's log and a manifest.

### Read and send MCP's own words for what a tool does

MCP tools carry `readOnlyHint` and `openWorldHint`, which say what `agnosai_tool_with_changes` and
`agnosai_tool_with_outside_text` do ([ADR 048](../adr/048-ask-before-a-tool-changes-something-once-outside-text-was-read.md)).
`/mcp` could send them with each tool it lists. Reading them from a remote server waits for bote's client, and what a remote
server says of its own tools is a claim, not a promise.

### Let a crew's deadline end the call it is waiting for

A crew's `max_duration_secs` is read between calls, so a crew given one minute can wait eleven for a model that is slow (or
for a gateway whose machine died with the request in hand), and
one whose last answer comes late has completed. The time left could be the call's own limit (`_agnosai_hoosh_chat_a`, whose
timeouts are the process's).

- **It changes how a crew ends**, `failed`, `reason: timeout`, where it completed late, so it needs an entry under *Breaking*.
- **Done when** a crew with one second and a gateway that never answers ends within two, in each mode, and says why.

### Ask again while a gateway restarts

A connection that fails is not tried again, so a crew that runs while hoosh restarts loses every task it starts meanwhile.
It cannot simply be tried again: sandhi's `CONNECT` is a refused connection and also a gateway that took the whole prompt
and then closed, which may have been paid for.

- **How.** Tell the two apart, by opening the connection before the prompt is sent, and wait only for the first. No longer
  than the crew's deadline, or a minute without one, with one log line that says it waits.
- **Done when** a crew started while its gateway is down completes once it is up, and one whose gateway closes with the
  prompt in hand is asked once.

## Waiting on another project

None of this has a release number, and none of it holds a release above. Each takes the next free release once what it
waits on ships.

### Reports still open

**⚠ A filing is only visible upstream once it is committed and pushed in that project's repo.** That is the user's to do.
Checked on 2026-12-25.

| What agnosai would do | Waits on | Issue | agnosai's half, once it ships |
|---|---|---|---|
| **Offer a model the tools of a remote MCP server** | bote has no MCP client, **and its roadmap lists one as a non-goal**, so this needs a decision first (*Decisions for the user*) | bote `docs/development/issues/2026-11-07-agnosai-no-mcp-client-to-call-a-hosts-tools.md`, ⚠ **written 2026-11-07, not committed** | Register each remote tool with `agnosai_tool_new`: the registry and the loop need nothing else (ADR 029, rule 4) |
| **Drop the words that mark a model as no chat model** (ADR 030) | hoosh 3.0.1 compares its own words case-sensitively, so `Qwen/Qwen3-Embedding-0.6B` is listed with no `kind`. **Repaired in hoosh 3.0.2** (2026-12-25) | hoosh `docs/development/issues/archived/2026-12-24-agnosai-the-kind-of-a-model-depends-on-its-ids-capitals.md`, resolved | Delete `_agnosai_model_is_chat` and its words, once 3.0.2 is the oldest gateway agnosai supports. With 3.0.1 they are still needed |
| **Give back all a load test used** | Three small blocks a simulated user stay after each run, as sandhi's connection pool had no call that ends it. **sandhi 1.14.13 has one**, `sandhi_http_pool_free` (2026-12-25), but agnosai's sandhi is the one its cyrius holds: 1.14.10 in 6.7.24, and 1.14.12 in 6.8.3 | sandhi `docs/development/issues/archive/2026-12-24-agnosai-a-closed-pool-keeps-its-routes.md`, resolved | One call where `src/tools/builtin/load_testing.cyr` closes a user's pool, once agnosai's cyrius pin has it. **The pin moves when the user says, and not for this** |
| **Take ai-hwaccel 2.6.0** | Its bundle has a function named `_hex_digit`, which reads a hex digit. patra has one of that name, which writes one, and Cyrius keeps the last. Linked together, patra's JSON writer puts the byte 0xFF where a control character's digits belong (`patra_json_build` with `"a\x01"`), and nothing says so but a compiler warning. `scripts/check-symbols.sh` refuses it. Nothing in agnosai calls that writer, but a consumer may | ⚠ **Not filed.** ai-hwaccel's `src/detect/platform.cyr`: a prefix on the name | Move the tag from 2.5.7. 2.6.0 also finds Groq cards, Samsung and MediaTek NPUs, and AGNOS's own GPU |

hoosh 3.0.1 also asks a provider four times about a `429` whose code is `insufficient_quota`, which no second call can change.
hoosh 3.0.2 asks once, and agnosai has nothing to do for it.

bayan's refusals of block scalars, flow mappings, anchors and tags are deliberate (its ADR 0008), so that is a scope
request to raise only if a definition file needs one, and it is not owed.

### Send the label for outside text to daimon

A tool that daimon runs could be told that the task asking has read outside text. That waits for t-ron to have a policy for
it (daimon's roadmap has the item).

### Send a task's output schema to the provider: waits for hoosh 3.1.0

A task's `output_schema` is written into its prompt (`_agnosai_crew_user_message_a` in
`src/orchestrator/crew_runner.cyr`) and the answer is checked afterwards, at the top level only: its type and its
required keys. A bad answer costs up to two more calls (`AGNOSAI_MAX_VALIDATION_RETRIES`). The large providers can hold
a model to a schema while it writes, but hoosh drops the field on chat requests today. `response_format` is planned for its
3.1.0.

- **agnosai's half.** A schema field on the inference request (`AgnosaiInferenceReqOff` in `src/llm/hoosh.cyr`), set by
  the crew runner from `agnosai_task_output_schema`. Keep the prompt text and the check: a local model may ignore the
  field, and a refusal or an answer cut short still does not match.
- **When the gateway answers 400**, send the request again without the field, and leave it out for that model from then
  on.
- **Say in the guide** that Anthropic refuses an object schema without `additionalProperties: false`
  ([its rules](https://platform.claude.com/docs/en/build-with-claude/structured-outputs.md)). Decide what a task with
  both tools and a schema does on Gemini, which takes the two together only from Gemini 3.
- **Done when** a test sees the schema in the request body, a stub that refuses the field still gets its task finished
  the old way, and the number of retries per task is written down before and after.

## Decisions for the user

> ⚠ **A decision already made does not belong here.** The `personality` deferral sat here for weeks after bhava was
> settled and got asked again. When an item is decided, move it to *Settled decisions*, written out.

| Decision | Needed by | Where it stands |
|---|---|---|
| **Who owns the MCP client: bote, or agnosai and agnostic?** | Before remote MCP tools | bote's roadmap lists an MCP client as a non-goal (`docs/development/roadmap.md:206`), its own consumer audit lists it as a gap daimon and thoth want (G10), and agnosai and agnostic settled on 2026-10-07 that it is bote's. The bote filing above states all three. Everything but that one line of bote's roadmap agrees, and bote already has the wire types and both transports, so the recommendation is to strike the line |
| **Ask before a tool changes something, by default?** | Before a 3.0 | `AGNOSAI_ASK_AFTER_OUTSIDE_TEXT` is off (ADR 048). On, every crew whose tools have not said what they do waits for a reviewer, or has its calls refused, which is every consumer's tools today. It is the safer default, and a breaking one. agnostic would first say of each of its tools whether it reads or changes anything |
| **Refuse an address by what its name resolves to?** | Any time | The SSRF guard reads the address written in a URL and does not resolve a name, an accepted risk since ADR 025. It weighs more since 2.9.0: an A2A `callback_url` is its sender's to choose, and callbacks go out now. Refusing every private address would also refuse a receiver reached by its service name on a private network, `http://agnostic:8000/…`, so it needs a setting for those. A name that answers differently the second time it is asked would still get past, unless the address that was checked is the one dialled |
| **Make CI's Lockfile step fail on a drifted lock (`cyrius deps --locked`)?** | Any time | `CLAUDE.md` has CI resolve the lock rather than audit a committed one. Since cyrius 6.7.6 a plain local `cyrius deps` writes the same 9-pin lock CI does, so `--locked` would now catch a tag that moved upstream. Adopting it changes the policy that file states |
| **Should the server run crews for tenants?** | Before the server takes requests for more than one party | 2.4.1 gave the orchestrator tenants (ADR 033), and agnostic, which has its own, can name one per crew. The server has none: who a request runs for would have to come from its JWT, which says nothing of a tenant today, and a tenant registry would need configuring. Until then, each server's crews share its per-crew budget and its turns |
| **Note the 2.1.5 exception in the CHANGELOG, or change its policy line?** | Any time | `CHANGELOG.md:6` claims Semantic Versioning, but 2.1.5 shipped a `### Breaking` section under a patch number (*Settled decisions*) and neither says so |

## Settled decisions

Decided, and **not to be re-raised**. Each entry gives the date, the decision, the reason, and where the full reasoning
lives.

- **Scope: the whole Rust line was owed** (2026-08-07). The user overturned a narrowing of v2.0 to the default cargo
  build. That narrowing was written by earlier sessions and repeated across four handoffs, but never decided by the
  user; only bhava was a user decree. **A cargo feature gate is not a scope boundary.** Never add an exclusion row: if
  something looks impossible, prove it — name the missing primitive, grep `lib/` for it, and file the upstream ask.
  [`cyrius-port-plan.md`](cyrius-port-plan.md) (lines 12, 320).
- **`rate_limit` is mounted by default** (2026-08-13). 100 req/s per client key, burst 200; `AGNOSAI_RATE_LIMIT=0`
  restores the oracle's exact wire. The user's reason, verbatim: *"agnosai ships safe-by-default for operators who
  don't read docs; cause most people and even agents TLDR."* [ADR 021](../adr/021-rate-limit-mounted-by-default.md).
- **`personality` was deferred, never dropped, and shipped in 2.7.0** (recorded 2026-08-07, re-affirmed 2026-08-13, the
  release set 2026-12-18, the user; ADR 043).
- **`builtin_presets()` stays cold** (2026-08-13). No memoization; the oracle's shape stands
  (`rust-old/src/definitions/loader.rs:122` has no cache either) and no ADR is owed. The user's reason, verbatim:
  *"presets can be cold; as agent might get different instruction sets than presets and seems a waste of speed
  improvements."* The route is not hot, and a process-lifetime cache of parsed structs is shared mutable state this tier
  avoids. The cost accepted: ~0.9 ms CPU and ~1 MB of arena churn per `GET /api/v1/presets`, reclaimed per request
  since 2026-08-11. CHANGELOG [2.0.0].
- **Benchmarks run rounds × batch** (2026-08-13). Every `.bcyr` runs `_BR = 5` rounds of batch/5, so min/max are real
  samples (one sample per row had made min == max == avg, hiding ~5% run-to-run spread); total work is unchanged, and
  the whole CSV was re-baselined that day. `tool_registry_register` stays single-batch (it would measure fill level).
  **Standing rule for bench edits:** a row that consumes state (drains, dedups, subscribes) must index a distinct slice
  per round (`_r * (n / _BR)`) or be exempted. Find such rows by diffing every average against the pre-change run: of
  the six found, an assertion caught one. CHANGELOG [2.0.0].
- **Dispatch bench rows include body serialization** (2026-08-13). `benches/server.bcyr`'s `route_*` rows measure the
  full route: `_b_render_body` / `_b_render_body_a` reproduce `_agnosai_serve_send`'s branch set, matching the oracle's
  tower-service bench (`rust-old/benches/server.rs:43-62`). Stopping at the response object hid serialization
  regressions. CHANGELOG [2.0.0].
- **2.1.5 shipped as a patch despite a `### Breaking` section** (2026-10-04). The user tagged 2.1.5, then 2.1.6: the
  span-vocabulary and genai API break shipped under a patch number, not 2.2.0 or 3.0.0. No known consumer was affected
  (agnostic, daimon and thoth were checked and call none of the removed names). Open follow-up: *Decisions for the
  user*. CHANGELOG [2.1.5].
- **A selection explanation keeps no per-run record** (2026-10-03). `agnosai_explain_selection_a` is a library call with
  no wire field and no ADR. The crew run keeps no breakdown, which would cost agents × tasks entries on the global bump
  every run; consumers recompute from the spec. That is exact while selection is a pure function of roster and task,
  and hierarchical crews (2.4.3) kept it one: a run ranks the workers `agnosai_hierarchical_workers_a` returns
  (ADR 035). CHANGELOG [2.1.5].
- **The tool SDK and `examples/wasm-tools/` stay Rust** (2026-08-11). Not a deferral. `sdk/agnosai-tool-sdk/` is a crate
  third-party tool authors compile to `wasm32-wasip1`; rewriting it in Cyrius would break every tool author on the
  published protocol. agnosai owes conformance only — the `{"parameters": …}` stdin and `{"result", "success",
  "error"}` stdout contract — which `src/tools/wasm_tool.cyr` implements and `tests/tools_wasm.tcyr` pins.
  [`adding-wasm-tools.md`](../guides/adding-wasm-tools.md).
- **No history rewrite for `probe_key_tmp.pem`** (2026-08-10). The deleted test key stays reachable in `bb76e67`. It
  was generated locally for a probe and never a credential; rewriting `main` costs more than it saves. `.gitignore`
  carries `*.pem` / `*.key`. [`traps.md`](traps.md), *Known, and left as it is*.
- **Trace context is threaded explicitly, not thread-local** (2026-10-03). agnosai passes span contexts down its call
  path and never reads sakshi's process-global trace id: `thread_create` gives each worker a zeroed TLS block,
  agnostic's crews run on a detached thread, and `thread_local_get` faults on a main thread with no block.
  [ADR 023](../adr/023-genai-semconv-spans-and-w3c-trace-context.md).
- **Per-task audit only in sequential mode is parity** (2026-08-06). The oracle's only `audit_record` call site is in
  its `run_sequential` (`rust-old/src/orchestrator/crew_runner.rs:294`), so parallel and DAG modes never audit per
  task, and no per-worker audit scratch is owed. CHANGELOG [2.0.0].
- **Literal hoisting scope** (2026-08-07). Hoist a literal to a process-lifetime global only when a loop body or an
  unconditional envelope reaches it; an arena allocation is not free (~11 ns plus a 16 B header), and hoisting took
  `/dashboard/crews` 6,881 → 5,217 ns. Error messages stay inline: built at most once, for a request that already
  failed. The `str_from_a` sites left in `src/` (338 at the count) are deliberate, as are three in-loop sites on return
  paths (`sandbox/oci.cyr:250-251`, `crew_runner.cyr:990`) that a naive scan keeps finding. The `_a` forms keep their
  signature and return the global. [`cyrius-port-plan.md`](cyrius-port-plan.md) (:372), CHANGELOG [2.0.0].
- **The JWT `alg` check runs after signature verification** (2026-07-31). By design: parsing attacker-controlled JSON
  before authenticating measured ~53x heap amplification, so a rejected token paying the modexp is the accepted cost.
  CHANGELOG [2.0.0], *Security*.
- **cyrius 6.6.6's by-value struct deep copy does not reach `: Str` parameters** (2026-09-26). 42 functions take a
  `: Str` and 141 sites store one into a heap object or a `vec` that outlives the call; they would dangle if the copy
  applied. It does not: `Str`, `Result`, `Option` and `Tagged` are excluded by name (`_local_is_sptr_param`, 6.6.6
  bite 16b) and stay pointer rebinds, and agnosai declares no struct-typed parameters. No change needed. Full
  read-through: `git show 2.1.6:docs/development/roadmap.md`, *Moving the cyrius pin to 6.6.6*.
- **Not adopted: free-form swarms or parallel writers as an engine mode, and screen-scraping coordination**
  (2026-10-03). The evidence runs against the first: MAST (NeurIPS 2025), Cognition 2026, and Tran & Kiela 2026 (single
  agent ≥ multi-agent at an equal token budget). agnosai has structured events, which is why it needs no herdr-style
  scraping.
- **Federation adopts any declaration whose term is not stale** (2026-11-05).
  `agnosai_federation_declare_coordinator` keeps its `term < current` guard. Adopting a higher term is the
  leader-election rule. Refusing a conflicting declaration at the same term would buy nothing, because with no vote a
  peer could declare at term+1 instead. Federation trusts its peers; `threat-model.md` surface 4 says so, and the
  reasoning is in `src/fleet/federation.cyr`'s header.
- **`rust-old/` went at 2.7.1, once every Rust porting item was done** (2026-11-05 and 2026-11-06, the user). "If all the
  rust porting items are done then deleting at 2.3.0 is fine", then, when asked whether the carve-out was exempt: "rust port
  is not done if bhava is still missing". So it waited for `personality`, at 2.7.0.
- **`assert` stays in `[deps] stdlib`; only `bench` moved to `[test] stdlib`** (2026-11-05, 2.2.3 audit).
  `src/learning/optimizer.cyr` calls the stdlib's `panic()`, which lives in `lib/assert.cyr` and is documented there as
  the runtime guard for library code. So `assert` is a real production leaf, and a consumer's sidecar naming it is
  correct, not test-leaf leakage.
- **The MCP client is bote's** (2026-10-07). A crew's agents reach external MCP servers through bote, by way of
  agnosai's tool registry; neither agnosai nor agnostic carries its own MCP client. bote is the ecosystem's MCP layer,
  built so that apps stop implementing MCP each for themselves. Recorded in agnostic's `roadmap.md` (*Settled
  decisions*) the same day. ⚠ **bote's roadmap disagrees** (*Decisions for the user*).
- **The gateway is hoosh 3.0.1 or newer** (2026-12-24, the user: 2.9.0 moves to hoosh 3.0). What older gateways needed is
  gone. [ADR 047](../adr/047-the-gateway-is-hoosh-3-and-says-what-went-wrong.md).
- **The roadmap is by release, in plain words, and blocked work never goes first** (2026-11-07, the user). No item
  codes: a release says what it does. A release holds only work that can ship now, and work waiting on another project
  goes under *Waiting on another project* with its filed issue, until the fix ships.

## Looked at and not worth it

- **A full JSON Schema validator.** The top-level check is enough to catch a wrong answer; holding the model to the
  schema is the provider's job, through hoosh (*Waiting on another project*).
- **An interpreter for plans a model writes**, which keeps data and instructions apart by construction
  ([CaMeL](https://arxiv.org/abs/2503.18813)). It solved 77 % of its benchmark's tasks where the undefended agent solved
  84 %, and it is a second engine. The label for outside text (ADR 048) does the part that matters most.

## Small corrections to make

- `agnosai_task_with_agent` says it assigns an agent to a task, and no run reads it: the scorer picks. Either a run honours
  it, or its comment says it is only kept. The Rust line had the same.
- **A stop waits out its 25 s when a reviewer is being waited for**, as the wait does not look at the stop
  (`src/orchestrator/approval.cyr`). Rejecting at the stop would end the crew in order, and its log could resume it.
- **A stream that starts between a crew's last event and its end** gets `connected` and then the end, with neither the event nor
  an error (`src/server/routes/sse.cyr`). It could say how the crew ended, which the registry knows.
- `agnosai_pubsub_publish` leaves each message, and the parts it splits a topic into, on the heap that never frees. Nothing in
  the server publishes, so this is a library caller's.
- The output filter misses a key right after a control character that JSON writes as `\b`, `\f` or `\u0001`, when it is
  given the JSON as text (`src/server/output_filter.cyr`). `\n`, `\r` and `\t` are known.

## Out of scope

- The rest of bhava: mood, sentiment, archetypes and the other modules. The Rust line turned three of them on and called
  none. A mood that changes while a crew runs would also end the recomputed selection explanation (*Settled decisions*).
- Any comparison of Cyrius benchmark numbers against the frozen Rust CSV.
- `fleet/discovery` beyond the oracle's own 174-line stub, which `rust-old` calls a stub itself. `lib/net.cyr` has no
  SRV resolver. Finishing it is a scope decision nobody has made, not owed work.
- Python bindings: demand-gated, a separate crate (`cdylib`, maturin).

### A note, not a filing: an OpenTelemetry library

There is no Cyrius OTel library, and hoosh (`src/lib/otlp.cyr`) and agnosai (`src/telemetry/otlp.cyr`) hand-rolled the
same subset, because ADR 003 forbids depending on hoosh as a library. By the port's rule (`CLAUDE.md`, *Refactoring*)
the third instance is when the abstraction gets extracted. It would be a sibling repo with its own `dist/` bundle, not a
stdlib module, and naming is the user's call. It would own OTLP/protobuf (itself probably a separate codec repo), the
span model, context propagation with an explicit-context API (ADR 023 records why thread-local cannot serve agnosai), a
batching exporter, and metrics and logs. `src/telemetry/otlp.cyr` would collapse to an adapter, as `fleet/relay` did
onto majra.

## Item codes in older text

Releases before 2.3.2 named items by code, and older comments and ADRs still cite them. This only maps a
code to where its work is now. Nothing new gets one.

⚠ **Three release numbers moved at 2.3.3.** Confinement left *Waiting on another project* when kavach 3.14.7 shipped,
and took 2.3.4 as the threat model's largest gap. So text written for 2.3.2, its CHANGELOG entry included, means
2.3.5 where it says WASM tools at 2.3.4, 2.3.6 where it says network tools at 2.3.5, and 2.3.7 where it says JSON forms
and log fields at 2.3.6.

⚠ **The 2.7.x numbers moved on 2026-12-18**, when `personality` took 2.7.0 and the deletion 2.7.1. Text written before
then, in the CHANGELOG, `state.md` and five benchmark headers, means 2.7.2 where it says tests and benchmarks at 2.7.0,
2.7.3 where it says benchmark levels or crew rows at 2.7.1, and 2.7.4 where it says housekeeping at 2.7.2.

| Code | Now |
|---|---|
| B5 | shipped in 2.7.0, `personality` (ADR 043) |
| B6 | shipped in 2.4.1, budgets and caps (ADR 033) |
| B7 | shipped in 2.6.2, the tracing export (ADR 042); its items 8 and 9 in 2.3.0 |
| B8 | shipped in 2.6.1, server edges (ADR 041); RSA over 4096 bits in 2.9.0 |
| B9, B32 | shipped in 2.3.5, WASM tools (ADR 019's 2.3.5 addendum) |
| B10, B11 | shipped in 2.3.7, JSON forms and log fields |
| B12, B14 | shipped in 2.7.2, tests and benchmarks |
| B13, B36 | shipped in 2.3.6, network tools |
| B15 | shipped: `StateStore` in 2.5.0 (ADR 036), the rest in 2.7.4 |
| B16 | chunked request bodies, read since 2.8.7 |
| B18, B20, B27 | shipped in 2.7.3, benchmark levels |
| B25 | shipped in 2.6.1, server edges |
| B34 | shipped in 2.7.4 |
| B33 | shipped in 2.3.1, and its hoosh half in 2.3.3 |
| B35, B40 | shipped: confinement in 2.3.4 (ADR 031), and B40's WASM half in 2.3.3 with kavach 3.14.7 |
| B37 | shipped in 2.4.0, the crew lifecycle (ADR 032) |
| B38 | shipped in 2.5.1, the server's own crews in arenas |
| B39 | an HTTP exchange leaves nothing behind, since 2.9.0 |
| B41 | shipped in 2.3.2 |
| C | the rows of *Waiting on another project* |
| D1–D9, F7 | *Settled decisions* and *Decisions for the user*, by their titles |
| F2 | shipped in 2.4.3, hierarchical crews (ADR 035) |
| F3 | shipped in 2.4.0, the crew lifecycle (ADR 032); its resync snapshot in 2.5.0 (ADR 036) |
| F4 | shipped in 2.5.0, durable execution (ADR 036) |
| F5 | shipped in 2.4.1, budgets and caps (ADR 033); the delegated worker's level in 2.4.3 (ADR 035) |
| F8 | shipped in 2.6.0: MCP 2026-07-28 (ADR 039) and A2A 1.0 (ADR 040) |
| F9 | shipped in 2.4.2, the hand-off of a dependency's answer (ADR 034) |
