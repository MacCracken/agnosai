# 042 — Every request is a span, and a log line names the span it was in

**Status**: Accepted — shipped in 2.6.2. Amends [ADR 023](023-genai-semconv-spans-and-w3c-trace-context.md) and
[ADR 024](024-an-embedding-consumer-records-http-server-spans.md).
**Date**: 2026-12-18

## Context

ADR 023 gave a crew one trace, from its workflow to its chat calls, and left a list. This closes it.

- **Nothing above the crew.** The Rust line put `#[tracing::instrument]` on 20 functions. agnosai exported the four
  GenAI operations, so a request, a sandbox run, the pick of an agent and a cancel had no span. A crew posted with no
  `traceparent` was a trace whose root was the crew.
- **A log line said neither where it came from nor what it belonged to.** Every line's `target` was `agnosai`, where
  the Rust line's was the module's path. No line carried a trace id, so a failed task's log and its trace could be
  joined only by reading the task id off both.
- **And it could not have.** With a collector configured, stderr went to plain text, as the Rust line's did. A span has
  a context only with a collector configured. So no JSON line could ever have had an id to carry.
- **A caller's trace was trusted whole.** Any caller chose the trace agnosai's spans joined, and could turn them off
  with the sampled flag `0` (threat model, surface 7). The operator had no say.

## Decision

**Every request a guarded route answers is a SERVER span, the parent of whatever it starts. Each step of work that the
Rust line traced is a span under the one it happens in. Every log line carries its module's path, and its span's ids
when its code holds them. And the operator decides what a caller's trace context is worth.**

### The spans

| Span | Kind | Under | Attributes beside the conventions' |
|---|---|---|---|
| `{method} {route}`, such as `POST /api/v1/crews` | SERVER | the caller's, or none | `mcp.method.name`, `rpc.method` |
| `select_agent` | INTERNAL | the crew | `agnosai.task.id`, `agnosai.agent.key`, `agnosai.selection.candidates`, `agnosai.selection.score` |
| `sandbox {process, python, oci, wasm}` | INTERNAL | the tool call | `agnosai.sandbox.backend`, `process.exit.code` |
| `cancel_crew` | INTERNAL | the request | `agnosai.crew.id` |
| `delegate_tasks`, `estimate_crew_cost` | INTERNAL | what the caller passes | for a consumer: nothing in agnosai calls either |

Of the Rust line's 20, the three process modes are one span with the crew's, which now says which it was
(`agnosai.crew.process`), and `select_cheapest_model` went in 2.3.1
([ADR 030](030-a-model-comes-from-the-gateways-catalog.md)).

- **A request gets a span once it is routed and authorized, and only on a route a credential guards.** The probes, the
  Agent Card, a 404, a 401 and a 429 get none. Anyone can send those, and the exporter's ring drops its oldest span
  when it is full, so a flood of them would push out the crews'. They are logged and counted as they were.
- **A request's status follows the HTTP conventions.** A 5xx is an ERROR with the status as its `error.type`. Anything
  else is left unset: a 404 is an answer.
- **A pick is one span, where `score_agent` made one for each agent scored.** Ten tasks over ten agents would be a
  hundred spans of a microsecond.
- **A step with no span to be in records none.** `#[instrument]` made a root of each. A trace of one span, for a function
  that takes microseconds, says nothing.
- **A sandbox run is one span, not one for the manager and one for the backend under it.**
- **An MCP or A2A method goes on the span only when it is one the endpoint has.** Otherwise it is the client's text, and
  an attribute a backend groups by must not be whatever was sent.
- **A stream's span ends with the stream.**

### What a span says

- `chat` carries what was asked, `gen_ai.request.max_tokens` and `gen_ai.request.temperature`, and why the model stopped,
  `gen_ai.response.finish_reasons`, a `string[]`.
- `invoke_agent` carries the tokens of every call its task made, retries and tool turns included, and no responding
  model, as there may have been several. A task no model answered carries none, not 0.
- `flags` says whether the parent is in another process. A crew the server starts knows its parent is the request's
  span. A `traceparent` given as text reads as another process's, as a propagator's does.
