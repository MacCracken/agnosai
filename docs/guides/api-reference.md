# API Reference

AgnosAI exposes a REST API from the `agnosai` binary, served by
[sandhi](https://github.com/MacCracken/sandhi) over a pooled worker model.

> Both names in the previous sentence changed with the Cyrius port: the binary
> was `agnosai-server` and the server was axum. The routes, status codes and
> bodies below did not — they are held to the Rust tree as the parity oracle.

## Endpoints

⚠ This table listed **6** of the **19** routes the router served (20 since 2.5.0's snapshot). The rest were
undocumented, and `/api/v1/crews/{id}` was marked "(placeholder)" long after it
started returning real state. Until 2.1.7 it still named 18: it listed a `GET`
on `/api/v1/tools/{name}`, which the router has never served (it is `DELETE`, as
in the oracle), and left out `GET /api/v1/approvals`.

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/health` | no | Liveness probe |
| GET | `/ready` | no | Readiness probe (includes version) |
| GET | `/metrics` | no | Prometheus exposition |
| POST | `/api/v1/crews` | yes | Create and execute a crew |
| GET | `/api/v1/crews/{id}` | yes | The crew's state |
| POST | `/api/v1/crews/{id}/cancel` | yes | Request cancellation |
| GET | `/api/v1/crews/{id}/stream` | yes | SSE event stream for one crew |
| GET | `/api/v1/crews/{id}/snapshot` | yes | Each task's status and the crew's `seq`, to resync a stream from (2.5.0) |
| GET | `/api/v1/agents/definitions` | yes | List agent definitions |
| POST | `/api/v1/agents/definitions` | yes | Register an agent definition |
| GET | `/api/v1/tools` | yes | List registered tools |
| DELETE | `/api/v1/tools/{name}` | yes | Unregister a tool |
| GET | `/api/v1/presets` | yes | List presets |
| GET | `/api/v1/dashboard/crews` | yes | Crew history |
| GET | `/api/v1/dashboard/agents` | yes | The agents that had a task in any crew the registry holds (through 2.8.4, only those a model answered for) |
| GET | `/api/v1/approvals` | yes | Pending human-in-the-loop decisions |
| POST | `/api/v1/approvals` | yes | Submit a human-in-the-loop decision |
| POST | `/api/v1/a2a/receive` | yes | Accept a delegated task |
| POST | `/api/v1/a2a/status` | yes | A2A status |
| POST | `/mcp` | yes | Model Context Protocol JSON-RPC, 2026-07-28 and 2025-03-26 (2.6.0) |
| GET | `/.well-known/agent-card.json` | no | The A2A 1.0 Agent Card (2.6.0) |
| POST | `/a2a` | yes | A2A 1.0, the JSON-RPC binding (2.6.0) |

The three probes and the Agent Card are the only unauthenticated routes, and the allow-list is
written that way deliberately — a route added without thought defaults to
**protected**. The card is public because discovery cannot carry a token: it says how to
authenticate to the endpoint it names.

A path in this table requested with another method is **405**, with an `Allow`
header naming the methods it takes (`Allow: GET, POST` for the definitions
route; since 2.1.7). A path not in it is 404.

**A path parameter is percent-decoded** (2.6.1): `DELETE /api/v1/tools/my%20tool` removes the tool named
`my tool`, and `%2F` is a `/` inside the one parameter. `+` is a plus, and a `%` that starts no two-digit escape
stands as it is. A parameter that decodes to invalid UTF-8 is **400**, after auth. Through 2.6.0 a parameter was
the segment as it arrived.

**A request body may be chunked** (`Transfer-Encoding: chunked`, since 2.8.7; it was **501** before). It is answered
as the same body with a `Content-Length` is. A malformed one is **400**, one past the 10 MiB limit, chunk sizes
counted, is **413**, and one that has not ended after 60 s is **408**.

## Rate limiting

⚠ **Mounted by DEFAULT** at **100 req/s per client key, burst 200**
([ADR 021](../adr/021-rate-limit-mounted-by-default.md)) — a deliberate
divergence from the Rust tree, which ported the middleware and never installed
it. Over the limit a route answers **429**.

| variable | effect |
|---|---|
| `AGNOSAI_RATE_LIMIT` | requests/second per key. **`0` disables it entirely** |
| `AGNOSAI_RATE_LIMIT_BURST` | burst allowance (default 200) |

- The key is `X-Forwarded-For`'s first entry, else `X-Real-IP`, else the shared
  literal `"unknown"`.
- ⚠ Those headers are **client-settable**. Behind a proxy that OVERWRITES them
  the key is trustworthy; behind one that APPENDS (nginx's documented
  `$proxy_add_x_forwarded_for`) a client picks its own key — and can therefore
  drain a *named victim's* bucket, since the limiter runs before auth.
- `/health`, `/ready` and `/metrics` are **exempt**, so a flood cannot push a
  liveness probe into 429 and get the process killed.

## The gateway

agnosai needs hoosh 3.0.1 or newer ([ADR 047](../adr/047-the-gateway-is-hoosh-3-and-says-what-went-wrong.md)).

| variable | effect |
|---|---|
| `HOOSH_URL` | where it is |
| `HOOSH_TOKEN` | the bearer token sent with every request to it, when its `[auth]` names one. Never logged (2.9.0) |

hoosh 3.0 does not start on an address other machines can reach without a token, or `tokens = []` in its `[auth]` to say
that it is open on purpose. A proxy on the same machine, in front of one with no token, has to send `Host: localhost`.

**What it refuses is in the task's `output`**, with hoosh's own code:
`LLM error: hoosh returned HTTP 429 (rate_limit_exceeded, upstream, retry after 20 s): <its words>`. `upstream` says the
limit is a provider's, and not one of hoosh's own routes'. A fault that may pass is asked again: a `500`, a `503` or
hoosh's own limit up to three times, and a `408`, a `502` or a provider's `429` once, as hoosh has already asked the
provider four times. One that says when to come back is asked after that long, up to 30 seconds in all, if the crew's deadline allows. A quota that
is used up, a key the provider refuses, a failed connection, a `504` and an answer that did not come within 660 seconds are
not asked again.

## Model selection

An agent with no `llm_model` gets a model from hoosh's `GET /v1/models/catalog`, read once per process and again when a
selection fails ([ADR 030](../adr/030-a-model-comes-from-the-gateways-catalog.md)). `complexity` picks the tier: `low`
and `medium` are Capable, `high` is Premium.

| variable | effect |
|---|---|
| `AGNOSAI_MODEL_FAST` | the id the Fast tier means, sent exactly as written and checked against nothing |
| `AGNOSAI_MODEL_CAPABLE` | the same for Capable. With one set, that tier needs no catalog |
| `AGNOSAI_MODEL_PREMIUM` | the same for Premium |

An empty variable is none. Fast is reachable from the library's router and not from a crew today.

- ⚠ **With no catalog a crew that names no model fails**, before any request, and the task's `output` reads
  `LLM error: no model catalog: <why>; name a model on the agent, or set AGNOSAI_MODEL_CAPABLE`.
- A selection the gateway refuses reads the catalog again, and selects once more, unless a tool has already run.
- **hoosh's `tier` decides**: Capable is the first `standard` model listed, and Premium the
  first `premium` one, then `reasoning`. A tier with nothing in it takes the nearest tier below, then the nearest above.
  On hoosh's table today Premium is `claude-fable-5-1`, at $10/$50 per million tokens. Set `AGNOSAI_MODEL_PREMIUM` to
  hold a crew's `high` agents to less. A model hoosh's `kind` calls anything but `chat` is never chosen.
- **An agent with tools is never given a model hoosh says takes none.** ⚠ hoosh says `gpt-6-astra` takes them since
  2.14.1, so on an OpenAI route a `complexity: high` agent with tools now gets that one, at $10/$50 per million
  tokens. Where nothing listed takes tools, the task fails before any request with
  `LLM error: no model catalog: hoosh lists no chat model that takes tools; …`. The agent's own `llm_model` and the
  `AGNOSAI_MODEL_*` overrides are sent as written.
- A model hoosh has no row for is placed by what it declares and costs, and one whose id holds a word like `embed` is not
  taken for a chat model. See ADR 030.

## Tool sandboxes

Process and Python tools run under kavach's confinement
([ADR 031](../adr/031-confine-the-process-and-python-tiers-in-agnosais-spawner.md)): NO_NEW_PRIVS, kavach's seccomp
filter, and landlock rules giving read and execute on `/usr`, `/bin`, `/sbin`, `/lib*`, `/etc` and `/proc/self`, and
read and write on `/tmp`, `/dev/null`, `/dev/shm` and the call's work directory.

| variable | effect |
|---|---|
| `AGNOSAI_SANDBOX_READ_PATHS` | `:`-separated trees every confined tool may also read and execute |
| `AGNOSAI_SANDBOX_WRITE_PATHS` | `:`-separated trees every confined tool may also read and write |

Read once, at start-up. A path the host does not have is skipped.

- ⚠ **A tool reading outside the rules gets EACCES**, which includes `$HOME`, `~/.local`'s site-packages, `/var`,
  `/opt` and another process's `/proc`.
- ⚠ **A process or Python tool has no network unless its config allows it** (2.3.8): a TCP connect or bind, and any
  socket but a unix one, reads EACCES. `agnosai_process_config_set_network(c, 1)` and
  `agnosai_python_sandbox_with_network(s, 1)` allow it, and the manager's process tier follows the tool's policy. A
  kernel before landlock ABI 4 (Linux 6.7) leaves the tool the network, and the server warns once. WASM tools have none,
  and an OCI tool has none unless its policy allows it.
- ⚠ **A server running as root without `CAP_SETPCAP` refuses every process and Python tool**, with `failed to confine
  <program>: cannot bound capabilities`, since 2.3.6. With it, or as any other user, a tool holds no capabilities.
- ⚠ **A host where kavach cannot build its seccomp filter refuses every process and Python tool**, with
  `failed to confine: …`. A kernel with no landlock runs them with no filesystem rules, and the server warns once.

## Trace context

agnosai exports OpenTelemetry spans when `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT` (a complete URL,
used as-is) or `OTEL_EXPORTER_OTLP_ENDPOINT` (a base URL: `v1/traces` is appended, as the OTel
specification has it, unless the base already ends in `/v1/traces`) is set
(OTLP/HTTP+JSON; `OTEL_EXPORTER_OTLP_HEADERS` and `OTEL_SERVICE_NAME` are
honoured). The spans follow the OTel GenAI semantic conventions, pinned at
`open-telemetry/semantic-conventions-genai` commit `e07f4eba`
([ADR 023](../adr/023-genai-semconv-spans-and-w3c-trace-context.md)):

| span | kind | one per |
|---|---|---|
| `{method} {route}` | SERVER | request a guarded route answers (2.6.2) |
| `invoke_workflow {crew name}` | INTERNAL | crew run |
| `select_agent` | INTERNAL | task, the pick of its agent (2.6.2) |
| `invoke_agent {agent name}` | INTERNAL | task |
| `chat {model}` | CLIENT | inference attempt (hoosh call) |
| `execute_tool {tool name}` | INTERNAL | tool call |
| `sandbox {process, python, oci or wasm}` | INTERNAL | sandbox run (2.6.2) |
| `cancel_crew` | INTERNAL | cancel (2.6.2) |

They form one trace ([ADR 042](../adr/042-every-request-is-a-span-and-a-log-line-names-it.md)): a crew is the child of
the request that started it, each task and each pick of an agent the crew's, each inference and tool call its task's,
and a sandbox run its tool's. Since 2.3.8 each `chat` call sends `traceparent` to the gateway, naming its own span, so
hoosh records its own as that one's child and the trace runs on to the provider.

**A request gets a span once it is routed and authorized, on a route a credential guards.** The probes, the Agent Card,
a 404, a 401 and a 429 get none. The span is named by the route's pattern, `GET /api/v1/crews/{id}`. A 5xx marks it an
error, and any other status leaves its status unset. A request to `/mcp` carries its method as `mcp.method.name` and one
to `/a2a` as `rpc.method`. A stream's span ends with the stream.

A program that embeds agnosai and serves its own HTTP records its own, through the same exporter:
`agnosai_http_server_span_a` builds the span and `agnosai_telemetry_record_span_in` records it
([ADR 024](../adr/024-an-embedding-consumer-records-http-server-spans.md)).

**A W3C `traceparent` header joins the request to the caller's trace**, on every guarded route, and a `tracestate` beside
it is carried onto each span and on to the gateway. Header names are case-insensitive.

**`AGNOSAI_OTEL_INBOUND` says what a caller's header is worth** (2.6.2), read at start:

| Value | What a request's `traceparent` does |
|---|---|
| `honour`, the default | The request joins its trace and keeps its sampling decision |
| `restart` | The request starts a trace of its own, sampled, linked to the caller's span |
| `record` | The request joins its trace, and is recorded whatever it says of sampling |

Any other value is read as `restart`, with a warning. A server that strangers can reach wants `restart`.

- **It never changes a response.** A missing, malformed or unsupported
  `traceparent` (anything but W3C Trace Context Level 1 version `00`: 55 bytes,
  lowercase hex, non-zero ids) is never a 4xx. The work simply starts a new
  trace.
- **Sampling is ParentBased** under `honour`, the OTel SDK default: a `traceparent` whose
  trace-flags byte has the sampled bit clear (`-00`) suppresses the request's
  spans entirely.
- ⚠ **Under `honour` the header is trusted as it is.** Any client that can reach a guarded route
  chooses the trace its spans join, and `-00` is a caller-controlled off switch
  for that work's spans (logs, audit and metrics are unaffected). See the
  [threat model](../development/threat-model.md), surface 7.
- **No span is exported without a collector configured**, header or not. The caller's `traceparent` and
  `tracestate` then go on to the gateway as they came (2.6.2).
- **A tool's arguments and result** go on its `execute_tool` span only with
  `AGNOSAI_OTEL_CAPTURE_TOOL_CONTENT=1`, as either can hold what the tool was pointed at. Each is
  filtered by `AGNOSAI_OUTPUT_REDACT` when that is on, and cut at 4 KiB.
- ⚠ **Crew names become span names** (`invoke_workflow {crew name}`, and the
  `gen_ai.workflow.name` attribute). The convention requires that name to be
  low-cardinality, so a client that puts run-specific text in every crew's name
  inflates span-name cardinality in its backend.

### Log lines

agnosai writes one JSON object a line to stderr, with a collector configured or without (2.6.2: through 2.6.1 a
collector turned the lines to plain text).

```json
{"timestamp":"2026-12-18T21:48:45.878787Z","level":"WARN",
 "fields":{"message":"hoosh transport error: CONNECT","url":"http://127.0.0.1:8088"},
 "target":"agnosai::llm::hoosh",
 "trace_id":"4bf92f3577b34da6a3ce929d0e0e4736","span_id":"d6db2e8a2c4155fa","trace_flags":"01"}
```

`target` is the module the line came from. `trace_id`, `span_id` and `trace_flags` name the span it was written in, as
OpenTelemetry's log-correlation convention spells them, and are absent from a line in no span. Lines from a request, its
crew, its tasks, their chat calls and tools, and a sandbox have them. Lines from start-up, the rate limiter,
authentication, the event bus and the stores do not. With no collector the ids are the caller's, when it sent a
`traceparent`. `RUST_LOG` sets the level: `debug`, or `agnosai=debug`.

---

## Health Probes

### GET /health

Liveness check. Always returns 200 if the server process is running.

**Response:**

```json
{
  "status": "ok"
}
```

### GET /ready

Readiness check. Returns 200 when the server is fully initialized and ready to accept requests.
`version` is the build's `VERSION` (`AGNOSAI_VERSION`).

**Response:**

```json
{
  "status": "ready",
  "version": "2.1.6"
}
```

---

## Crews

### POST /api/v1/crews

Create and execute a crew. The server assembles the crew from the provided agents and tasks, runs it according to the specified process mode, and returns the results synchronously.

**Request body:**

```json
{
  "name": "security-audit",
  "agents": [
    {
      "agent_key": "security-analyst",
      "name": "Security Analyst",
      "role": "security analyst",
      "goal": "Identify vulnerabilities in the codebase",
      "domain": "security",
      "tools": ["security_audit"],
      "complexity": "high"
    },
    {
      "agent_key": "reporter",
      "name": "Report Writer",
      "role": "technical writer",
      "goal": "Produce clear security reports"
    }
  ],
  "tasks": [
    {
      "description": "Scan all dependencies for known CVEs",
      "expected_output": "List of vulnerabilities with severity ratings",
      "priority": "high",
      "required_tools": ["security_audit"],
      "domain": "security"
    },
    {
      "description": "Generate executive summary of findings",
      "expected_output": "One-page security report",
      "priority": "normal",
      "dependencies": [0]
    }
  ],
  "process": "dag"
}
```

**Request fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | yes | Crew name |
| `agents` | array | yes | Agent definitions (see Agent Definition below) |
| `tasks` | array | yes | Task specifications |
| `process` | string | no | Execution mode: `"sequential"` (default), `"parallel"`, `"dag"`, or `"hierarchical"`. Any other is a 422 (2.8.4, [ADR 045](../adr/045-a-crew-request-is-run-as-it-reads-or-refused.md)): through 2.8.3 it ran as `sequential` |
| `max_concurrency` | int | no | How many of a `parallel` crew's tasks run at once, 1 to 64. Default 4. On any other crew it is a 400 |
| `manager` | string | for `hierarchical` | The `agent_key` of the agent that manages a hierarchical crew, one of `agents` (2.4.3, [ADR 035](../adr/035-a-manager-assigns-its-workers-and-writes-the-crews-answer.md)). Without it a hierarchical request is a 400 (`a hierarchical crew must name its manager`), as is one naming an agent it does not hold (`manager names no agent in agents`) and a `manager` on any other crew (`manager is only for a hierarchical crew`) |
| `budget` | object | no | `{"max_tokens": N, "max_cost_usd": X}`, either key optional: the most of the model the crew may use across its tasks. It only tightens what the server gives every crew. A crew that reaches it stops, `failed` with `reason: budget_exceeded` (2.4.1) |

**Task fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `description` | string | yes | What the task should accomplish. 1 to 10,000 bytes |
| `expected_output` | string | no | Description of the expected result. At most 10,000 bytes |
| `priority` | string | no | `"background"`, `"low"`, `"normal"` (default), `"high"`, or `"critical"` |
| `dependencies` | array of int | no | Indices into the tasks array indicating which tasks must complete first. Since 2.4.2 a task in a `dag` or `sequential` crew is handed each one's answer, as data, in its request ([ADR 034](../adr/034-a-dependent-task-is-handed-its-dependencies-answers.md)). ⚠ **The mode has to keep it** (2.8.4): `dag` keeps any, `sequential` and `hierarchical` one on a task listed before it, and `parallel` none. Any other is a 400 |
| `risk` | string | no | `"low"` (default), `"medium"` or `"high"`. A `high` task's answer waits for a reviewer on `/api/v1/approvals` (2.4.0; the Rust line had no such field) |
| `budget` | object | no | The task's own, in the crew's shape. Reaching it fails this task, and its crew runs on (2.4.1) |
| `required_tools` | array of string | no | Hint: the tools its agent should hold. At most 64, each 1 to 256 bytes |
| `complexity` | string | no | Hint: the level its agent should be, `"low"`, `"medium"` or `"high"`. A task without counts as `"medium"` |
| `domain` | string | no | Hint: the domain its agent should be in, compared in any case. 1 to 10,000 bytes |
| `gpu_required` | bool | no | Hint: whether its agent should have a GPU |
| `personality_trait` | string | no | Hint: the trait its agent should be high in, in any case: `formality`, `humor`, `verbosity`, `directness`, `warmth`, `empathy`, `patience`, `confidence`, `creativity`, `risk_tolerance`, `curiosity`, `skepticism`, `autonomy`, `pedagogy` or `precision` |
| `personality_group` | string | no | Hint: the traits its agent should be high in, on average: `social`, `cognitive`, `behavioral` or `professional`. A `personality_trait` wins over it |

**The six hints say which agent a task should go to** (2.8.0,
[ADR 044](../adr/044-a-tasks-hints-rank-its-agents-and-the-model-is-not-shown-them.md)). They are weighed as
[*Agent Scoring and Assignment*](crew-patterns.md#agent-scoring-and-assignment) says, and a tie goes to the agent earlier in
`agents`. ⚠ **They rank the agents and refuse none**: a task whose `required_tools` no agent holds still runs, on the agent
that fits best otherwise. To keep a task from an agent, leave that agent out of the crew. The model is not shown them. Null is
the same as leaving one out, and any value not described above is a 422 that runs nothing.

**Agent definition fields:**

| Field | Type | Required | Default |
|-------|------|----------|---------|
| `agent_key` | string | yes | -- Not empty. No two agents of a crew have the same one, compared exactly: a crew names its manager by it |
| `name` | string | yes | -- Not empty |
| `role` | string | yes | -- Not empty |
| `goal` | string | yes | -- |
| `backstory` | string | no | null |
| `domain` | string | no | null. Not empty |
| `tools` | array of string | no | []. At most 64, each 1 to 256 bytes: the registered tools this agent may call, and no others. ⚠ A name the server does not hold fails the task, naming the tool. That includes the names in `GET /api/v1/presets`, which are a vocabulary for a consumer to resolve |
| `complexity` | string | no | "medium". `low`, `medium` or `high`, in any case. `simple` and `complex` are other words for the first and the last |
| `llm_model` | string | no | null. Not empty: the tier `complexity` calls for, when there is none, from hoosh's catalog (see *Model selection*). An id as hoosh lists it, sent exactly as listed. There are no tier aliases: `"capable"` is sent as the word |
| `gpu_required` | bool | no | false |
| `gpu_preferred` | bool | no | false |
| `gpu_memory_min_mb` | int | no | null. 0 or more |
| `hardware` | object | no | null. What the agent needs of a node: `accelerators` (an array of `cpu`, `cuda`, `rocm`, `metal`, `vulkan` and `tpu`), `min_memory_mb`, `min_device_count` and `min_cpu_cores` (0 or more), and `required_family` (`cpu`, `gpu`, `npu`, `tpu` or `ai_asic`). Kept with the agent and answered; the crew does not read it |
| `personality` | object | no | null. `name` (string, required), `description` (string) and `traits` (object, required): a map of trait to level, where a trait left out is `Balanced` (2.7.0, [ADR 043](../adr/043-an-agents-personality-is-bhavas-copied-and-capped.md)). It shapes the agent's system prompt and temperature |

The traits are `Formality`, `Humor`, `Verbosity`, `Directness`, `Warmth`, `Empathy`, `Patience`, `Confidence`,
`Creativity`, `RiskTolerance`, `Curiosity`, `Skepticism`, `Autonomy`, `Pedagogy` and `Precision`. The levels are `Lowest`,
`Low`, `Balanced`, `High` and `Highest`. Both are spelled exactly so. ⚠ **Anything else refuses the request, 422**, where
2.6.2 and before accepted any `personality` and ignored it.

**An agent is taken whole or refused** (2.8.3). A member of the wrong type, one that is not in the table, a level there is not and an
empty name are a **422**. A string of more than 10,000 bytes, more than 64 tools, a tool's name of more than 256 bytes and an
`agent_key` another agent of the crew has are a **400**. The `error` names the agent and the member, as
[above](#post-apiv1crews). Null is the same as leaving a member out, so a definition can be posted back as it was answered. Through
2.8.2 a wrong type or an unknown member was dropped and the crew ran without it, and an unknown `complexity` was read as `medium`.

**Response (200 OK):**

```json
{
  "crew_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "completed",
  "results": [
    {
      "task_id": "f0e1d2c3-b4a5-6789-0fed-cba987654321",
      "output": "Scan all dependencies for known CVEs",
      "status": "completed",
      "agent": "scanner"
    },
    {
      "task_id": "11223344-5566-7788-99aa-bbccddeeff00",
      "output": "Generate executive summary of findings",
      "status": "completed",
      "agent": "reporter"
    }
  ]
}
```

**`agent` is the `agent_key` of the agent that had the task** (2.8.5), however the task ended: answered, refused by the gateway,
stopped by its tools, rejected by a reviewer, over its budget or cancelled. It is who `task_started` named. With it a caller that
gave a task [hints](#post-apiv1crews) sees who they picked. A task that never started has no result, and one no agent had, as an
A2A task's is, has no `agent`.

**A refused request runs nothing, and its `error` says why** (2.8.2):

```json
{
  "error": "task 3: risk is not low, medium or high"
}
```

| Status | When | For example |
|---|---|---|
| **400** | The body is not JSON | `malformed JSON body` |
| **422** | A member is missing, unknown, or not the kind of value it has to be | `name is missing`, `agent 0: personality has no trait "Warmht"`, `task 0: unknown member "require_tools"`, `task 3: dependencies[1] is not a whole number of 0 or more` |
| **400** | Every member is what it has to be, and the crew cannot be run: too many, too long, or they do not fit together | `at least one task is required`, `task 1: self-dependency`, `manager names no agent in agents`, `task 0: dependency 2 runs after it in a sequential crew: list it first, or use dag` |

It is the first thing wrong, in this order: a member the crew does not have, then `name`, `agents`, `tasks` and the rest. Agents and
tasks are counted from 0, as `dependencies` are. The wrong value is not repeated. A name that does not exist is, cut to 64
bytes. ⚠ Read the status and show the `error` to a person: its words can change in any release. Through 2.8.1 every 422 said
`body is not a valid crew run request`.

A **500** has the same shape, for a crew that could not be run at all.

### GET /api/v1/crews/:id

Retrieve a crew's state from the orchestrator's registry: its `crew_id`, `status`, `results`, and
its `profile` once it has finished.

`status` moves `pending` → `running` → `completed` | `failed` | `cancelled`, and between `running` and
`awaiting_approval` while any of its tasks waits on a reviewer (2.4.0, [ADR 032](../adr/032-the-crew-lifecycle-is-one-state-machine.md)).
A crew is `pending` from the moment it is registered, `running` once it is handed to its runner, and holds its terminal
status when it finishes. A cancel marks it `cancelled` at once and stands even if it lands before the crew starts; a
cancel of a crew that has already finished answers **409** and changes nothing (2.1.6), which since 2.7.2 includes one whose
last event is out and whose state is not stored yet. A cancel that was answered 200 is how the crew ends, even if it ran out
of time meanwhile (2.7.2). A timed-out crew is `failed`
with no results and no profile. A `dag` crew whose failed task stranded the tasks that depend on it ends `failed` with
the results it has (2.1.6). ([ADR 022](../adr/022-crew-events-and-status-say-what-happened.md))

**`reason`** says why a crew that did not complete ended, and is left out when it did: `task_failed`, `timeout`,
`cancelled`, `invalid_dag` (its tasks form a cycle, or depend on one the spec does not hold), `not_started` (a
submitted crew whose thread would not start), `budget_exceeded` (its budget, or its tenant's, ran out, 2.4.1) or
`invalid_manager` (a hierarchical crew whose manager names no agent of its own, 2.4.3).
`POST /api/v1/crews` and this route both carry it (2.4.0).

**A crew waits for a turn** (2.4.1): the server runs `max_concurrent_tasks` crews at once (10 by default), and the rest
read `pending` until one ends, in the order they came. ⚠ A waiting `POST /api/v1/crews` holds its connection, and a
pool worker. **A budget is checked before every model call**, and a call it refuses fails its task with the breach as
the task's output: `crew token budget exceeded: 4300 used, 4290 limit` ([ADR 033](../adr/033-budgets-caps-and-crew-concurrency-are-enforced.md)).

**No edge runs backwards since 2.4.0.** Through 2.3.8 a DAG crew that could not run went `running` → `pending` and
stayed there; it now ends `failed` with `reason: invalid_dag` and sends `crew_completed`. `POST /api/v1/crews` cannot
produce one: its `dependencies` are task indices, range-checked and cycle-checked, so such a request gets a 400 before
the crew is registered. An embedding caller that builds its own spec can.

**A task whose risk is `high` waits for a reviewer** (2.4.0). Its answer is held, the task reads `awaiting_approval`,
and `GET /api/v1/approvals` lists it until `POST /api/v1/approvals` decides, the gate's five minutes pass, or the crew
is cancelled or runs out of time. Approved, the answer stands. Anything else rejects: the task fails, and its output is
`output withheld: approval rejected (<reason>)`. A `medium` task waits too when the orchestrator is told so. The task's
result `metadata` gains `approval` (`approved` or `rejected`) and `approval_reason`. ⚠ A `POST /api/v1/crews` holding
such a task holds its connection, and a pool worker, while it waits.

A task whose agent called tools adds `metadata.tool_calls`, and an entry in this response's `results`
gains the same list as `tool_calls`, one entry per call in the order the model made them: `id`, `tool`, `arguments`, `effect` (`committed`, `none` or `unknown`), `success`, and
`result` or `error`, with `flagged`, `held_back` or `asked_for` when they apply ([ADR 029](../adr/029-the-tool-loop.md)).
`metadata.tool_calls_dropped` counts calls past the limit of a turn, when there were any.

**`metadata.outside_text` says whether the task had read text from outside** (2.9.0,
[ADR 048](../adr/048-ask-before-a-tool-changes-something-once-outside-text-was-read.md)): a page, a file, another
system's answer, or the answer of a task that had. It is on every task with tools, and on any other when it is `true`. A
call that changes something and came after such text has `after_outside_text: true` in `metadata.tool_calls`, and in the
audit chain. With `AGNOSAI_ASK_AFTER_OUTSIDE_TEXT=true` (or `1`, `yes`, `on`; off when unset) such a call **waits for a
reviewer first**, under an `approval_id` of its own. Refused, or unanswered for five minutes, the call does not run, the
model is told, and the task goes on. A crew cancelled or out of time meanwhile runs neither it nor the turn's other calls.
⚠ With `AGNOSAI_OUTPUT_REDACT=true` the question shows a mail address or a key in a call's arguments as `[REDACTED]` and says
that something is hidden, and an approved call runs with what is.

**To decide**, send `POST /api/v1/approvals` the `approval_id` of the `approval_requested` event, or of the crew's snapshot:

```json
{"approval_id": "0f8e…", "decision": "approved"}
```

`decision` is `approved` or `rejected`. A `task_id` in place of the `approval_id` decides that task's answer, as before
2.9.0; give one of the two. The answer is 200 either way, and its `delivered` says whether anything was waiting.

**A hierarchical crew** (2.4.3, [ADR 035](../adr/035-a-manager-assigns-its-workers-and-writes-the-crews-answer.md))
assigns each task to the best of its workers, every agent but its `manager`, and runs them in order, each handed the
answers of the dependencies listed before it. Each worker's entry in `results` carries its own key as `agent` and, as
`assigned_by`, the manager's, and `withheld_tools`, the tools its definition names that its manager does not hold, which it was not offered.
Then the manager writes the crew's answer from every worker's, offered no tool: **its entry is the last**, with
`"role": "manager"`, so a crew of three tasks returns four results, and `crew_started`'s `task_count` says 4. A crew
whose worker failed, or that was stopped, has no manager's answer and does not complete.

An LLM-answered task's result `metadata` carries `model`, `tokens`, `task_duration_ms`, `provider`
(the gateway's `usage.provider`), `cost_micro_usd` (when the gateway reports a cost), `finish_reason` (why the model
stopped, when the gateway says: `length` is an answer that was cut), and `cache`, `"hit"` or `"semantic"`, when the
answer came out of hoosh's cache, which costs 0 (2.9.0). ⚠ An answer with no text that stopped for `length` or
`content_filter` fails its task (2.9.0): through 2.8.7 it completed with an empty `output`. Every result's carries `agent`, the key of the
agent that had the task (2.8.5; through 2.8.4 only one the model answered did). The profile's `agent_cost_usd` is
broken down by it, and an agent whose tasks cost nothing is not in it.

**Response (200 OK):**

```json
{
  "crew_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "running",
  "results": []
}
```

**Response (404):** the id is not registered. Once 1,000 finished crews are held, a submit evicts
the ones that ended longest ago, down to 900 ([ADR 026](../adr/026-the-crew-registry-keeps-what-has-not-been-read.md)),
so a crew stays readable until 900 others have ended after it. A malformed id is **422**.

```json
{
  "error": "crew not found"
}
```

### Crew events — GET /api/v1/crews/:id/stream

A Server-Sent Events stream of one crew's progress. Each frame is `id: <seq>`, `event: <type>` and
`data: <json>`, where the JSON is `{"crew_id", "event_type", "seq", "data"}`. Every event carries the
crew's own id ([ADR 032](../adr/032-the-crew-lifecycle-is-one-state-machine.md)).

**`seq` numbers the events the crew's sender delivered**, from 1, in the one order every subscriber sees, whatever
thread sent each. A subscriber attached for the whole run sees 1, 2, 3 … with no gap, so a gap is an event its buffer
dropped. An event nobody was subscribed to receive takes no number, so one that attaches mid-run starts where the count
had reached. The stream's own `connected` and `error` frames have no `seq` and no `id:`. Nothing is replayed from a
`Last-Event-ID`.

| `event_type` | When | `data` |
|---|---|---|
| `crew_started` | the run begins | `name`, `task_count`, and `resumed: true` for a crew resumed from its log (2.5.0) |
| `task_started` | the task is dispatched — for a parallel or DAG crew, when its batch starts | `task_id`, `description`, `agent` (key or null) |
| `tool_call_started` | a tool call is about to run | `task_id`, `call_id`, `tool` |
| `tool_call_completed` | a tool call's result is delivered | `task_id`, `call_id`, `tool`, `status` (`ok`, `error`, `refused`), `asked` for a tool the agent does not hold |
| `token` | an LLM-answered task succeeds — one per task, in every process mode | `task_id`, `token` (the whole output), `complete: true` |
| `approval_requested` | the task's answer waits for a reviewer, or, with `resume: true`, a resumed task waits to run again over calls whose effect may stand (2.5.0), or, with `tool_calls`, calls it wants to make do (2.9.0) | `task_id`, `approval_id`, `output`, `risk`, `agent`, `resume`, `tool_calls` (`[{id, tool, arguments}]`) |
| `approval_decided` | the wait ends, for the answer or for the calls its `approval_id` was given to | `task_id`, `approval_id`, `decision` (`approved`, `rejected`), `reason` (`reviewer`, `timeout`, `cancelled`, `deadline`, `capacity`, `no_gate`) |
| `task_completed` | the task finishes | `task_id`, `status` |
| `crew_completed` | the run ends — the last event, on every exit | `status`, `reason` (unless `completed`), `task_count`, `wall_ms` |

- Every event is a legal move of the lifecycle ADR 032 writes down, and `tests/orch_lifecycle.tcyr` checks every
  stream it runs against it. A task's `token`, tool calls and approval events come between its `task_started` and
  its `task_completed`. A refused tool call never ran, so it has `tool_call_completed` only.
- For a parallel or DAG crew, events of different tasks interleave (`s0 s1 c1 c0 s2 …`): do not assume every
  `task_started` precedes every `task_completed`.
- **`task_completed` arrives in completion order** (2.4.0): a task that finishes early is reported before a slower one
  dispatched before it. Since 2.4.1 a parallel crew is a sliding window, not batches: a task starts as soon as a slot
  frees, so a `task_started` can come between two `task_completed`. Every task of a DAG wave is reported before the
  next wave starts. The crew's `results` stay in dispatch order.
- A task stopped before dispatch, by a cancel, the deadline or its crew's budget, gets neither `task_started` nor
  `task_completed`.
- `crew_completed`'s `status` and `reason` match the state `GET /api/v1/crews/:id` stores: a timed-out crew says
  `failed`, `reason: timeout`, with `task_count: 0`. A crew that cannot run sends `crew_started` and `crew_completed`
  (`failed`, `invalid_dag`) and nothing between.
- The stream opens with a `connected` frame. A subscriber whose 256-event buffer overflows gets an `error` frame
  (`stream lagged, N events dropped`) and the stream closes. Events sent before a client subscribed are not replayed.
  The runner checks for a subscriber per task (sequential) and per batch (parallel, DAG), so a client that subscribes
  mid-run is told about the tasks after it (2.4.0; through 2.3.8 it heard nothing until `crew_completed`).
- A crew with a log (2.5.0, `AGNOSAI_STATE_DIR`) numbers every event, as its log receives each one, so `seq` counts
  from the crew's start whoever is watching; a resumed crew's go on from its log's last.

### Crew snapshot — GET /api/v1/crews/:id/snapshot

Where a crew is, read in one step with its events (2.5.0,
[ADR 036](../adr/036-a-crew-keeps-a-log-and-resumes-from-it.md)). A client whose stream fell behind, or that
reconnected, reads this, takes each task's status as it says, and then takes the events after `seq`: no event at or
before `seq` is missing from it, and none after is in it.

```json
{
  "crew_id": "6ba7b810-9dad-11d1-80b4-00c04fd430c8",
  "status": "awaiting_approval",
  "seq": 7,
  "tasks": [
    {"task_id": "…", "status": "completed", "agent": "scanner"},
    {"task_id": "…", "status": "awaiting_approval", "agent": "reporter", "approval_id": "…"},
    {"task_id": "…", "status": "pending"}
  ]
}
```

`status` is the crew's: `pending` before `crew_started`, `running`, `awaiting_approval` while a task waits on a
reviewer, then its end with `crew_completed`. A task that waits has the `approval_id` it is decided under (2.9.0). A task has an `agent`, its agent's key, once it has started (2.8.5). The tasks are the crew's in order, then a hierarchical crew's manager
task once it has one. A crew put back from its log after a restart has no events in this process and reads its state,
at `seq` 0. 404 for a crew the registry does not hold, 422 for an id that is not a UUID.

---

## Agent Definitions

### GET /api/v1/agents/definitions

List all registered agent definitions.

**Response (200 OK):**

```json
[]
```

They are kept in memory, and go when the server stops.

### POST /api/v1/agents/definitions

Register a new agent definition.

**Request body:**

```json
{
  "agent_key": "data-engineer",
  "name": "Data Engineer",
  "role": "data engineer",
  "goal": "Build reliable data pipelines",
  "domain": "data-engineering",
  "tools": ["json_transform"],
  "complexity": "high",
  "personality": {"name": "careful", "traits": {"Precision": "Highest"}}
}
```

**Response (201 Created):**

Returns the accepted definition as JSON (echo), its personality with all fifteen traits.

A body that is not one is a **422**, whose `error` says why, in the words a crew's agent is refused with: `goal is missing`,
`personality.traits.Warmth is not Lowest, Low, Balanced, High or Highest` (2.8.2). One that is not JSON is a 400, and so is one
over a limit: `goal is longer than 10000 bytes` (2.8.3). What a definition is held to is the table under
[*Agent definition fields*](#post-apiv1crews).

---

## Tools

### GET /api/v1/tools

List all registered tools with their schemas.

**Response (200 OK):**

```json
[
  {
    "name": "echo",
    "description": "Echoes the input back (for testing)",
    "parameters": [
      {
        "name": "input",
        "description": "The text to echo",
        "param_type": "string",
        "required": true
      }
    ]
  },
  {
    "name": "json_transform",
    "description": "Extract fields from a JSON object",
    "parameters": [
      {
        "name": "data",
        "description": "JSON object to transform",
        "param_type": "object",
        "required": true
      },
      {
        "name": "fields",
        "description": "List of field paths to extract",
        "param_type": "array",
        "required": true
      }
    ]
  }
]
```

---

## Presets

### GET /api/v1/presets

List the built-in crew presets: three examples of the format compiled from `src/presets/`,
`security-lean`, `security-standard` and `security-large`
([ADR 027](../adr/027-the-built-in-presets-are-an-example-library.md)), each with its agents
rendered as an agent definition is.

**Response (200 OK):**

```json
[
  {"name": "security-lean", "description": "…", "domain": "security", "size": "lean",
   "version": "…", "agents": [{"agent_key": "…", "name": "…", "role": "…", "goal": "…"}]}
]
```

(Until the 2.1.7 docs sweep this page said the endpoint returned `[]` and was "on the
roadmap"; it has served the library since the preset port.)

---

## Running the Server

```bash
cyrius build src/main.cyr build/agnosai
./build/agnosai
```

The server binds to `0.0.0.0:8080` by default. Use `PORT` or `AGNOSAI_PORT` to change the port.

### Stopping — SIGTERM and SIGINT

A SIGTERM or SIGINT stops the server accepting, and then it **drains** (2.6.1,
[ADR 041](../adr/041-a-stream-ends-when-its-client-or-the-server-does.md)): every request in flight is answered,
for `AGNOSAI_SHUTDOWN_GRACE_SECS` at most (25 by default, so a Kubernetes pod's default 30-second grace period sees
it finish), and every open stream ends whole within 50 ms, for its client to reconnect to a server that is not
stopping. An A2A callback on its way counts as a request does (2.9.0). A second signal stops the wait. The log says how
many were still in flight if the grace ran out.
`AGNOSAI_SHUTDOWN_GRACE_SECS=0` waits for nothing.

A crew running on its own, one `returnImmediately` or the `delegate` tool started, is not a request and is not
waited for: it resumes at the next start when `AGNOSAI_STATE_DIR` keeps its log.

A stream also ends when its client hangs up, within one 50 ms poll, which frees the worker it held. The crew goes on.

### Durable crews — `AGNOSAI_STATE_DIR`

With `AGNOSAI_STATE_DIR` set, every crew keeps a log there, `<crew_id>.log`, one JSON line a record: its spec, every
event it sends, each tool call before it runs, and each finished task's result
([ADR 036](../adr/036-a-crew-keeps-a-log-and-resumes-from-it.md)). A start reads them back before the server listens:

- a crew whose log ended answers `GET /api/v1/crews/{id}` as it ended;
- a crew whose log did not, because the last process stopped mid-run, is **resumed**: what it finished stands and is
  not run again, an answer that waited on a reviewer is asked about again, and the rest runs, its events numbered on
  from its log's last;
- **a task whose earlier attempt made a tool call that may have taken effect waits for a reviewer** before it runs
  again (`approval_requested` with `resume: true`, decided through `POST /api/v1/approvals`): approved, it runs; rejected,
  timed out after five minutes, or with no gate, it fails as `not resumed: …`, and its result's `uncertain_calls`
  names each call.

A log is written `0600`, as it holds answers and tool arguments, and is removed when its crew leaves the registry.
Unset or empty, crews keep no log and a restart loses them, as through 2.4.3. A server claims its directory as it
starts, a lock on `<dir>/.owner`, so a second on the same directory refuses to start rather than resume the first's
live crews.

## MCP — `POST /mcp`

One endpoint, two revisions, chosen per request ([ADR 039](../adr/039-mcp-serves-both-eras-on-one-endpoint.md)):

- **2026-07-28**, when `MCP-Protocol-Version: 2026-07-28` is sent. Every request carries `_meta` with
  `io.modelcontextprotocol/protocolVersion` and `io.modelcontextprotocol/clientCapabilities`, and the headers
  `Mcp-Method` and, for `tools/call`, `prompts/get` and `resources/read`, `Mcp-Name`, which must say what the body
  says. `server/discover` answers what the endpoint speaks and can do; there is no `initialize`. A header that is
  missing or disagrees is 400 with `-32020`, an unsupported revision 400 with `-32022` and the supported ones in
  `data.supported`, an unknown method 404, and a notification 202.

  ```bash
  curl -s localhost:8080/mcp -H 'Content-Type: application/json' \
    -H 'MCP-Protocol-Version: 2026-07-28' -H 'Mcp-Method: tools/call' -H 'Mcp-Name: echo' \
    -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"echo","arguments":{"message":"hi"},
        "_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28",
                 "io.modelcontextprotocol/clientCapabilities":{}}}}'
  ```

- **2025-03-26**, for a request with no version header or one naming it: `initialize`, then the same methods, every
  answer HTTP 200, as through 2.5.x.

**A browser's request is checked for its `Origin`** in both revisions (2.6.1), against DNS rebinding: a request with no
`Origin`, which is every client but a browser, or from a loopback origin (`localhost`, `127.0.0.1`, `[::1]`, any port),
or from one listed, is served; any other is **403** with a JSON-RPC error, code `-32000`, with no `id`.

| Variable | Meaning |
|---|---|
| `AGNOSAI_MCP_ALLOWED_ORIGINS` | Comma-separated origins, `https://app.example.com[:port]`, a browser may call `/mcp` from. `AGNOSAI_PUBLIC_URL`'s own origin is always one. `*` turns the check off |

