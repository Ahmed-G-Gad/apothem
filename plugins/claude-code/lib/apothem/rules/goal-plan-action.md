---
name: "goal-plan-action"
description: "Agent work runs as goal, then plan, then action: the goal is fixed in the user's words, the plan names a check for every step, and each action is followed by its check before the next one starts. Every step writes one trace record to .apothem/traces/<run_id>.jsonl, so a failure is found by reading where it happened. Retrieval across search, files and documents is planned as steps with checks too."
pathFilter: "**/.apothem/goals/**, **/.apothem/traces/**"
alwaysApply: false
---

# Rule: Goal, Plan, Action — With Checks at Run Time and a Trace of Every Step

## Purpose

An agent that acts without a fixed goal drifts; one that plans without checks finds its mistakes at the end, when they are most expensive. This rule fixes the order of agent work and the evidence each step leaves, so a run that goes wrong shows where it went wrong.

## Obligations

### 1. Goal, then plan, then action

1. **Goal.** State the goal in the user's words and what done means, as checkable criteria. The goal is re-read before each step; a step that does not serve it is dropped. Alongside it, keep two lists apart:
   - **Requirements** — what must be true at the end, and what must stay unchanged. Only a person changes one. Work that cannot meet a requirement reports that; it never loosens the requirement to fit the result.
   - **Working assumptions** — what the agent took as true to get started. These change freely as evidence comes in, and each change is recorded.

   Where the goal can be measured, name the measure, how it is taken, its value now, the target, and what must not get worse. Keep a change only when the measure improved and nothing on that last list declined. Where no fair measure exists, say so and use a checkable criterion.
2. **Plan.** List the steps in order. Each step names the check that shows it worked: a test that passes, a file that exists with the expected content, a source that confirms a claim, a reviewer's verdict. A step with no check is not ready to run. Prefer a check that a program runs to one that a model judges; a model judging its own work is the weakest check there is. Fix the order only where one step needs another's result, or where skipping one would go unnoticed; leave the rest to judgment.
3. **Action.** Once the goal and the checks are clear, start; a plan is as short as the work allows. With several steps, show the user the plan in a few lines first and, while they follow along, say when a major part starts or the plan changes. Run one step, then its check, before starting the next. Independent steps MAY run in parallel; each still runs its own check.

Larger work keeps these as stage files (`rules/stage-files.md`); a `/goal` run keeps them in `.apothem/goals/<slug>/` and a plan suite in its own folder.

### 2. Checks at run time

Each check runs while the work runs, not only at the end:

| Check point | When | It catches |
|---|---|---|
| **Input** | Before a step | Missing or stale inputs; a step that no longer serves the goal |
| **Output** | After a step | A result that fails its check (a failing test, a missing file, an unsupported claim) |
| **Progress** | Every few steps | Repeated failures on one step, a loop, rounds that move nothing, a step count far past the plan |
| **Goal** | Before claiming done | A criterion of done not yet met |

A failed check stops the step. First say where the failure came from: the setup (a service that is not running, a missing credential, a busy or full machine, an absent file or tool) or the work itself. Repair a broken setup and run the check again before changing the work; when the cause is unclear, say so. The next move is one of: fix and re-check, re-plan the remaining steps, or ask the user when the fix needs their decision (`rules/authority-inquiry.md`). Retries on one step stop at the profile's `orchestration.retry_cap`; past it the step is recorded as `blocked`, not retried again. Each new attempt starts from the exact failure (the command, the failing case, its message), not a summary of it.

Read what a check did, not only its verdict: a run that executed no cases, or skipped the ones that matter, checked nothing and is reported that way, never as a pass. A test or criterion is not edited to let the work through. When the check itself is wrong, correcting it is its own step, stated with its reason, and the work is checked again.

Stop on a stall, not only at the cap. When a second round in a row leaves the measure, or the set of failing checks, where it was, the approach or the check is wrong: change one of them or ask, even with retries left. A time, turn or cost limit that matters is held outside the model (a timeout, a turn cap, a spending limit), because a limit written in a prompt is only a request. The same goes for a criterion that must hold: propose a hook, a required check or a denied permission, and let the user turn it on.