- **`tracestate` is carried, not read.** Off every header line it came on, onto each span of the trace, and to the
  gateway. A longer one than 512 bytes loses whole members off its right end. One with a byte no header may hold is
  dropped, since it goes into an outbound request.

### The log line

```json
{"timestamp":"…","level":"WARN","fields":{"message":"…"},"target":"agnosai::llm::hoosh",
 "trace_id":"4bf92f3577b34da6a3ce929d0e0e4736","span_id":"d6db2e8a2c4155fa","trace_flags":"01"}
```

- **The ids are top level and spelled as OpenTelemetry's log-correlation convention has them for JSON**, so a backend
  joins them with no mapping. A line in no span has none, not zeros.
- **Every line goes out through `src/log.cyr`.** sakshi's event takes one field and has no place for either, so agnosai's
  own lines go to a sink the telemetry module sets, and to sakshi when there is none. `scripts/check-log-lengths.py`
  fails a module that logs under another's name, or goes round it.
- **stderr is JSON with a collector configured, as without one.** This drops the Rust line's behaviour on purpose:
  turning the collector on broke whatever parsed the lines.
- **The context is passed, never looked up** (ADR 023). Lines from the request, the crew, the task, the chat call, its
  retries, the tool and its sandbox have ids. Lines from code that holds no context have none: the event bus, the
  registry, the stores, the rate limiter, authentication and start-up.

### A caller's trace context

`AGNOSAI_OTEL_INBOUND`, read at boot:

| Value | What a request's `traceparent` does |
|---|---|
| `honour`, the default | The request joins its trace and keeps its sampling decision, as through 2.6.1 |
| `restart` | The request starts a trace of its own, sampled, and links to the caller's span |
| `record` | The request joins its trace, and is recorded whatever it says of sampling |

**A value that is none of these is read as `restart`**, with a warning. An operator sets this to trust callers less, so a
misspelling must not leave the server trusting them. It governs the server. An embedding consumer hands a crew a
context it already chose.

### With telemetry off

**A caller's context passes through.** The chat call sends on the `traceparent` and `tracestate` the crew came with, and
log lines carry its ids. ADR 023 sent nothing, which broke the trace in two at agnosai: the W3C recommendation has a
service that records nothing forward both. A crew with no caller's context costs what it did.

## Consequences

- **Positive**
  - One trace covers the caller, the request, the crew, each pick, task, tool and sandbox, and the gateway.
  - A log line leads to its span, and a trace to its lines.
  - A span's record and its context live in the arena of the work they describe. With telemetry on, each request kept
    both on the heap that is never freed. Now it keeps nothing (`tests/server_serve.tcyr`).
- **Negative**
  - **The telemetry wire changes.** A crew from a request is now the request's child, not the caller's, so a query for
    root `invoke_workflow` spans finds only crews with no request.
  - **stderr changes format** for an operator who had a collector configured.
  - A task is three spans where it was two, so the exporter's ring holds 1,024 where it held 256.
  - The step spans' names and their `agnosai.*` attributes are agnosai's own, as no convention covers them.
- **Neutral**
  - ADR 024 said a third kind of span would be the point to split the record. An HTTP server span is now a plain one
    (`src/telemetry/opspan.cyr`), a name, a kind and up to eight attributes. Its constructor and accessors are unchanged.
  - A consumer that installs its own sakshi hook sees what it saw: agnosai's lines reach it through sakshi while no sink
    is set.

## Alternatives considered

- **A span for every request, refused ones included**, as most HTTP instrumentation does. Rejected for what a flood of
  unauthenticated requests would do to a ring that drops its oldest.
- **Thread-local current span, so that every log line has ids.** Rejected for ADR 023's reasons, which have not changed.
- **A multi-field log call in sakshi.** It would carry the target and the ids as fields, which is not where the
  log-correlation convention puts them, and would wait on a release.
- **`restart` as the default.** Rejected: joining the caller's trace is what the header is for, and agnostic depends on
  it. The server that faces strangers is the one that should set this.
- **Keep text on stderr with a collector configured**, for parity. Rejected: it is the defect, not a feature.