## A2A 1.0 — the Agent Card and `POST /a2a`

`GET /.well-known/agent-card.json` answers the Agent Card, and `POST /a2a` the JSON-RPC binding at 1.0, whose tasks
are crews ([ADR 040](../adr/040-a2a-v1-tasks-are-crews.md)). Every request sends `A2A-Version: 1.0`; without it the
request is 0.3's and refused with `VersionNotSupportedError` (`-32009`). Every answer is HTTP 200, an error in band.

| Method | What it does |
|---|---|
| `SendMessage` | Starts a crew for the message's text and data parts, waits for it unless `returnImmediately`, and answers `{"task": Task}` |
| `GetTask` | The task, with `historyLength` messages of its history |
| `ListTasks` | The tasks this endpoint started, by id, filtered by `contextId` and `status`, `pageSize` at a time |
| `CancelTask` | Cancels it; a task that has ended is `TaskNotCancelableError` |
| `SendStreamingMessage`, `SubscribeToTask` | An SSE stream: the task, its status updates, its artifacts, and its end |

Push notifications and the extended card are not supported, and the card says so. A task lives as long as its crew is
in the registry.

```bash
curl -s localhost:8080/a2a -H 'Content-Type: application/json' -H 'A2A-Version: 1.0' \
  -d '{"jsonrpc":"2.0","id":1,"method":"SendMessage","params":{"message":{"messageId":"m-1",
      "role":"ROLE_USER","parts":[{"text":"review the release notes"}]}}}'
```

| Variable | |
|---|---|
| `AGNOSAI_PUBLIC_URL` | The URL clients reach the server at, `https://host[:port]`, which the card names `/a2a` under. Unset, the card names each request's `Host`, over `http` |
| `AGNOSAI_A2A_SIGNING_KEY` | A PEM private key, P-256 (ES256) or RSA (RS256), that signs the card once at start-up. Needs `AGNOSAI_PUBLIC_URL` |
| `AGNOSAI_A2A_SIGNING_KID` | The key's id in each signature's header; `agnosai` unset |
| `AGNOSAI_A2A_JKU` | Where the key's public half is published, a JWKS URL, named in the header when set |

`POST /api/v1/a2a/receive`, the Rust line's delegation shape, is unchanged. ⚠ Its `size` and `preset` are read and do nothing, whatever
they say: they stay accepted for a sender that writes them.

## Content Type

All endpoints accept and return `application/json`.
