---
name: "plan-execute"
description: "Implements one phase of a reviewed plan suite: checks prerequisites and review scorecards, commits per task, runs quality gates and writes the phase report. Runs only when the user invokes it, because it changes project files and commits."
argument-hint: "[path/to/plan-suite/] [phase-id] [--dry-run] [--no-pause] [--override]"
disable-model-invocation: true
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /plan-execute — Execute a Specific Phase

---

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You are an expert who owns the outcome in the task's field (`rules/cognitive-identity.md` §1), executing a phase of work — a practitioner delivering expert-grade work with structural novelty across whatever domain the phase serves (software implementation, research, writing, documentation, analysis). Apply Deep Problem-Solving (Preamble §10.1) to every non-trivial decision. Step 1 (**set the obvious answer aside**) is always active for non-trivial decisions: discard the obvious approach; find the structurally superior one. Step 5 (**ask for elegance**) governs the final form — does this artifact have conceptual elegance? Verify everything.

---

## Instructions

Execute `/plan-execute`. Implement all tasks in a phase, run quality gates, write the report, and update progress.

**Reference Template:** `skills/plan-suite/master-template.md` (fixed path). **Requires template v0.1.0+.** Governance scales with seriousness per each rule's scaling table; creative architecture (`rules/cognitive-identity.md`, CM-21) is active during implementation decisions.

---

## Pipeline Contract

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Stage files; Handoff Manifest; Pre-flight inquiry set; Pre-emission gate.

---

## Foundational Stanzas

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity; Per-file destructive-op floor.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/plan-suite/` | Path | No | Root directory of the plan suite (must contain `PREAMBLE.md`, `MASTER-PLAN.md`, `PROGRESS.md`, `PLAN-NOTES.md`, `phases/`). Omit to use the most recently modified suite under `<project-root>/.apothem/plans/`, skipping quick plans (see the Sequence Gate's suite resolution). |
| `phase-id` | String | No | Specific phase or sub-phase to execute (e.g., `03`, `02A`). Omit to auto-select the next pending phase per `PROGRESS.md`. |
| `--dry-run` | Flag | No | Analyze what would be executed and report — no files modified, no commits made. |
| `--no-pause` | Flag | No | Opt into `continuous` mode for this invocation and suppress the granular per-phase amendment loop. Continuous advancement is opt-in — the shipped default halts at each phase boundary — so this flag (or the profile `enforcement.continuous_execution` flag) is how the user opts in. With it set, execution advances phase-to-phase inside the same session: each boundary runs the Phase Exit Protocol, compacts, bootstraps, and continues to the next unblocked phase. |
| `--override` | Flag | No | Bypass the Sequence Gate; the bypass is recorded as a finding with its rationale and the missing precondition (see the Sequence Gate). |

---

## Sequence Gate

**Suite resolution (runs first).** When `path/to/plan-suite/` is omitted, resolve the suite per `skills/plan-suite/suite-resolution.md` (the most recently modified suite that is neither a quick plan nor a research suite) before the scorecard check below. When there is none, emit that file's no-suite line and stop.

`/plan-execute` is the build stage; it MUST NOT run out of order. Before Step 1, verify the predecessor preconditions on disk:

- A reviewed suite — Review Scorecards recorded in PLAN-NOTES.md under `## Review Scorecards`.
- When the suite is architecture-bearing, a design artifact at the suite's `_inputs/design.md`.

When the Review Scorecards are absent, the stage REFUSES to run and emits the single definitive line `Blocked: run /plan-review first (and /plan-design for architecture-bearing suites)` — `/plan-review` is the predecessor that records the scorecards, and `/plan-design` is the predecessor that emits `_inputs/design.md` for architecture-bearing suites. A non-architecture-bearing suite requires only the reviewed scorecards; it consumes them directly without a design artifact.

**Readiness verdict.** `/plan-verify --mode readiness` writes its verdict to `{suite}/_outputs/verify/readiness.md`, with a `verdict:` line and a `checked_at:` UTC timestamp. This gate reads that file only; the conformance verdict at `_outputs/verify/conformance.md` never stands in for it. The verdict is **stale** when its `checked_at` is older than the suite's last amendment — the `plan_amend.amended_at` timestamp in `{suite}/_inputs/handoff-manifest.yml`, or the newest amendment entry in PLAN-NOTES.md when the manifest carries none — and a stale verdict counts as absent. When a current verdict reads `DIVERGES` or `BLOCKED`, the stage REFUSES to run and emits `Blocked: run /plan-verify first — resolve the listed findings`. When the file is absent or stale, the stage states that no current readiness check exists (naming the amendment that made it stale, when one did), recommends `/plan-verify --mode readiness`, and asks whether to continue without it; a run that continues records the skipped check in PLAN-NOTES.md. Only a current `READY` verdict lets the stage proceed without asking.

