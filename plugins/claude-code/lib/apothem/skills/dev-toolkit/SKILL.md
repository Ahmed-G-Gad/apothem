---
name: "dev-toolkit"
version: "0.2.0"
updated: "2026-12-26"
description: "Runs build loops: reproduce-first debugging, check-first changes, slices into issues, spec interviews. Use for 'debug this' or 'finish this spec'."
archetype: "engineering-template"
userInvocable: true
argument-hint: "[task or defect] [--mode diagnose|check|slice|decompose|interview|mockup|skills-first|restart|goal]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep, TodoWrite, TaskCreate, TaskGet, TaskList, TaskUpdate"
---

## Purpose

Apply a disciplined build loop to a task or defect instead of an ad-hoc fix. The deliverable can be anything the project produces: code, a document, a study, a design, or a plan. The loops are named and sequenced so the intent of each step is visible, and each one is gated: a step does not advance until its gate holds.

- **Diagnose:** reproduce, minimize, hypothesize, instrument, fix the root cause.
- **Check-first:** write the check, watch it fail, make it pass, then tidy.
- **Slice and decompose:** split work into independently shippable, independently checkable units, then into tracked issues.
- **Goal:** carry a written spec to a finish where every item has evidence.
- **Interview, mockup, skills-first, restart:** the practices around the build itself: an adaptive spec from questions, a visual choice before a front end is built, repeatable procedures saved as skills, and a clean restart when work has drifted.

## Detection Signal

The user asks to diagnose or debug something systematically, write the check first, break work into vertical slices, turn a goal into requirements or issues, be interviewed for a spec, compare mockups before building, turn a repeated procedure into a skill, start a drifted piece of work over, or keep going until every item of a spec file is done ("prime a goal from this spec"). A request that one direct edit resolves is below this skill's threshold.

## Non-Goals

- **Not an agent orchestrator.** Parallel agents and isolated worktrees follow `rules/agent-orchestration.md`. Prefer separate threads, each with its own task, over many agents working on one task.
- **Not a diagram tool.** Diagrams go to `skills/diagram-authoring/SKILL.md`.
- **Not a guarded-edit tool.** Minimal-diff editing and the post-edit review go to `skills/surgical-guard/SKILL.md`; this skill produces the change, that skill guards how it lands.
- **Not a planner.** `interview` hands its spec to `/plan-spec` and edits no plan files.
- **Not a replacement for the project's tools.** It drives the project's own test runner, linter, type checker, and build, found per `rules/host-discovery.md`; it ships none of its own.
- **When not to use.** Work on one tracked issue belongs to issue-lifecycle; the harness's own built-in troubleshooting of a session is not this skill's debugging loop. Where an installed skill, plugin or agent already does step-by-step debugging, `diagnose` hands over to it (below).

## Before Any Mode

- **Discover, don't assume.** Find the project's test runner, linter, type checker, build, issue tracker, and decision-record conventions per `rules/host-discovery.md`, and record where each was found.
- **Search before building.** Search the project for an existing component that already does the job, per `rules/operational-mandates.md` "Search Before Implement".

## Procedure

The mode comes from `--mode`, else from the request. Modes compose: `interview` often feeds `slice`, and `diagnose` ends in a `check`.

### Mode: diagnose (structured debugging)

`reproduce → minimize → hypothesize → instrument → fix → verify`

Applies to any defect: a failing test, a failed experiment, a broken argument in a proof, a wrong figure, or a document that contradicts itself. Reproduce the defect as an observed failure, minimize it to the smallest case that still fails, state a hypothesis about the root cause, instrument to confirm or refute it (when the work passes through several parts, record what enters and leaves each one to find the part that breaks it; when a similar case works, list every difference from it), fix the root cause rather than the symptom per `rules/operational-mandates.md` "Bottleneck-First Focus", and verify that the minimized case now passes, and fails again with the fix taken out.

- **It will not reproduce:** make no fix. Report the shortest sequence that came closest, what was tried, and what the evidence leaves unexplained, with observations kept apart from guesses.
- **It comes and goes:** run the reproduction enough times to know how often it fails, then run the fixed version until a clean result would be unlikely with the defect still there (at one failure in four, 12 clean runs in a row happen by chance about 3% of the time).
- **The order of events decides it** (parallel writers, retries, a lock): list the possible orders in a small model, by hand or with a model checker, find the bad one, and reproduce that order in the real thing before fixing it.

**Hand over first.** Check what the session offers: when an installed skill, plugin or agent is made for step-by-step debugging, name it, give it the defect, and keep only what it does not do here: the trace reading below, the dependents sweep and the lasting check. With none, run every step in this mode.

