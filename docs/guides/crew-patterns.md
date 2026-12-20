# Crew Execution Patterns

AgnosAI supports four execution patterns. Each controls how the tasks within a
crew are scheduled and executed.

⚠ This guide used to describe a Rust `ProcessMode` enum "in `agnosai-core`".
There is no such crate — the port is Cyrius, and a process mode is built by a
constructor in `src/core/task.cyr`.

## Process modes

```cyr
agnosai_process_sequential()              # the default
agnosai_process_parallel(max_concurrency)
agnosai_process_dag()
agnosai_process_hierarchical(manager)     # manager is an agent_key
```

Attach one to a crew with `agnosai_crew_with_process(spec, mode)`; read it back
with `agnosai_process_kind(p)`, `agnosai_process_max_concurrency(p)` and
`agnosai_process_manager(p)`.

⚠ **Every mode observes the execution deadline**, including Parallel. That was
not always true — until 2026-08-13 the cooperative check sat only on the
sequential and DAG loop heads, so a Parallel crew ran past
`budget.max_duration_secs` and reported success. It is checked at each dispatch
now, as a crew's budget is (2.4.1).

⚠ **The deadline is cooperative, not an abort.** Cyrius cannot interrupt a thread
mid-syscall, so no task *starts* after the deadline but a task already running
finishes. A single wedged LLM call still holds its worker.

---

## Sequential Execution

Tasks run one at a time, in the order they appear in the crew spec. A task is handed nothing from the tasks before it
unless it names them: one that names a dependency listed before it is handed that dependency's answer (2.4.2,
[ADR 034](../adr/034-a-dependent-task-is-handed-its-dependencies-answers.md)), and told of one that has not completed.

```cyr
var orchestrator = agnosai_orchestrator_new(0);

var gather = agnosai_task_new(str_from("Gather requirements"));
var write = agnosai_task_new(str_from("Write implementation"));
agnosai_task_with_dependency(write, agnosai_task_id(gather));
var review = agnosai_task_new(str_from("Review code"));
agnosai_task_with_dependency(review, agnosai_task_id(write));

var crew = agnosai_crew_new(str_from("pipeline"));
var tasks = vec_new();
vec_push(tasks, gather);
vec_push(tasks, write);
vec_push(tasks, review);
agnosai_crew_with_tasks(crew, tasks);
agnosai_crew_with_process(crew, agnosai_process_sequential());

var state = agnosai_orchestrator_run_crew(orchestrator, crew);
# Results in order: [Gather, Write, Review]. Write is handed Gather's answer, and Review is handed Write's.
```

**When to use:** Linear pipelines where a task needs the answer of one before it. Name that one as a dependency.

---

## Parallel Execution

All tasks run concurrently, at most `max_concurrency` at a time. Tasks are independent: no dependency ordering is
enforced, and no task is handed another's answer, as what had ended when it started would be a matter of timing. Over HTTP a
`parallel` crew that names a dependency is refused, as is a `sequential` one that depends on a later task (2.8.4,
[ADR 045](../adr/045-a-crew-request-is-run-as-it-reads-or-refused.md)). A crew built in the library, as here, is not.

```cyr
var crew = agnosai_crew_new(str_from("batch-analysis"));
var tasks = vec_new();
vec_push(tasks, agnosai_task_new(str_from("Analyze module A")));
vec_push(tasks, agnosai_task_new(str_from("Analyze module B")));
vec_push(tasks, agnosai_task_new(str_from("Analyze module C")));
vec_push(tasks, agnosai_task_new(str_from("Analyze module D")));
agnosai_crew_with_tasks(crew, tasks);
agnosai_crew_with_process(crew, agnosai_process_parallel(2));

# Real OS threads, at most two at a time, the next as one ends.
var state = agnosai_orchestrator_run_crew(orchestrator, crew);
// All 4 tasks complete, but at most 2 run simultaneously.
// Results come back in dispatch order; `task_completed` events in completion
// order (2.4.0, ADR 032).
```