Match a check to what changed. A check that passed is not repeated until something it covers changes; when unsure what it covers, run it. A pass, a review and an approval each cover the version they looked at, so record which one (a commit, a file's digest, a date). Work that touched only one part runs that part's checks as it goes. The **Goal** check and every closing gate still run in full, once, against the criteria of done. More passes over work that already met them, a reviewer on every small step, or an order to write out one's reasoning add cost, not evidence; the independent review of `rules/agent-orchestration.md` §4B stays.

**Say how a run ended.** *Done*: every criterion met, with its evidence. *Stopped at a limit* (time, turns, cost): not a failure of the approach, so report what stands and what the rest would take. *Stalled*: the approach, the check or a missing input is the problem, so report what was tried and what would unblock it. Each calls for a different next move, and a report that calls all three "finished" hides it.

### 3. A trace of every step

Each step appends one record to `<project-root>/.apothem/traces/<run_id>.jsonl`, the only place a trace is kept, in the shape of `schemas/trace.schema.json`: time, run id, stage, action, a digest of the inputs, the outcome (`ok`, `failed`, `retried`, `skipped`, `blocked`), the check it evaluated, and the model and token counts when the harness reports them. The run id comes from the run's folder, so a resumed run finds its own trace: a plan suite uses its folder name in lowercase (`2026-12-22-auth-refactor`), a goal uses `goal-<slug>`, and other work uses `<YYYY-MM-DD>-<slug>`.

Write the record with `python -m apothem.lib.tracing append …` (add `--harness <id>` so the tool's own exporter setting applies); read a run's first failure with `python -m apothem.lib.tracing summarize --run-id <id>`. Where the harness has no shell, or the module does not load, append the same record as one JSON line with the file-editing tool, with `inputs_digest` set to `null`, for example `{"schema_version":1,"ts":"2026-12-22T10:00:00Z","run_id":"goal-auth","stage":"action","action":"item 3: add the route","inputs_digest":null,"outcome":"ok","model":null}`; never make up a digest, a model or a count. The trace records what happened, never secrets or the inputs themselves. Exporting records to an OpenTelemetry collector is off unless the profile sets `orchestration.trace_exporter: otlp`.

### 4. Retrieval as planned steps

Work that gathers information across web search, code or file search, and document reading plans the retrieval like any other step:

- Name the question each retrieval answers and the source kind that can answer it (official documentation, the code itself, a published paper).
- Run independent retrievals in parallel; run a retrieval that depends on another's result after it.
- Check each result before using it: the source is current and authoritative (`rules/authoritative-referencing.md`), and it answers the question asked.
- Stop when the question is answered or the sources run out, and record which.

## Failure tells

A run with no stated goal or criteria of done. A plan step with no check. Several actions run before any check. A failure found only at the end. A requirement quietly changed to match the result. Work rewritten to fix a failure the setup caused. A check that ran nothing reported as a pass, or a test edited until it passed. A retry loop with no cap, or one that goes on after two rounds that moved nothing. A run that cannot say which step failed because no trace was written. A retrieval that used whatever came back first.

## Bindings

- **Drives →** ● The goal, plan and action order of agent work. ● The run-time check points. ● The step trace in `.apothem/traces/` and its schema `schemas/trace.schema.json`. ● The retrieval planning of multi-source work.
- **Satisfies →** ● The user's direction that agents follow goal, plan and action with checks that catch failures mid-run, and that every step be traceable.
- **Established by ↑** ● `rules/stage-files.md` (the stage chain this rule runs within). ● `rules/context-management.md` (state lives in files, not in the conversation).
- **Gated by ←** ● This rule's `pathFilter` and `rules/apothem-rule-index.md`. ● The profile settings `orchestration.retry_cap` and `orchestration.trace_exporter`.
- **Cross-bound with ↔** ↔ `rules/agent-orchestration.md` (every agent brief carries the step checks and the trace run id). ↔ `rules/canonical-layout.md` (the workspace layout that places `traces/` and `goals/`). ↔ `rules/stage-files.md` (the files a stage hands on, the trace beside them).