**Start from the trace.** When the failure happened inside a plan, goal, research or audit run, read its trace first: `python -m apothem.lib.tracing summarize --run-id <id>`, or the file `<project-root>/.apothem/traces/<id>.jsonl` itself where there is no shell. Begin at the first `failed` or `blocked` step it names, not at the last error seen. When the same step fails in more than one run, propose an eval case for it with `skills/eval-harness/SKILL.md`, so the failure is caught next time. **Gates:** no fix before a confirmed hypothesis; no "done" before the minimized case passes. Watch for logical and operational errors along the way: a step that cannot produce the stated result is a finding even when nothing crashes.

### Mode: check (check-first)

`check → observe it fail → make it pass → tidy`

Write the check before the change: a test for code, a stated acceptance criterion for a document ("every claim has a source"), a validation for data, or a review question for a design. Run it and observe it fail for the expected reason. Make the smallest change that passes it, then tidy with the check as the safety net. **Gate:** a pass claimed without a prior observed failure is non-conformant. Check files stay read-only to the change that is being checked; detail is in `skills/test-authoring/SKILL.md`.

### Mode: slice (vertical slices)

Break the work into independently shippable, independently checkable slices. Each one delivers observable value end to end and carries its own acceptance criteria and check. **Gate:** non-obvious slice boundaries are put to the user before work starts.

### Mode: decompose (requirements to issues)

Turn the goal into a requirement set, each requirement checkable, then into tracked issues at the project's own tracker, with a decision record where the breakdown embeds a lasting design choice. Capture the domain vocabulary once, in a shared context document, so the requirements read consistently. **Gate:** no requirement without a checkable acceptance criterion.

### Mode: interview (spec by questions)

1. Read what already exists first, and ask only what it leaves open. Ask the user one question at a time through the structured-inquiry channel per `rules/interactive-questions.md`, each with a recommended answer, starting with the one whose answer changes the design most, until the goal, the users, the constraints, and the acceptance criteria are clear. Ask also which details the user will look at when judging the result, and whether they want notes along the way or a list of decisions at the end. Where the field or the code is new to the user, name the choices they may not know they have.
2. **Fit the spec to the task.** A small change gets a few lines of goal and acceptance criteria; a complex project gets a full spec with scope, non-goals, risks, and open questions. Stop asking when further answers would not change the work, then sum up what was agreed for the user to correct.
3. **Existing work without a spec.** When the task changes existing code or material that has no spec, first distil one from what exists: read the code or material and its decision records, write down what it does and the standards it follows, confirm that with the user, and only then plan the change against that spec. For a large or outdated system, split it into isolated components and do this one component at a time. Keep the ideas and the behavior people rely on, and leave the accumulated workarounds and debt out of the distilled spec. Add the new requirements and the standards the new version follows, then design and build from that spec.
4. **Offer mockups early.** When a complex project has a user interface, offer `mockup` mode before the spec is frozen.
5. Hand the finished spec to `/plan-spec`. This mode writes no plan files itself.

### Mode: mockup

Route to `skills/ui-design/SKILL.md` with `--mockup`: several clickable mockups, the user picks one, and the chosen one becomes the front-end part of the spec.

### Mode: skills-first

For a procedure the user expects to repeat:

1. Define a pass/fail metric for the procedure's result before running it.
2. Gather teaching resources, as you would for a new colleague: the user's examples and past work, the field's published guides, reference documents, worked examples, videos or recordings with transcripts. Read them before the first run, cite each one the procedure relies on, and keep the list beside the skill so a later rerun learns from the same material.
3. Run the procedure and score it. When it fails, find which resource or step was missing, add it, and run again.
4. When it passes, save it as a skill in the project's own skills location, found per `rules/host-discovery.md`, and rerun it from the saved skill to confirm it still passes. With the `orchestration.auto_skill_building` setting (default `false`) on, a procedure that has passed its metric is saved without asking; with it off, the skill asks first. Where the harness saves skills by itself, let it, and check the saved skill instead of writing a second one.
5. Score later changes to the saved skill with `skills/eval-harness/SKILL.md` in its `skill` mode.

### Mode: restart

When work has drifted from its spec, or repeated fixes keep breaking something else, stop. Record what was learned (what failed, what held, which assumption was wrong) in a short note beside the work, set the drifted work aside where it can be recovered (a branch or a copy, never a deletion), and start again from the spec plus that note. **Gate:** the user confirms the restart.

### Mode: goal

Carry a spec file, or mission text, to a finish where every item is done or marked blocked with evidence. Read `references/goal-workflow.md` and follow it. The `/goal` command runs the same workflow; where a tool uses that name for itself, this mode is how the workflow is reached. **Gate:** it runs only when the user asked for it; a long run is never started on a guess.

### Spec chains

When the work runs as a chain of steps (spec, design, plan, build, verify), each step starts from the files the previous step wrote (`rules/stage-files.md`; `/plan` runs this chain for a whole project), in a fresh context (a new session or a separate agent with only those files), never from the memory of an earlier step's conversation. Each step writes its output to a file before the next starts.