`max_concurrency` controls how many tasks run at once. **It is a sliding window**
(2.4.1, ADR 033): `_agnosai_crew_run_wave` starts at most `max_concurrency` real OS
threads, and the next as soon as one ends, checking the deadline, the cancel flag
and the crew's budget before each. A task whose answer waits on a reviewer gives its
slot back first, so its siblings go on. Every thread is waited for before the wave
returns. Through 2.4.0 the wave ran fixed batches, and one slow task held its
batch's other slots idle.

**When to use:** Independent tasks that can safely run at the same time (e.g., analyzing separate modules, running parallel test suites).

---

## DAG Execution

Tasks form a directed acyclic graph via their `dependencies` field. The orchestrator resolves the graph using Kahn's algorithm (topological sort), detects cycles, and executes tasks in waves -- each wave contains all tasks whose dependencies are satisfied.

```cyr
var gather = agnosai_task_new(str_from("Gather data from API"));
agnosai_task_with_priority(gather, AGNOSAI_PRIORITY_HIGH);

var transform = agnosai_task_new(str_from("Transform and normalize"));
agnosai_task_with_dependency(transform, agnosai_task_id(gather));

var validate = agnosai_task_new(str_from("Validate schema compliance"));
agnosai_task_with_dependency(validate, agnosai_task_id(gather));

var report = agnosai_task_new(str_from("Generate final report"));
agnosai_task_with_dependency(report, agnosai_task_id(transform));
agnosai_task_with_dependency(report, agnosai_task_id(validate));

var crew = agnosai_crew_new(str_from("etl-pipeline"));
var tasks = vec_new();
vec_push(tasks, gather);
vec_push(tasks, transform);
vec_push(tasks, validate);
vec_push(tasks, report);
agnosai_crew_with_tasks(crew, tasks);
agnosai_crew_with_process(crew, agnosai_process_dag());

var state = agnosai_orchestrator_run_crew(orchestrator, crew);
# Execution waves:
#   Wave 1: [Gather]
#   Wave 2: [Transform, Validate]  (run concurrently, each handed Gather's answer)
#   Wave 3: [Report]               (handed Transform's and Validate's, not Gather's)
```

Cyclic dependencies fail the crew `invalid_dag` before any task executes, and a task whose dependency failed never
runs.

### What a dependent task is handed (2.4.2)

Each dependency it names, once and in that order, with that dependency's answer: its result's output, never the calls
and results of its tool loop ([ADR 034](../adr/034-a-dependent-task-is-handed-its-dependencies-answers.md)). They
come after the context preamble, as one user turn and a reply, so the task's own turn stays last.

- **An answer is data**, however it was made, since a task that read a page may repeat it. Each goes in its own
  `<user_input field="dependency_result">` block, with `user_input` and `system_instructions` rewritten inside it,
  and one the injection scan flags is said to be one outside the markers.
- **Each is cut at `AGNOSAI_HANDOFF_MAX_BYTES`**, 32 KiB. For a short hand-off, ask for one in the dependency's
  `expected_output`.
- **A dependency costs its answer.** The hand-off is part of the request, so it spends the task's budget. Name only
  the dependencies a task reads.

**When to use:** Complex workflows with branching and merging dependencies (ETL pipelines, build graphs, multi-stage analysis).

---

## Hierarchical Execution

A manager, one of the crew's agents, named by its `agent_key`, assigns each task to the best of its workers, and
writes the crew's answer from what they found (2.4.3,
[ADR 035](../adr/035-a-manager-assigns-its-workers-and-writes-the-crews-answer.md)).

```cyr
var lead = agnosai_agent_new(str_from("lead"), str_from("tech lead"), str_from("ship the API"));
agnosai_agent_with_tools(lead, tools_the_lead_may_grant);
# ... and the workers, each with tools of its own

var design = agnosai_task_new(str_from("Design API schema"));
var build = agnosai_task_new(str_from("Implement endpoints"));
agnosai_task_with_dependency(build, agnosai_task_id(design));

var crew = agnosai_crew_new(str_from("managed-team"));
agnosai_crew_with_agents(crew, agents);   # the lead and its workers
agnosai_crew_with_tasks(crew, tasks);
agnosai_crew_with_process(crew, agnosai_process_hierarchical(str_from("lead")));

var state = agnosai_orchestrator_run_crew(orchestrator, crew);
# Results: [Design, Build, the lead's answer]. Build is handed Design's answer, and the
# lead is handed both.
```

