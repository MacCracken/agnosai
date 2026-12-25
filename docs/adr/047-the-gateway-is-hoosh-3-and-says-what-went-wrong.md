# 047 — The gateway is hoosh 3.0.1 or newer, and agnosai reads what it says

**Status**: Accepted — shipped in 2.9.0
**Date**: 2026-12-24

## Context

agnosai had no lowest version of hoosh. It carried a workaround for each older one it had met: a re-read of the catalog held to one a
minute, a fallback to `/v1/models`, a guess at a model's provider from its name, a raw scan of an error body that is no JSON, and ceilings on
a tool loop's transcript set by hoosh's old request limits. The roadmap kept *Require hoosh 2.10.2 or newer?* as the user's to decide, and on
2026-12-24 they did: 2.9.0 moves to hoosh 3.0.

hoosh 3.0 also says more than agnosai read. Every refusal has a `code`, a `429` may have a `Retry-After`, and a `504` is a provider that did
not answer. An audit of 3.0.1 from the client's side, against a real gateway with stub providers, found what the old reading cost:

| What hoosh does | What agnosai 2.8.7 did |
|---|---|
| asks a provider four times before it answers `502` or `429` | asked hoosh four times more: 16 calls to one provider, over 20 s |
| answers `504` after 300 s of silence | gave up at the same 300 s. When its own clock won, it asked again, up to three times, each a prompt paid for again |
| sends nothing until it has the whole answer, its own repeats among them | took 300 s without a byte for a gateway that was gone, and lost answers hoosh was still working on |
| returns up to 8 MiB, a model's thinking included | held an answer to 256 KiB. 300,000 bytes of thinking was `hoosh transport error: PROTOCOL` |
| replays a cached body, its first cost included | charged the crew's budget again for an answer nobody paid for |
| says `finish_reason: length` with no text, when a model spent all it may write on thinking | completed the task with an empty answer |
| asks for a bearer token once `[auth]` names one | had no way to be given it |

3.0.0 refuses a request of more than 256 messages, which a long tool loop reaches. 3.0.1 lifted that.

## Decision

**The floor is hoosh 3.0.1, and what an older gateway needed is gone.** A gateway without `/v1/models/catalog` is an error that says so.

**An error's text carries the code**: `hoosh returned HTTP 429 (rate_limit_exceeded, upstream, retry after 20 s): <words>`. The code decides
what happens next, and what a provider wrote never does. `upstream` is there when a `429` is a provider's.

| What came back | Asked again |
|---|---|
| `500`, `503` | up to three times more, as before |
| `408`, `502`, a provider's `429` | once: hoosh has asked four times |
| hoosh's own `429`, a route's `rate_limit` | up to three times more. hoosh refuses these at once, and lets one call by at a time |
| `insufficient_quota`, `budget_exceeded`, `upstream_auth_failed` | never: the next would say the same |
| `504`, or no answer within agnosai's own timeout | never: the first call may still be running and paid for |
| a connection that failed | never, as before: `CONNECT` is also a gateway that took the whole prompt and closed |

Whatever has a `Retry-After` is asked again after that long, and not at all when the policy's longest wait, half a minute for all of a call's
together, or the crew's deadline comes first. A cancel ends the wait.

*Once for every `429`* was tried and is wrong. Eight crews that met a route's own limit together all came back when it let one by: one of the
eight completed, against four when each may ask three times more.

**agnosai waits a little longer than hoosh does**: 660 s, to hoosh's 600 for one call to a provider, and as long for the first byte as for
the last, so that it is hoosh that says a provider is silent. Two things follow:

- hoosh's four attempts can together take longer than that. Such an answer is still lost.
- A gateway whose machine dies with the request in hand closes nothing, and the task waits the 660 s.

⚠ A crew's deadline is read between calls and does not cut one short, as before.

**An answer is read whole and priced once.** The cap is 2 MiB and not hoosh's 8, as the arena a call used goes back to a pool, which keeps
what it grew to; a longer one is `hoosh transport error: PROTOCOL`. An answer from hoosh's cache costs 0, so a budget of money keeps what it
had. Its tokens still count towards a budget of tokens. It says `cache` in the task's metadata. `finish_reason` is there too, and an answer with no text that stopped for `length` or `content_filter` fails
its task.

**A model's thinking goes back with its tool calls**, as DeepSeek and others refuse a turn without it.

**The token is `HOOSH_TOKEN`**, the name hoosh's own documents use. It is never logged. White space around it goes, as a token read from a
file ends in a newline, and one that cannot be sent in a header is an error at start-up: sandhi leaves such a header out, and hoosh then says
that there was no token.

## What stayed

- **The words that mark a model as no chat model** (ADR 030). They were to go, as hoosh has its own. hoosh 3.0.1 compares its words
  case-sensitively, so `Qwen/Qwen3-Embedding-0.6B` is listed as nothing in particular. agnosai asks its words only of an entry hoosh gave no
  `kind`.
- **ADR 030's rule by price**, for a model hoosh has no row for.

## What was not done

- **`extra_content` on a tool call is not carried.** Gemini signs its calls with it, and hoosh keeps the signature itself for the last 8,192
  calls. Only a hoosh that restarts in the middle of a task loses it.
- **hoosh's own client bundle, `dist/hoosh-client.cyr`, is not used.** It has its own arenas, spans and retry policy, and agnosai's are tied
  to a crew's deadline, cancel and arena. Two policies would be what this record removes.
- **`response_format`.** hoosh plans it for 3.1.0, and a task's `output_schema` waits for that.

## Consequences

- **Breaking**: a gateway older than 3.0.1 is not supported. `agnosai_model_catalog_set_reread_ms` and `agnosai_model_catalog_owner` are gone.
- hoosh lists `gpt-6-astra` as taking tools since 2.14.1. An agent of high complexity with tools can now get it, at its price.
- A task whose provider is silent fails after 300 s, once, where it could take 20 minutes to.
- A task that meets a provider's limit makes 8 calls to it at most, where it made 16.
- hoosh 3.0 does not start on an address other machines can reach until `[auth]` has a token, so a gateway elsewhere needs `HOOSH_TOKEN`.