### Self-Check (every mode)

A run of three or more steps appends one trace record per step as `rules/goal-plan-action.md` §3 describes, with the run id `<YYYY-MM-DD>-<slug>` (`goal-<slug>` in `goal` mode).

Run the project's own quality checks (lint, type check, tests, build, or the document's own checks) and the pre-emission gate per `rules/pre-emission-gate.md` against every output. Then run the built thing for real, the way its user meets it: launch the app or command, open the page in a browser or the app in a desktop session where the harness can drive one, or read the document as its reader would, and record what happened. Then sweep the dependents of whatever changed and update them in the same change.

## Arguments

- `[task or defect]` — the task to build or the defect to diagnose, in plain words.
- `--mode diagnose|check|slice|decompose|interview|mockup|skills-first|restart|goal` — the loop (default: chosen from the request).

## Return Contract

The mode's deliverable, plus the project-check results, the pre-emission gate result, and a single `## Recommended Next Step`:

| `--mode` | Deliverable |
|----------|-------------|
| `diagnose` | the root-cause fix and the passing minimized case |
| `check` | the change, with the observed failing run before it and the passing run after |
| `slice` | the slice set, each with acceptance criteria and a check |
| `decompose` | the requirement set, the tracked issues, and the decision record |
| `interview` | the spec, sized to the task, ready for `/plan-spec` |
| `mockup` | the chosen mockup and its place in the spec |
| `skills-first` | the metric, the scored runs, and the saved skill's path |
| `restart` | the lessons note, where the old work was kept, and the restart point |
| `goal` | the PASS/BLOCKED table with evidence per item, and the updated open items |

The same task and project state yield the same loop output per `rules/dynamism.md`.

## Foundational Stanzas

### Refusal & Escalation

REFUSE work beyond the build loops: name what was refused and the boundary crossed, and offer a way forward through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE a "fix" for a symptom when the debugging loop has not isolated the root cause, except a stopgap labelled temporary during a live failure; report the unfinished diagnosis instead. REFUSE to call a check passing when it was not first observed failing. REFUSE to delete drifted work in `restart`.

### Output Surface

Changes, checks, specs, and issue drafts land where the project keeps such work, found per `rules/host-discovery.md`, in the project's own domain language per `rules/operational-mandates.md` "Coherent Product". Planning notes stay under `<project-root>/.apothem/plans/`.

### New Files

A new file follows the project's own conventions, found per `rules/host-discovery.md`; the skill runs the project's own tools, never Apothem's.

### Structured Inquiry on Ambiguity

Unclear acceptance criteria, slice boundaries, reproduction steps, requirement scope, or a restart decision go to the structured-inquiry channel with a rationale, a recommendation, and a default pointer per `rules/interactive-questions.md`. NEVER invent a reproduction, a requirement, or an expected result.

## Recommended Next Step

**Run the chosen mode to its gate**, starting with `interview` when the task has no spec yet; then hand diagrams to `diagram-authoring` and the landing of the change to `surgical-guard`.

## Bindings

- **Drives →** ● Every build loop applied to a task or defect. ● The project's own checks at the Self-Check step. ◐ Specs handed to `/plan-spec`; mockups handed to `ui-design`; saved skills scored by `eval-harness`.
- **Satisfies →** ● `skills/README.md` registry row "dev-toolkit" (skills/ class). ● `rules/operational-mandates.md` ("Search Before Implement"; "Bottleneck-First Focus", root cause over symptom).
- **Established by ↑** ● `CLAUDE.md` Source Layout (skills/ folder-with-`SKILL.md` class). ● `CLAUDE.md` Ambiguity Handling (structured inquiry over invention). ● `rules/agnostic-posture.md` (no harness-specific defaults).
- **Gated by ←** ● The project's discovered checks (a missing one is reported). ● The per-mode gates (no fix before a confirmed hypothesis; no pass before an observed failure; no restart without the user's yes). ● The host's inquiry, edit, and shell tools.
- **Cross-bound with ↔** ↔ `rules/agent-orchestration.md` (parallel agents). ↔ `skills/diagram-authoring/SKILL.md` (diagrams). ↔ `skills/surgical-guard/SKILL.md` (this skill produces the change, that skill guards how it lands). ↔ `skills/ui-design/SKILL.md` (mockups). ↔ `skills/eval-harness/SKILL.md` (scoring saved skills). ↔ `skills/test-authoring/SKILL.md` (check-first detail). ↔ `skills/issue-lifecycle/SKILL.md` (one tracked issue end to end). ↔ `references/goal-workflow.md` and `commands/goal.md` (`goal` mode). ↔ `rules/goal-plan-action.md` (the trace `diagnose` reads).