- **The manager is never a candidate.** Each task is ranked against every agent but the manager, as any task is
  ranked against a crew's agents, so `agnosai_explain_selection_a` over `agnosai_hierarchical_workers_a` explains
  each assignment exactly. A manager with no workers does every task itself.
- **Authority only narrows.** A worker holds only the tools its manager holds too, on a copy of its definition: its
  prompt lists those, it is offered those, and it is ranked on those. The rest are withheld and named on its result
  (`withheld_tools`). Give the manager a tool to let its workers use it.
- **The manager writes and calls nothing.** Once every worker has answered, it is handed every answer, in the crew's
  order, and told what each task was, and its answer is the crew's last result, with `role: "manager"`. A crew whose
  worker failed, or that was stopped, has no manager's answer and does not complete.
- **A manager that names no agent of the crew's** fails the crew `invalid_manager` before any task runs.

**When to use:** Work one agent should lead, where the answer is the lead's synthesis of what the others found.

---

## How many crews, and how much of the model

An orchestrator runs at most its budget's `max_concurrent_tasks` crews at once (10
when it sets none), and the rest wait, `pending`, in the order they came (2.4.1,
[ADR 033](../adr/033-budgets-caps-and-crew-concurrency-are-enforced.md)). A crew
has its place when `agnosai_orchestrator_submit_crew` returns, so crews submitted
one after another run in that order (2.8.6). Its deadline starts when it runs.

Budgets subdivide, and each only tightens the one above it:

```cyr
# Every crew of this orchestrator gets at most 200,000 tokens and $2.
var o = agnosai_orchestrator_new(agnosai_resource_budget_new(200000, 2000000, 600, 10));

# This crew asks for less, and this task less again.
agnosai_crew_with_budget(crew, 50000, AGNOSAI_NO_LIMIT);
agnosai_task_with_budget(task, 8000, AGNOSAI_NO_LIMIT);

# A tenant's spending counts across all its crews.
var tenants = agnosai_tenant_registry_new();
agnosai_tenant_registry_register(tenants, str_from("acme"), agnosai_tenant_budget_new(1000000, 10000000, 3));
agnosai_orchestrator_with_tenants(o, tenants);
agnosai_crew_with_tenant(crew, str_from("acme"));
```

Every model call is checked first, against the task's budget, its crew's and its
tenant's. A crew that has spent its own, or its tenant's, starts no more tasks and
ends `failed` with `reason: budget_exceeded`, keeping the results it has. A task
that spends its own fails alone. A tenant that is spent, or has its
`max_concurrent_crews` running, is refused before its crew registers:
`agnosai_orchestrator_run_crew_err` and `agnosai_orchestrator_submit_crew_err` say
why. ⚠ A budget is a ceiling checked before each call, so calls already in flight
can pass it by what they spend.

`agnosai_crew_with_tool_limits` holds a crew's tool loop to fewer turns, calls or
bytes than the process allows, and `agnosai_orchestrator_with_max_tasks` refuses a
crew of too many tasks.

## Agent Scoring and Assignment

For every task, the orchestrator scores each available agent and assigns the best match. Scoring uses five weighted factors (the constants in `src/orchestrator/scoring.cyr`):

| Factor | Weight | Description |
|--------|--------|-------------|
| Tool coverage | 0.35 | Fraction of `required_tools` the agent provides |
| Complexity alignment | 0.25 | How well agent complexity matches task complexity (`1 - abs(diff) / 3` over low/medium/high; a task with none counts as `medium`) |
| Domain match | 0.15 | Whether agent and task share the same domain (case-insensitive; either side unset matches) |
| Personality fit | 0.15 | How high the agent's personality stands in the trait or the group of traits the task asks for; a neutral 0.5 when the agent has none or the task asks for nothing |
| GPU match | 0.10 | Whether the agent has GPU capability when the task requires it |

Scores range from 0.0 to 1.0. With no personality in it, the best possible score is 0.925. The agent with the highest score is assigned; on a tie, the one earlier in the roster.

