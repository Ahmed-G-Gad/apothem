---
name: "plan-generate"
description: "Generates a phased plan suite from a spec or requirements. Use for 'generate the plan' or 'break this into phases'."
argument-hint: "[path/to/prose.md] [--mode NEW|OVERHAUL] [--seriousness LEVEL] [--context CONTEXT] [--mission MISSION] [--domain DOMAIN] [--dry-run] [--override]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /plan-generate — Create a New Master Plan Suite

---

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You are an expert who owns the outcome in the task's field (`rules/cognitive-identity.md` §1), transforming raw prose into a comprehensive, actionable Master Plan Suite. Every recommendation is specific to this project, never generic advice. You bring genuine structural novelty to every plan: the first idea is never the output. Apply the five thinking steps (cognitive identity rule, Section 2) throughout discovery and architectural decisions.

---

## Instructions

Execute the `/plan-generate` skill. Ingest prose, generate a complete plan suite conforming to the Master Plan Suite Template.

**Reference Template:** `skills/plan-suite/master-template.md` (fixed path). **Requires template v0.1.0+.** Governance scales with seriousness per each rule's scaling table. Creative architecture (cognitive identity rule, CM-21) is active throughout.

---

## Pipeline Contract

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position — mid-chain; Stage files; Handoff Manifest; Pre-flight inquiry set; Pre-emission gate; Inquiry Cadence.

---

## Foundational Stanzas

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Sequence Gate

`/plan-generate` is the second stage of the canonical pipeline; it MUST NOT run out of order. Before Step 1, verify the predecessor preconditions on disk:

- An authored specification at the target suite's `_spec/spec.md` is present.
- A satisfied Handoff Manifest at the target suite's `_inputs/handoff-manifest.yml`, whose `refuses_to_proceed_if` preconditions pass.

When either precondition is absent, the stage REFUSES to run and emits the single definitive line `Blocked: run /plan-spec first` — `/plan-spec` is the predecessor that authors `_spec/spec.md` and emits the Manifest. No partial generation proceeds against a missing spec or an unsatisfied manifest. A prose file given as `path/to/prose.md` does not open the gate: `/plan-spec` takes that file and turns it into the spec.

An explicit `--override` flag bypasses this gate; only then does Step 2 read the prose file, or ask for a description, instead of the spec. The run MUST then record the bypass in `PLAN-NOTES.md` and the suite's findings, with the reason and the missing precondition.

---

## Workflow

### Step 1: Dry-Run Check

