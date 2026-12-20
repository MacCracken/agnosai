# 045 — A crew request is run as it reads, or refused

**Status**: Accepted — shipped in 2.8.4
**Date**: 2026-12-20

## Context

`POST /api/v1/crews` came from the Rust line, and much of what it made of a request was a default nobody was told of. Tried against a
2.8.0 server, each of these answered 200 as a crew that went well does:

- **`process`** was matched with a catch-all: `"paralel"`, `"DAG"` and `""` ran the crew as `sequential`.
- **`max_concurrency`** was clamped, so 0 ran as 1 and 1,000 as 64, and on a crew that is not `parallel` it did nothing.
- **A dependency could be kept or not.** A `sequential` crew, and a `hierarchical` one's workers, run their tasks as they are listed
  ([ADR 035](035-a-manager-assigns-its-workers-and-writes-the-crews-answer.md)), so one that depends on a later task ran before it and
  was told its answer was missing. A `parallel` crew waits for nothing and hands nothing on
  ([ADR 034](034-a-dependent-task-is-handed-its-dependencies-answers.md)).

2.8.2 made a refusal say why, and 2.8.3 stopped an agent being read in part. The port had kept the catch-all on purpose, and said so in
three places, because refusing would differ from the Rust line. But the Rust line is history and not a spec. A caller who misspells a
mode gets another crew than the one asked for, pays for it, and can find out only by reading the order of the events.

## Decision

**A request is run as it reads, or it is refused with what is wrong in it.** Nothing in it is corrected, clamped or passed over.

- **`process` is one of `sequential`, `parallel`, `dag` and `hierarchical`**, spelled so. Anything else is a 422. Absent or null is
  `sequential`, as it was: that is a default, and it is documented.
- **`max_concurrency` is 1 to 64**, else a 422. On a crew that is not `parallel` it is a 400, as `manager` is on one that is not
  `hierarchical`.
- **A dependency the mode does not keep is a 400.** In a `sequential` crew that is one on a later task, and the reason says to list it
  first or to use `dag`. In a `hierarchical` one the same, without the `dag`, which has no manager. In a `parallel` crew it is any
  dependency.
- **A task's `description` is not empty, and its `expected_output` is held to 10,000 bytes**, as the description is.
- **422 is for a value that is not one it can be, 400 for values that are and do not go together, or are too much.** That is the line the
  route already drew.

**The route decides, not the library.** `agnosai_crew_req_from_value` and `agnosai_validate_crew_request` are the request's. A crew built
with `agnosai_crew_with_process` runs as it did: whoever writes the code can read what a mode does, and agnostic maps its own modes.

## Consequences

- **Positive**: a 200 means the crew that was asked for ran. A misspelt mode costs a round trip and not a run.
- **Negative**: a request that ran is refused, if it leaned on what it was misread as. The `error` says what to change. The commonest is
  likely a dependency under the default mode, where naming `dag` is the fix.
- **Negative**: the wire differs from the Rust line's in one more place, and a client written against that line's leniency meets it.
- **Neutral**: the clamp and the last line of the mode's mapping stay, for a record that did not come through the reader.
- **Neutral**: `size` and `preset` on `POST /api/v1/a2a/receive` are still read and used for nothing, `"preset": "nope"` among them. They
  belong to a shape other programs send, and nothing runs differently for them. The reference says so.

## Alternatives considered

- **Correct what is near enough** (`"DAG"` as `dag`). It takes one more guess in place of one fewer, and the next caller's typo is not the
  one that was thought of.
- **Run it and warn in the answer.** The crew has run by then, and been paid for. A warning in a 200 is read by nobody.
- **Keep dependencies in every mode.** A `parallel` crew that waits is a `dag`, which exists.