```cyr
# A task's hints say what the scorer looks for (2.8.0).
var task = agnosai_task_new(str_from("Run security scan"));
var tools = bayan_json_v_arr_new();
bayan_json_v_arr_push(tools, bayan_json_v_str_new(str_from("vulnerability_scan")));
bayan_json_v_arr_push(tools, bayan_json_v_str_new(str_from("dependency_audit")));
agnosai_task_with_hint(task, str_from("required_tools"), tools);
agnosai_task_with_hint(task, str_from("complexity"), bayan_json_v_str_new(str_from("high")));
agnosai_task_with_hint(task, str_from("domain"), bayan_json_v_str_new(str_from("security")));
agnosai_task_with_hint(task, str_from("gpu_required"), bayan_json_v_bool_new(0));
agnosai_task_with_hint(task, str_from("personality_trait"), bayan_json_v_str_new(str_from("precision")));
```

Over HTTP they are members of the task, by the same names ([API reference](api-reference.md#post-apiv1crews)):

```json
{"description": "Run security scan", "required_tools": ["vulnerability_scan", "dependency_audit"],
 "complexity": "high", "domain": "security", "personality_trait": "precision"}
```

⚠ **Hints rank the agents and refuse none.** `required_tools` reads like a promise and is not one: if no agent holds
them, each loses the same, and the task runs on the agent that fits best otherwise.

⚠ **A value the scorer cannot read asks for nothing.** The route refuses one, 422. The library keeps what it is given, so a
misspelt trait, or a number among the tools, is ignored there. When a hint comes from someone else, ask first (2.8.6):

```cyr
var why[AGNOSAI_REFUSAL_BYTES];
agnosai_refusal_start(&why, default_alloc());
if (agnosai_task_hint_check(key, value, &why) == 0) {
    # `personality_trait is not a trait`, or `no hint is called "required_tool"`
    return agnosai_refusal_text(&why, "not a hint");
}
agnosai_task_with_hint(task, key, value);
```

**The model is not shown a hint** ([ADR 044](../adr/044-a-tasks-hints-rank-its-agents-and-the-model-is-not-shown-them.md)).
The same names in a task's *context* (`agnosai_task_with_context`) are scored too, as they were before 2.8.0, but a context is
also put at the start of the prompt. Use it for what the model should read. With both, the hint is scored.

⚠ **Hint and context keys are cloned on insert**, so the map owns them — but the tree you
hand it is stored by reference. Do not build a value in an arena that is
reset before the crew runs.

You can also rank agents explicitly:

```cyr
# Returns a vec of scored entries, highest first.
var ranked = agnosai_rank_agents(agents, task);
```

To see *why* an agent was chosen, explain the selection. It returns the same ranking
with each agent's five component scores, so entry 0 is the agent the crew runner
assigns, and it allocates only in the allocator you pass:

```cyr
var a = arena_allocator(65536);
var explained = agnosai_explain_selection_a(a, agents, task);   # 0 if `a` runs out
var best = vec_get(explained, 0);   # an empty roster explains as an empty vec
var tool = agnosai_selection_tool_coverage(best);   # f64 bits; also _complexity,
                                                    # _gpu, _domain, _personality

# As JSON: {"winner": {"index", "agent_key"} | null, "candidate_count",
#           "candidates": [{"index", "agent_key", "total", "scores": {...}}]}
# The last argument caps the candidates (0 renders all of them).
var why = agnosai_selection_to_value_a(a, explained, agents, 10);
# {"weights": {...}, "unmeasured": []}
var scorer = agnosai_selection_scorer_to_value_a(a);
```

The explanation is recomputed from the roster and the task, not recorded during the
run. It names the agent the runner used because selection depends on nothing else
today.

### An agent's personality

Since 2.7.0 an agent can have a personality, a [bhava](https://github.com/MacCracken/bhava) profile of fifteen traits,
each at one of five levels ([ADR 043](../adr/043-an-agents-personality-is-bhavas-copied-and-capped.md)). In a definition or a
crew request it is a member of the agent:

```json
{"agent_key": "auditor", "name": "Auditor", "role": "auditor", "goal": "find what is wrong",
 "personality": {"name": "careful", "traits": {"Precision": "Highest", "Creativity": "Low"}}}
```

Through the library, build bhava's profile and give the agent a copy:

```cyr
var p: BhvPersonalityProfile;
bhv_personality_profile_new(&p, "careful", 7);
bhv_personality_profile_set_trait(&p, BHV_TRAIT_KIND_PRECISION, BHV_TRAIT_LEVEL_HIGHEST);
agnosai_agent_with_personality(agent, &p);   # copied into the agent
bhv_personality_profile_drop(&p);            # yours is still yours to drop
```

It does three things:

- **The system prompt** gains a `## Personality` section, a fixed sentence for each trait that is not `Balanced`. The
  profile's name and description are never in it.
- **The temperature** moves from 0.7. Creativity, curiosity and risk tolerance raise it, precision and confidence lower
  it, between 0.15 and 1.0.
- **The score** counts it when the task asks: its `personality_trait` names one trait (`precision`,
  `risk_tolerance`), `personality_group` a group (`social`, `cognitive`, `behavioral`, `professional`). A trait wins over a
  group.

---

## Priority Levels

Tasks have five priority tiers. Higher-priority tasks are dequeued and scheduled first.

```cyr
AGNOSAI_PRIORITY_BACKGROUND = 0;
AGNOSAI_PRIORITY_LOW        = 1;
AGNOSAI_PRIORITY_NORMAL     = 2;   # default
AGNOSAI_PRIORITY_HIGH       = 3;
AGNOSAI_PRIORITY_CRITICAL   = 4;
```

Priority affects:
- **Priority queue scheduling:** The `Scheduler` maintains per-tier FIFO queues and always dequeues from the highest non-empty tier first.
- **DAG wave ordering:** Within a DAG wave, ready tasks are sorted by priority (highest first).
- **Topological sort seeding:** Zero-dependency nodes enter the topological sort ordered by priority.

```cyr
var urgent = agnosai_task_new(str_from("Fix production outage"));
agnosai_task_with_priority(urgent, AGNOSAI_PRIORITY_CRITICAL);

var routine = agnosai_task_new(str_from("Update documentation"));
routine.priority = TaskPriority::Background;

// In a priority-queue scheduler, urgent always runs before routine,
// regardless of insertion order.
```

## A crew as a Kubernetes manifest

`src/definitions/k8s_crd.cyr` reads and writes a crew as a `Crew` resource of `agnosai.io/v1`. It is the types and their JSON, with no
Kubernetes client. Its members are camelCase, where everything else here is snake_case. Since 2.8.6 it holds what a crew can be told:

```json
{"apiVersion": "agnosai.io/v1", "kind": "Crew", "metadata": {"name": "review"},
 "spec": {
   "name": "Review", "processMode": "hierarchical", "manager": "lead", "budget": {"maxTokens": 50000, "maxCostUsd": 0.5},
   "agents": [
     {"agentKey": "lead", "name": "Lead", "role": "lead", "goal": "decide"},
     {"agentKey": "checker", "name": "Checker", "role": "reviewer", "goal": "find what is wrong", "tools": ["lint"],
      "llmModel": "claude-sonnet-5-5", "personality": {"name": "careful", "traits": {"Precision": "Highest"}}}],
   "tasks": [
     {"description": "Review the change", "requiredTools": ["lint"], "personalityTrait": "precision", "budget": {"maxTokens": 8000}}]}}
```

```cyr
var why[AGNOSAI_REFUSAL_BYTES];
agnosai_refusal_start(&why, default_alloc());
var crd = agnosai_crew_crd_from_value_why(bayan_json_v_parse(text), &why);
if (crd == 0) { return agnosai_refusal_text(&why, "not a Crew manifest"); }   # `spec.tasks[0].complexity is not low, medium or high`
```

A part that is not set is left out when a manifest is written, but for the two that were always there and go out as `null`: an agent's
`domain` and a task's `expectedOutput`. ⚠ A member the reader does not know is skipped, so a cluster's own schema is what catches a
misspelt one. A trait is `Precision` in a `personality`, which is bhava's profile, and `precision` as a hint.