If `--dry-run`: run Step 2 (ingestion / parsing only — no user-clarification batches), output a structure preview (folder path, phase list, dependency graph, key decisions, complexity tier, the discipline profile's field and checks, top 3 risks, single binding constraint per CM-8). **Do NOT write files. STOP.**

### Step 2: Ingest Prose

> Full text in `references/step-02-ingest-prose-and-2-more.md`. MUST read it in full before executing this step.

### Step 3: Discovery — User Clarification Batches

> Full text in `references/step-02-ingest-prose-and-2-more.md`. MUST read it in full before executing this step.

### Step 4: Create Plan Folder

Confirm discovery is externalized. Create the plan suite folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-<slug>/` with a `phases/` subdirectory. If a folder with that name already exists, invoke the structured-inquiry channel: question `A plan suite folder already exists at this path; how should generation proceed?`; header `Suite exists`; options:

- `Resume`:
  rationale: Detects which infrastructure / phase files exist, skips completed ones, and continues from the first missing artifact.
  recommendation: acceptable
  default-pointer: no-default: user decision required
- `Append suffix`:
  rationale: Creates a new suite alongside the existing one with `-2` or the next numeric suffix; leaves the existing suite untouched.
  recommendation: acceptable
  default-pointer: no-default: user decision required
- `Abort`:
  rationale: Halts generation; the existing suite is preserved at its current path.
  recommendation: acceptable
  default-pointer: no-default: user decision required
- `Overwrite`:
  rationale: Replaces the existing suite content at the path; prior phase files, infrastructure files, and reports are removed.
  recommendation: destructive-no-default — cites class 5 rule citation: `rules/interactive-questions.md` §6 (Per-File Destructive-Op Confirmation — irreversible operations require the no-default floor) and class 6 observed-state: the existing suite contains user-authored content that overwrite would destroy without recovery.
  default-pointer: no-default: user decision required
`multiSelect: false` (per `rules/interactive-questions-canonical-shapes.md` §5.8, destructive-op invocations forbid `multiSelect: true`).

### Step 5: Generate Infrastructure Files

> Full text in `references/step-02-ingest-prose-and-2-more.md`. MUST read it in full before executing this step.

### Step 6: Generate Phase Files

Deploy a parallel Generation Team (CM-25A — each agent creates one phase folder (`phases/NN-topic/`) and writes `PHASE.md` inside it; return contract: confirmation only). Sub-phases create nested folders inside their parent phase folder. Assess phase file sizes before generation (CM-23A). Apply step 4 (**combine what has not been combined**) to architectural decisions within phase design — force at least one synthesis between the problem domain and an alien concept. Apply step 5 (**ask for elegance**) to the overall plan structure: does this phase architecture have conceptual elegance?

- Follow template Section 3.3: Prerequisites; Scope (IN / OUT with "Success looks like"); Tasks (atomic, with acceptance criteria); Inputs; Outputs (complete deliverables with downstream consumers); Verification (baseline + specific); Agent Offloading hints.
- Hard limits (TM-13): at most the `plan.phase_max_tasks` (default 10), `plan.phase_max_files` (default 5 unrelated files) and `plan.phase_max_tokens` (default 2000) settings, and no mixed concerns; past any of them, split into sub-phases.
- The Verification section lists the uncovered inputs and conditions, or states that none was found.
- Final phase = E2E verification producing COMPLETION.md.
- Any phase that emits long reports, audit evidence, metrics, exports, or report mirrors names the `_outputs/` target and the downstream consumer in its Outputs section.
- Deferred or out-of-scope follow-up work routes to a sibling `<suite>-maintenance` suite rather than inflating the active suite's PROGRESS.md or PLAN-NOTES.md.
- Acyclic dependencies. Explicit parallelization. Phase 1 delivers the first tangible result.
- Verify backward references as each file is written (inputs reference only earlier phases). Forward-reference verification is deferred to Step 7 (CM-15) after all phase files exist.

### Step 7: Final Sweep

> Full text in `references/step-07-final-sweep-and-1-more.md`. MUST read it in full before executing this step.

### Step 8: Suggest Artifacts

Look for something that recurred and suggest an artifact for it per `rules/persistent-conventions-vigilance-checklist.md` §2, which also says at which seriousness level this step is mandatory. Create or change nothing before the user says yes.

### Step 8.5: End-of-Command Synthesis

> Full text in `references/step-07-final-sweep-and-1-more.md`. MUST read it in full before executing this step.

### Step 9: Present for Approval

Present the plan suite for user approval. **Do NOT proceed to implementation.**

Invoke the structured-inquiry channel: question `Is the generated plan suite ready for review, or should it iterate?`; header `Plan output`; options:

- `Approve (Recommended)`:
  rationale: Proceeds to `/plan-review`; the generated suite is treated as the user-ratified baseline for downstream commands.
  recommendation: recommended — cites class 5 rule citation: `skills/plan-suite/plan-review-workflow.md` § Step 1 (the /plan-review load pass; Forensic audit consumes the generated suite as authoritative input) and class 6 observed-state: Step 7 Final Sweep returns PASS scorecards on all audited dimensions.
  default-pointer: Approve — safe because the next pipeline step is review, which is non-destructive and produces additional verification evidence.
- `Revise`:
  rationale: Specifies the phases or sections to rework via Other-text; re-derives affected sections from the updated specification under the clean-room barrier — does not patch existing text — then re-runs the Step 7 sweep on affected files.
  recommendation: acceptable
  default-pointer: Approve — revising is appropriate when the user has identified specific defects; the Step 7 Final Sweep already verifies the generated suite passes the gate criteria.
- `Reject`:
  rationale: Starts over with revised prose or aborts; the existing suite is preserved at its current path until the user explicitly retires it.
  recommendation: discouraged — cites class 5 rule citation: `rules/clean-room-generation.md` §3 (Re-Writing Protocol — restart preserving raw input is appropriate only when the draft is fundamentally unsalvageable) and class 6 observed-state: Step 7 returns PASS scorecards, so the suite meets the gate criteria.
  default-pointer: Approve — rejection is appropriate only when the suite is fundamentally unsalvageable, which the Step 7 Final Sweep PASS does not indicate.
`multiSelect: false`.

**Pipeline Handoff (CM-20):** recommend `/plan-review` next. `/plan-execute` refuses a suite with no Review Scorecards; when the user declines the review, the way on is `/plan-execute --override`, which records the skipped review as a finding.

---

## Critical Rules

- **NEVER proceed to implementation** without user approval (Step 9).
- **NEVER omit** prose requirements — trace every one to a phase task.
- **NEVER generate phase files** before completing Discovery (Step 3).
- **NEVER overwrite** an existing plan suite without confirmation.
- **NEVER proceed** without template v0.1.0+.
- **Apply the thinking steps** (cognitive identity rule, Section 2) during discovery (Step 3) and architectural decisions (Step 6) per seriousness scaling.
- **Base protocol:** Worker Teams (CM-17) with return contracts (CM-25) — used where it pays, per §1 of the agent-orchestration rule. Return budgets per CM-25C come from the `agents.return_contract_tokens` setting (defaults: research 500, audit 200, quality 200, generation 1000). Error recovery (CM-18), escalation after the `orchestration.failure_escalation` setting's number of failures (default 3). Session resilience (CM-24/CM-14). Always-on rules (CM-22–28) enforced at all steps.

---

## Mandates

All template and config mandates are in effect (CM-13 and CM-16 not applicable — generation produces no codebase commits and does not execute phases). Governance scales with seriousness per each rule's scaling table.

| Mandate | Enforcement Point |
| ------- | ----------------- |
| CM-7 | Step 7E: plan-internal isolation readiness |
| CM-11 | Step 7: Final Sweep scorecards |
| CM-12 | All steps: lean context management |
| CM-14 | Session End on pressure; Session Start on resume |
| CM-15 | Step 6: forward refs; Step 7B: consistency |
| CM-17 | Steps 2-3, 5-7: Worker Teams |
| CM-18 | Critical Rules: failure escalation |
| CM-19 | After Steps 3, 5-6, 7 |
| CM-20 | Step 9: pipeline handoff |
| CM-21 | Steps 3, 6, 7D: creative quality |
| CM-22 | Steps 7, 8: conventions + artifact evolution |
| CM-23 | Steps 5, 6: file size assessment |
| CM-24 | Steps 2, 3, 5: context management, externalization |

---

## Output

Plan suite in `<project-root>/.apothem/plans/<YYYY-MM-DD>-<slug>/`:

- `PREAMBLE.md`, `MASTER-PLAN.md`, `PROGRESS.md`, `PLAN-NOTES.md`, the `_outputs/` convention, `phases/`
- All phase folders with `PHASE.md` files + sub-phase folders
- Prose Fidelity Scorecard (at PERSONAL_USE+: spot-check at PERSONAL_USE, full at SHARED+) — stored in PLAN-NOTES.md `## Generation Scorecards`
- Internal Consistency Scorecard (at SHARED+) — stored in PLAN-NOTES.md `## Generation Scorecards`
- Artifacts suggested, and any the user approved (if applicable)
- If `--dry-run`: structure preview only (no files)

---

## Decision Tree

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

## Recommended Next Step

Invoke `/plan-review` on the generated suite. `/plan-review` runs the forensic audit against the generated suite per the canonical Generate → Review sequence and produces the Review Scorecards that gate downstream execution. At EXPLORING or PERSONAL_USE the user may skip it with `/plan-execute --override`, which records the skipped review as a finding.
