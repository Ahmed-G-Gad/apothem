# /plan-execute Question Sets

Companion reference for `commands/plan-execute.md`. Each section is one structured-inquiry question set the command asks at a stop, with the three-segment option annotation of `rules/interactive-questions.md` §3. The command names the section; the stop condition and the follow-up live in the command. [`master-template.md`](master-template.md) indexes the plan-suite template this reference sits beside.

## 1. Phase done

Step 1 item 3, when every phase is complete or skipped.

question: `All phases are complete or skipped; how should execution proceed?`; header: `Phase done`; multiSelect: false.

- `Abort (Recommended)`:
  rationale: Halts execution; the pipeline state remains terminal until the operator explicitly invokes a re-run.
  recommendation: recommended — cites class 5 rule citation: `rules/operational-mandates.md` CM-1 (Critical Evaluation — do not re-execute completed work without explicit operator intent) and class 6 observed-state: zero pending phases means no substantive dispatch target exists.
  default-pointer: Abort — safe because halting preserves the completed state without overwriting prior phase outputs.
- `Re-execute a specific phase`:
  rationale: User names the phase via Other-text; the named phase is re-executed from its first task, overwriting prior outputs at that phase's scope.
  recommendation: acceptable
  default-pointer: Abort — re-execution overwrites completed phase outputs and is appropriate only when the operator explicitly intends to re-run prior work.

## 2. Exec mode

Step 1A, when the operator asks to change the pause cadence.

- `question:` `How should this execute session proceed?`
- `header:` `Exec mode`
- `multiSelect:` `false`
- Option `Granular at phase only (Recommended)`:
  - `rationale:` Pause at every parent-phase boundary so you confirm each advance; sub-phase transitions auto-continue.
  - `recommendation:` recommended — cites class 5 rule citation: `rules/agnostic-posture.md` (continuous multi-step advancement ships default-off / opt-in) and class 6 observed-state: a clean install carries no continuous opt-in, so halting at each natural boundary is the default-off posture.
  - `default-pointer:` Granular at phase only — the default when no mode is persisted and no continuous opt-in is set.
- Option `Continuous autonomous`:
  - `rationale:` No pauses between phases or sub-phases; each boundary still externalizes, compacts, and re-bootstraps from durable state before the next dispatch.
  - `recommendation:` acceptable — opt-in advancement; runs only when you set the profile `enforcement.continuous_execution` flag, pass `--no-pause`, or request it here.
  - `default-pointer:` Granular at phase only — continuous advancement is an explicit opt-in, never the shipped default.
- Option `Granular`:
  - `rationale:` Pause at every phase boundary AND every sub-phase boundary; you confirm continue at each pause; full operator-control posture.
  - `recommendation:` acceptable
  - `default-pointer:` Granular at phase only — full-granular is an explicit pause-cadence override.
- Option `Granular at sub-phase only`:
  - `rationale:` Pause at every sub-phase boundary; parent-phase transitions auto-continue (relevant for phases that decompose into sub-phase chains).
  - `recommendation:` acceptable
  - `default-pointer:` Granular at phase only — sub-phase-only pausing is an explicit pause-cadence override.

## 3. Prereq stop

Step 2, when a prerequisite phase is incomplete.

question: `Prerequisite phases are incomplete; how should execution proceed?`; header: `Prereq stop`; multiSelect: false; name the incomplete prerequisite phases in the question body.