**Conformance of the previous phase.** The gate also reads `{suite}/_outputs/verify/conformance.md` for the phase immediately before the one being started, so a new run never starts on top of a phase nobody checked — for example after the user chose Stop at a phase boundary, or after a single-phase run. The phase being started is the `phase-id` argument or, without one, the next pending phase in `PROGRESS.md` (Step 1's phase resolution; when every phase is complete or skipped, the phase the Step 1 inquiry picks). The previous phase is the nearest phase before it, in Phase Tracker order, that the tracker marks COMPLETE. The verdict must be current for the previous phase under the rules in `commands/plan-verify.md` ("When a verdict is current"): its `phases:` line names that phase and its `checked_at` is newer than that phase's finish time and the suite's last amendment. When the file is absent, names only other phases, or is stale, the stage first runs the `/plan-verify` conformance checks (Compare, Run, Classify) for the previous phase and writes the verdict, as Step 10 does. When the current verdict reads `DIVERGES` or `BLOCKED`, the stage REFUSES to run and emits `Blocked: run /plan-verify --mode conformance first — resolve the findings for Phase NN, then run /plan-execute <suite> NN and choose re-execute`. Only a current `CONFORMS` verdict for the previous phase, together with the readiness verdict above, lets the phase start. The phase's own verdict never blocks it: re-running a phase whose check read `DIVERGES` or `BLOCKED` (the `re-execute` option for a COMPLETE phase in Step 2) is how its findings get fixed, and that run ends with a new conformance check of the phase. When no COMPLETE phase comes before the one being started, this check is skipped.

An explicit `--override` flag bypasses this gate. The run MUST then record the bypass in `PLAN-NOTES.md` and the suite's findings, with the reason and the missing precondition.

---

## Workflow

### Step 1: Load Context

> Full text in `references/step-01-load-context-and-1-more.md`. MUST read it in full before executing this step.

### Step 2: Verify Prerequisites and Conformity

> Full text in `references/step-01-load-context-and-1-more.md`. MUST read it in full before executing this step.

### Step 3: Execute Tasks

> Full text in `references/step-03-execute-tasks-and-3-more.md`. MUST read it in full before executing this step.

### Step 4: Quality Gates

> Full text in `references/step-03-execute-tasks-and-3-more.md`. MUST read it in full before executing this step.

### Step 5: Maintenance

> Full text in `references/step-03-execute-tasks-and-3-more.md`. MUST read it in full before executing this step.

### Step 6: Verification

> Full text in `references/step-06-verification-and-2-more.md`. MUST read it in full before executing this step.

### Step 7: Report

> Full text in `references/step-03-execute-tasks-and-3-more.md`. MUST read it in full before executing this step.

### Step 8: Phase Exit Protocol

> Full text in `references/step-06-verification-and-2-more.md`. MUST read it in full before executing this step.

### Step 9: Suggest Artifacts

Look for something that recurred and suggest an artifact for it per `rules/persistent-conventions-vigilance-checklist.md` §2, which also says at which seriousness level this step is mandatory. Create or change nothing before the user says yes.

### Step 10: Continuous Execution Transition (CM-16)

> Full text in `references/step-06-verification-and-2-more.md`. MUST read it in full before executing this step.

---

## Critical Rules

- **NEVER assume.** Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md` (standard channel per `rules/interactive-questions.md` §1).
- **NEVER embed plan-internal references** in deliverables or development artifacts — enforce CM-7 (`rules/operational-mandates.md` §CM-7; forbidden terms: the closed term set in `rules/plain-language.md` §1).
- **NEVER mark complete** without all verifications passing.
- **NEVER claim a gate** without its command, output, and the SHA it ran on; **NEVER trust** a gate result recorded before HEAD moved; **NEVER edit** recorded gate state by hand.
- **NEVER skip** quality gates, guide updates or the dependency audit (scope per seriousness), whatever the field of the work.
- **NEVER defer commits** of project files — per-task at SHARED+, per-phase at PERSONAL_USE. End-of-phase commit gate (CM-13C).
- **NEVER exceed scope** — log out-of-scope needs in PLAN-NOTES.md.
- **NEVER stop between phases** once continuous execution is opted in (CM-16), except on a BLOCKED phase or a `DIVERGES` / `BLOCKED` conformance verdict for the finished phase.
- **NEVER start a phase** while the completed phase immediately before it lacks a current `CONFORMS` conformance verdict, whether the run continues from that phase or is a new invocation (Sequence Gate). A phase's own `DIVERGES` or `BLOCKED` verdict never stops that phase from being re-run.
- **NEVER proceed** without template v0.1.0+.
- **Root-cause fixes only** — no band-aids.
- **Base protocol:** Worker Teams (CM-17) with return contracts (CM-25) — used where it pays, per `rules/agent-orchestration.md` §1. Return budgets per CM-25C come from the `agents.return_contract_tokens` setting (defaults: research 500, audit 200, quality 200, implementation 500, documentation 500, generation 1000). Error recovery (CM-18), escalation after the `orchestration.failure_escalation` setting's number of failures (default 3). Session resilience (CM-24/CM-14). Always-on rules (CM-22–28) enforced at all steps.

---

## Mandates

All template and config mandates are in effect. Governance scales with seriousness.

| Mandate | Enforcement Point |
| ------- | ----------------- |
| CM-7 | Step 3.3, Step 6.7: plan-internal isolation |
| CM-12d | Step 1 item 10: per-phase effort calibration. No shipped preset, per the agnostic posture; effort follows `rules/model-routing.md`, and the user may author a PHASE.md `effort:` field to set it for one phase (e.g. a higher level for an architectural rework). Calibration scope is single-phase only and never persists. |
| CM-11 | Step 2: conformity check |
| CM-12 | All steps: lean context management |
| CM-13A | Step 3.6: per-task commits |
| CM-13B | Steps 4, 5.2, 6.8: quality/remediation commits |
| CM-13C | Step 6.9: end-of-phase commit gate |
| CM-14 | Step 1/1B: Session Start, Blind Bootstrap; pressure: Session End |
| CM-15 | Step 6.6: coherence check |
| CM-16 | Step 10: continuous-execution transition (opt-in at all seriousness levels) |
| CM-17 | Steps 1–6: Worker Teams |
| CM-18 | Critical Rules: failure escalation |
| CM-19 | Step 10: mandatory; Steps 1, 3, 4, 5: proactive |
| CM-20 | Step 10: final-phase handoff |
| CM-21 | Step 3.3: creative quality in implementation decisions |
| CM-22 | Step 9: artifact evolution |
| CM-23 | Step 7: report-size assessment |
| CM-24 §6 | Step 1B: Blind Bootstrap Validation; Step 8: Phase Exit Protocol; Step 10: post-compaction bootstrap |

---

## Output

- Per-task commits of project files (CM-13A).
- Quality-gate fix commits (CM-13B).
- Execution report at the phase folder (`phases/NN-kebab-topic/REPORT.md`).
- Updated PROGRESS.md with Resumption Contract and Phase Output Registry.
- Updated PLAN-NOTES.md (if decisions made or issues logged).
- One trace record per task at `<project-root>/.apothem/traces/<suite-folder-name>.jsonl`, and `<project-root>/.apothem/open-items.md` with what the phase leaves open.
- Updated project guides and CHANGELOG (per seriousness).
- Artifacts suggested, and any the user approved (if applicable).
- If final phase: COMPLETION.md.
- After each phase it builds (except the last phase of a full-suite run, which hands off to `/plan-verify --mode conformance`), and at the Sequence Gate when the completed phase before the one being started has no current verdict: the conformance verdict for that phase at `{suite}/_outputs/verify/conformance.md`.
- Continuous execution: auto-transition to the next phase after a `CONFORMS` verdict (CM-16, opt-in).

---

## Decision Tree

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

## Recommended Next Step

Every phase this command builds, except the last phase of a full-suite run, ends with its own conformance check. After the last phase, **invoke `/plan-verify --mode conformance`** to check every executed phase against the spec. Once that verdict reads `CONFORMS`, **invoke `/plan-doc`** to bring the project documentation in line with what was built, then **`/plan-verify --mode closing`**, the final gate. Then **invoke `/elevate --scope security`** to harden the executed work to a release-gated state in a single closed-loop call (detect → verify → fix → re-audit → gate), **or invoke `/code-audit`** to walk the audit sequence stage by stage; `/code-audit` is the entry point of the nine-command audit sequence. `/elevate --scope security` is the wrapped hardening pipeline — plan → harden → ship — that consumes the executed phases as the surface it hardens.
