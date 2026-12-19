# 043 — An agent's personality is bhava's, copied into the agent and capped at a temperature of 1.0

**Status**: Accepted — shipped in 2.7.0
**Date**: 2026-12-19

## Context

`personality` was the one part of the Rust line the user set aside, until bhava, which it is built on, had a Cyrius
port. bhava 3.1.3 is that port. Through 2.6.2 the wire said `null`, any value sent was accepted and ignored, and the
scorer gave every agent the neutral 0.5 and listed the factor as `unmeasured`.

The Rust line used a profile in four places: the agent's field, the system prompt, the temperature and the score. It
called nothing else of bhava's, so nothing else is owed.

Three things stood between that and a copy of it.

- **bhava owns a profile's texts on the freelist** and wants them dropped. An agent is never dropped: one in an arena
  goes with the arena, so each would have leaked its name and description.
- **bhava's own reader takes text.** agnosai has a parsed tree by then. Rendering a member and parsing it again cost
  about 70 MB and 180 ms to refuse a hostile 1 MiB profile, and the server takes 10 MiB bodies.
- **The Rust line's numbers.** It clamped the temperature to 0.1–1.5, which its formula, spanning 0.15 to 1.25, never
  reaches. Not every model that takes a temperature takes one above 1.0: Anthropic documents its range as 0 to 1.

## Decision

**The record and its vocabulary are bhava's. agnosai reads, copies and writes it itself, in the agent's allocator, and
never drops it.** `src/personality.cyr` is the whole of that.

- **Read from the tree.** The names of the fifteen traits and five levels are asked of bhava once, at load. Reading
  allocates nothing, so a refused agent costs nothing, and a hostile profile costs what its bytes already did. So there is
  no cap on its size, and no limit for a user to meet.
- **One that is not a profile refuses the agent**: no name, no `traits`, a trait or level bhava does not have, or a
  member of the wrong type. It is a 422 on the routes. serde's rule was the same, and a personality that is dropped in
  silence is an agent that behaves as nobody asked. Names are spelled exactly (`"Warmth": "High"`), a trait left out is
  `Balanced`, and an unknown member is skipped. serde's array forms are not read.
- **So a crew spec with an agent it cannot read is refused too.** `agnosai_crew_from_value` left such an agent, or task,
  out and ran the rest. One misspelt trait would now have done that.
- **The prompt says what the traits do, and nothing the caller wrote.** The section is bhava's `## Personality` and a fixed
  sentence for each trait that is not Balanced. The profile's name and description are stored and answered and reach no
  model, so they are no way to inject into a prompt. It is set off by a blank line and ends with no newline, as every
  section does, where the Rust line used one newline before and left one after.
- **The temperature** is 0.7, moved by each trait's distance from Balanced: creativity 0.075 a level, curiosity and risk
  tolerance 0.05, precision −0.075, confidence −0.025. In integer thousandths it equals the Rust formula on all 3,125
  combinations. **It is capped at 1.0**, which 140 of them would pass. A validation retry keeps its 0.1.
- **The score** reads `personality_trait` or `personality_group` from the task's context, in any case. A trait wins, and
  a name bhava does not have is as if it were not there. Lowest is 0.0, Balanced 0.5, Highest 1.0. The sum of levels is
  divided once, so it is exact, where the Rust line averaged in f32. With no profile, or neither key, it stays 0.5.
- **The scorer's `unmeasured` is `[]`.** The member stays, as a consumer renders it.

## Consequences

- **Behaviour changes.** A body that sent a `personality` agnosai ignored is now either heard or refused. An agent with
  one is answered with all fifteen traits.
- A perfect match scores 1.0, where 0.925 was the most. No score changes for an agent with no personality, or a task that
  asks for none.
- Selection is still a pure function of the roster and the task, so an explanation is still recomputed exactly. It would
  not be if a personality had a mood that changed during a run, which is why the rest of bhava stays out of scope.
- **A task in a REST crew request has no `context`**, as it had none in the Rust line, so a personality is scored only for a
  crew built through the library. The prompt and the temperature apply to both. *Closed in 2.8.0: a task in a request says it
  with `personality_trait` or `personality_group` ([ADR 044](044-a-tasks-hints-rank-its-agents-and-the-model-is-not-shown-them.md)).*
- A profile from `agnosai_agent_personality` is for reading. Giving it to bhava's `drop`, `set_name` or
  `set_description` would free a block the freelist does not own. `agnosai_agent_with_personality` copies, so a
  consumer keeps its own and drops it.
- **The binary grows by 5%** (166,872 B), nearly all of it bhava beyond its traits. A smaller bundle would save 49 KB and
  no compile time that could be measured.
- A model that refuses any temperature but its default refuses a personality's as it refuses 0.7. That is hoosh's to
  settle (roadmap, *Waiting on another project*).