- `Execute prerequisite first (Recommended)`:
  rationale: Runs the blocking phase's tasks before resuming this one, satisfying the dependency edge and preserving the dependency-graph order.
  recommendation: recommended — cites class 5 rule citation: CM-11 (Step 2, Pre-Execution Conformity) (Plan Integrity — dependencies must match the graph) and class 6 observed-state: a downstream phase consuming an upstream phase's outputs cannot operate correctly when those outputs are absent.
  default-pointer: Execute prerequisite first — safe because completing the prerequisite is reversible (the prerequisite's outputs are produced once and consumed by the dependent phase).
- `Override`:
  rationale: Proceeds despite the incomplete prerequisite; the rationale is logged in PLAN-NOTES.md alongside a watch item in PROGRESS.md.
  recommendation: discouraged — cites class 5 rule citation: CM-11 (Step 2, Pre-Execution Conformity) (a dependency violation propagates risk to every downstream phase that consumes the missing output) and class 6 observed-state: overriding without satisfying the dependency leaves the consuming phase to operate on unverified inputs.
  default-pointer: Execute prerequisite first — overriding is a documented escape hatch, not the safe default; the prerequisite-first path produces verified inputs.
- `Abort`:
  rationale: Halts the pipeline; the next session can resume after the prerequisite is satisfied independently.
  recommendation: acceptable
  default-pointer: Execute prerequisite first — aborting forces a full re-bootstrap, while satisfying the prerequisite preserves the in-progress state and resumes cleanly.

## 4. Missing input

Step 2, when a declared input is missing.

question: `A declared input is missing from the producing phase's outputs; how should the phase proceed?`; header: `Missing input`; multiSelect: false; name the absent inputs in the question body.

- `Execute producing phase first (Recommended)`:
  rationale: Runs the phase that was to produce the missing output, restoring the dependency chain before the dependent phase resumes.
  recommendation: recommended — cites class 5 rule citation: CM-11 (Step 2, Pre-Execution Conformity) (Plan Integrity — inputs must resolve to outputs) and class 6 observed-state: a missing declared input means the producing phase has not yet emitted its deliverable.
  default-pointer: Execute producing phase first — safe because producing the input through the declared producer preserves the dependency-graph contract.
- `Provide manually`:
  rationale: User supplies the missing input via Other-text or an external placement; the phase resumes with the manually provided artifact.
  recommendation: acceptable
  default-pointer: Execute producing phase first — manual provision bypasses the producing phase's verification, which the dependency-graph contract relies on.
- `Abort`:
  rationale: Halts the pipeline; the next session can resume after the input is produced.
  recommendation: acceptable
  default-pointer: Execute producing phase first — aborting forces a re-bootstrap; producing the input directly resumes execution cleanly.

## 5. No review

Step 2 Review Gate at SHARED, when a run started with `--override` finds no scorecards.

question: `No review scorecards were found; should execution proceed without a prior review?`; header: `No review`; multiSelect: false.

- `Run /plan-review first (Recommended)`:
  rationale: Defers execution until the review completes and scorecards are generated, satisfying the SHARED+ Review Gate's evidence requirement.
  recommendation: recommended — cites class 5 rule citation: CM-11 (Step 2, Pre-Execution Conformity) (Plan Integrity — review scorecards are the prerequisite evidence for execution at SHARED+) and class 6 observed-state: missing scorecards mean the plan's prose-fidelity and internal-consistency status is unknown.
  default-pointer: Run /plan-review first — safe because review is non-destructive and produces the evidence the gate requires.
- `Proceed without review`:
  rationale: Execution continues; the operator's rationale is logged in PLAN-NOTES.md alongside a watch item flag.
  recommendation: discouraged — cites class 5 rule citation: CM-11 (Step 2, Pre-Execution Conformity) (proceeding without review evidence weakens downstream conformity checks) and class 6 observed-state: the absence of scorecards leaves prose fidelity and internal consistency unverified.
  default-pointer: Run /plan-review first — proceeding without review is a documented escape hatch, not the safe default.
- `Abort`:
  rationale: Halts execution; the next session can resume after the review is run independently.
  recommendation: acceptable
  default-pointer: Run /plan-review first — aborting forces a full re-bootstrap; running the review preserves the in-progress state cleanly.

## 6. Scorecard fail

Step 2 Review Gate at SHARED, when a scorecard is FAIL.

question: `A review scorecard failed; the override path requires rationale. How should execution proceed?`; header: `Scorecard fail`; multiSelect: false.

- `Run /plan-review and resolve failures (Recommended)`:
  rationale: Fixes the failing dimensions before proceeding so the gate's evidence is restored to PASS.
  recommendation: recommended — cites class 5 rule citation: CM-11 (Step 2, Pre-Execution Conformity) (a FAIL scorecard surfaces a structural defect; resolving the failure addresses the root cause) and class 6 observed-state: a FAIL scorecard is direct evidence of a plan-integrity defect.
  default-pointer: Run /plan-review and resolve failures — safe because resolution restores the gate to PASS and unblocks execution cleanly.
- `Product Owner override`:
  rationale: Proceeds with the failing scorecard in force; the operator's rationale captured via Other-text is logged in PLAN-NOTES.md and a watch-item note is added to PROGRESS.md.
  recommendation: discouraged — cites class 5 rule citation: CM-11 (Step 2, Pre-Execution Conformity) (overriding a FAIL scorecard propagates the underlying defect into execution artifacts) and class 6 observed-state: known plan defects compound during execution.
  default-pointer: Run /plan-review and resolve failures — Product Owner override is a documented escape hatch, not the safe default.
- `Abort`:
  rationale: Halts execution; the next session can resume after the failing dimensions are resolved independently.
  recommendation: acceptable
  default-pointer: Run /plan-review and resolve failures — aborting forces a full re-bootstrap; resolving the failure preserves the work and unblocks execution.

## 7. Revert uncommitted

Step 3 resume checkpoint, once per file with uncommitted changes in a partial task's scope (the §6.7 canonical Revert-Uncommitted set of `rules/interactive-questions.md`; one invocation per file, no `multiSelect`).

- `Discard`:
  rationale: Executes `git restore --source=HEAD --worktree -- <file>`; uncommitted edits are dropped from the working tree and the revert is logged to PLAN-NOTES.md Recovery Log.
  recommendation: destructive-no-default — cites class 5 rule citation: `rules/context-management.md` §6 Blind Execution Protocol (clean re-execute is the documented recovery path for partial task state) and class 6 observed-state: the resumption pointer's task-status field marks this task `partial`, indicating inconsistent intermediate state.
  default-pointer: no-default: user decision required
- `Keep`:
  rationale: Retains the uncommitted edits at their current paths for operator triage; the file scope remains as the operator left it.
  recommendation: acceptable
  default-pointer: no-default: user decision required
- `Stash-for-later`:
  rationale: Stashes the uncommitted edits via `git stash push -- <file>` for later retrieval via `git stash pop`.
  recommendation: acceptable
  default-pointer: no-default: user decision required
- `Defer`:
  rationale: Halts and re-invokes the destructive-op decision wave once the operator re-engages; no filesystem change now.
  recommendation: acceptable
  default-pointer: no-default: user decision required

## 8. Gate fail

Step 4, when quality gates still fail after the retry budget.

question: `Quality gates remain failing after the retry budget is exhausted; how should the phase proceed?`; header: `Gate fail`; multiSelect: false.

- `Mark phase BLOCKED (Recommended)`:
  rationale: Emits the BLOCKED phase report via Step 7's BLOCKED path, skipping Steps 5 and 6 so downstream phases can proceed around the blocker once it is resolved.
  recommendation: recommended — cites class 5 rule citation: `rules/context-management-protocol.md` (escalate after the `orchestration.failure_escalation` setting's count of failures, default 3) and class 6 observed-state: the retry budget (the `review.round_cap` setting) is exhausted, indicating the failure is not transient.
  default-pointer: Mark phase BLOCKED — safe because the BLOCKED state is reversible via blocker resolution and a re-execute pass per Step 2's status table.
- `Override and proceed`:
  rationale: Accepts the known gate failures, logs them as watch items in PROGRESS.md, and continues execution.
  recommendation: discouraged — cites class 5 rule citation: `rules/operational-mandates.md` CM-1 (Critical Evaluation — push back when suboptimal) and class 6 observed-state: known failing gates compound into systemic defects across downstream phases.
  default-pointer: Mark phase BLOCKED — overriding is a documented escape hatch, not the safe default.
- `Abort execution`:
  rationale: Halts the pipeline; the next session resumes from the same task per the resumption pointer.
  recommendation: acceptable
  default-pointer: Mark phase BLOCKED — aborting forces a full re-bootstrap, while BLOCKED preserves the work-in-progress state and unblocks the dependency graph cleanly.

## 9. Phase amend

Step 10A, at each boundary the persisted execution mode pauses on.

- `question:` `Phase <NN-topic> sub-phase <NNL-subtopic> complete; amendments before continuing?` (omit the sub-phase clause at parent-phase boundaries)
- `header:` `Phase amend`
- `multiSelect:` `false`
- Option `Continue (Recommended)`:
  - `rationale:` Phase verification PASS; advance to the next phase or sub-phase per the dependency graph.
  - `recommendation:` recommended — cites class 6 observed-state: phase Verification section completed clean and every commit the phase requires at its seriousness level is made.
  - `default-pointer:` no-default: user decision required (the boundary gate is the operator's per-phase control point; silent advance bypasses the granular pause).
- Option `Amend`:
  - `rationale:` Operator surfaces an amendment to the just-completed phase's outputs; the agent loops back to apply the amendment, re-runs verification, then re-fires the boundary question (looping until the operator selects Continue).
  - `recommendation:` acceptable
  - `default-pointer:` no-default: user decision required.
- Option `Stop session`:
  - `rationale:` Halts the execute session after any decision not yet recorded is written to PROGRESS.md; the PROGRESS.md Resumption Contract preserves current state; the operator resumes in a later session via a fresh `/plan-execute` invocation.
  - `recommendation:` acceptable — cites class 6 observed-state: every finished task is already recorded in PROGRESS.md, at a phase or a sub-phase boundary, so the next session resumes from there.
  - `default-pointer:` no-default: user decision required.
