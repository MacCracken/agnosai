# 044 — A task's hints rank its agents, and the model is not shown them

**Status**: Accepted — shipped in 2.8.0
**Date**: 2026-12-19

## Context

agnosai gives each task to the agent that scores best on five factors. What a task wants of each was read from its
**context**, a map only a library caller could fill: a task in `POST /api/v1/crews` has no `context`, as the Rust line's had
none. So a crew posted over HTTP was picked for by its agents alone. For most rosters that is the first agent whose
complexity is `medium`, for every task.

A task's context is also the start of its prompt. `_agnosai_crew_build_request` renders the whole map as a turn of its own,
with a reply the model is said to have given, and the rendered request is the key hoosh caches answers under. So a hint put
there costs two turns of tokens, tells the model about a choice already made, and gives the same task to the same agent a new
cache key. [ADR 022](022-crew-events-and-status-say-what-happened.md) kept a crew's id out of the context for the same reason.
agnostic forwards its own four hints through the context, and records that keeping them out of the prompt "would need an
engine change" (its ADR 0017).

The scorer is also lenient, which is right for a map that may hold anything and wrong for a request. A `required_tools` with
a number in it is read as no requirement, so every agent gets full marks. An unknown complexity is `medium`. A trait bhava
does not have is ignored. None of it shows in the answer.

## Decision

**A task has hints, apart from its context. The scorer reads them, and nothing puts them in a prompt.**

- **On the wire they are six optional members of the task**, by the names the scorer already read: `required_tools`,
  `complexity`, `domain`, `gpu_required`, `personality_trait` and `personality_group`. Not a free `context`: a misspelt key
  in one would be taken in silence, and it would let a caller put anything in the prompt by a second door.
- **Each is checked at the route, and a wrong one refuses the request, 422**, before anything runs. `required_tools` is at most
  64 names of 1 to 256 bytes. `complexity` is `low`, `medium` or `high`, spelled so. `domain` is 1 to 10,000 bytes.
  `gpu_required` is a bool. A trait or a group is one the scorer finds, so in any case, and the route asks the scorer's own
  lookup, so the two cannot come to disagree. A null is an absent hint. The limits are 422 too, where a description that is too
  long is a 400: a hint is refused in one place, for any reason.
- **They rank, and do not gate.** A tool no agent holds costs every agent the same, and the task still runs.
- **In the library it is `agnosai_task_with_hint`**, which keeps what it is given. (Since 2.8.6 the route's check is
  `agnosai_task_hint_check`, for a library caller too, and the trait and group lookups are the scorer's and the check's in one
  place, `src/task_hint.cyr`.) A context value under one of the six names is scored as it was and is
  still shown to the model, so no consumer's prompt changes. With both, the hint is scored.
- **A task's JSON has `hints` when it has some**, and then only. A crew's log is made of it, so a crew that resumes picks the
  agents it would have. Hints there that are not an object refuse the task, as a malformed budget does.

## Consequences

- **A crew posted with no hints behaves as it did**: same picks, same prompts, byte for byte. A crew with them sends the prompts
  it would have sent without, to agents it might not have.
- The public request is wider by six members. They are the scorer's names and agnostic's.
- **`POST`'s answer still does not say which agent ran a task.** (It does since 2.8.5, as `agent` on each result, however the
  task ended.) `GET /api/v1/crews/{id}` does in `metadata.agent`, for a task the
  model answered, and the crew's events and log do for every task (`task_started`). A hierarchical crew's answer says who
  assigned a task, not who took it.
- agnostic can forward its hints with `agnosai_task_with_hint` once it re-pins. Its prompts then lose the context turn, and
  its wire does not change.
- A hint cannot carry something meant for the model as well. That belongs in the description.
- Selection is still a pure function of the roster and the task, so an explanation is still recomputed exactly.
- An agent delegated to, and an A2A task, have nothing to choose between and take no hints.
