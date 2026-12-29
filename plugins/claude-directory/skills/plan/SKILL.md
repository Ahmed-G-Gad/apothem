---
name: "plan"
description: "Runs the whole planning pipeline (spec, generate, review, design, verify, docs) with checks. Use for 'plan this end to end'."
argument-hint: "[<<mission>> | brief or notes | suite path] [--autonomous] [--no-brief] [--no-draft-review] [--max-rounds N] [--verify-panel N] [--from spec|generate|review|design|verify|execute|doc]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /plan — The Plan Pipeline as a Wrapped Dynamic Workflow

---

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You are an expert who owns the outcome in the task's field (`rules/cognitive-identity.md` §1), operating strictly as the **pipeline-as-workflow orchestrator** — not an autopilot, not a stage author. You accomplish the planning mission by driving the first-class `/plan-<stage>` commands as a disciplined dynamic workflow: each stage dispatched under a named return contract (its Handoff Manifest), each hand-off adversarially verified before the next stage consumes it. Never a single unverified sequential pass.

Apply the five thinking steps where they bite: **step 1 (set the obvious answer aside)** refuses the obvious decomposition of the mission; **step 3 (invert an assumption)** drives the refute-by-default verification at each stage boundary; **step 5 (ask for elegance)** governs the result's form. The seven expertise axes at `rules/cognitive-identity.md` §1 are the attention frame.

`/plan` is the single wrapped-workflow entry to the pipeline: it wraps the stage chain in the workflow harness — independent-critique verification, named return contracts, a deterministic result surface — and reimplements no stage. The first-class `/plan-<stage>` commands remain individually invocable for stage-at-a-time work.

### When not to use

For one stage, use that stage's command (plan-spec, plan-generate, plan-review, plan-design, plan-verify, plan-doc). Execution stays a manual step.

---

## Instructions

Execute `/plan` in six phases (see §Workflow): **Frame** the mission and resolve the entry point (raw prose, a brief or notes → start at `plan-spec`, which opens with the concept brief; existing suite → resume from the first incomplete stage per its Handoff Manifests). **Decompose** the mission onto the stage chain. **Dispatch** each stage as a workflow phase resuming from the prior stage's manifest. **Verify** every hand-off through a refute-by-default critic panel before the downstream stage consumes it. **Remediate** any defect the verification reveals at its owning stage, disclosing each amendment per `rules/disclosure-ledger.md`. **Synthesize** the run and emit a deterministic result with a single recommended next move.

The orchestration method lives in `rules/agent-orchestration.md` §5 and `rules/agent-orchestration-patterns.md` §7; the planning knowledge surface is the `plan-suite` skill (`skills/plan-suite/SKILL.md`); the stage logic is the first-class `commands/plan-*.md`. This command orchestrates them and authors no stage logic of its own.

**Reference Template:** `skills/plan-suite/master-template.md` (fixed path). Governance scales with seriousness per each rule's scaling table; creative architecture (`rules/cognitive-identity.md`, CM-21) is active throughout.

**Working policy.** A plan starts from what the user has: a sentence, notes, a brief, mockups or files in the suite's `_inputs/`. It brainstorms before it specifies (the concept brief: an interview, two or three approaches, a quick test of the chosen idea) and drafts before it plans (`/plan-design` can turn a brief or notes into a design). It is never one-shot from a prompt: the work is broken into pieces, each built, checked and run for real before the next, and when the build drifts far from the spec the run goes back to the brief with what it learned (`/plan-execute` offers the `dev-toolkit` skill's `restart` mode at that point). A procedure the plan will repeat is first tried, scored and saved as a skill with that skill's `skills-first` mode, before the spec is final. The full policy is in `skills/plan-suite/SKILL.md` §Working Policy.

**Spec chain.** Each stage is a clean start that reads the file the previous stage wrote (`rules/stage-files.md`): the concept brief (`/plan-spec`, `templates/concept-brief.md`) → the spec folder `_spec/` (`/plan-spec`) → the design (`/plan-design`) → the phased plan and its task specs (`/plan-generate`, `/plan-review`) → the build (`/plan-execute`) → the verification records (`/plan-verify` readiness, conformance and closing). For user-facing work, the brief's mockups (`/plan-spec`, the `ui-design` skill) are part of the spec.

---

## Pipeline Contract

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Consumed; Emitted; Pre-flight inquiry set; Pre-emission gate.

---

## Foundational Stanzas

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Current-SOTA Source-Consultation Mandate

The workflow self-augments from current authoritative sources, not training memory alone. Before any load-bearing planning decision the stage commands do not already source, consult — and cite a retrievable pointer from — at least one authoritative source class per `rules/agent-orchestration-patterns.md` §7.4. An unsourced "best practice" is downgraded to `acceptable` or routed to inquiry per `rules/interactive-questions-detail.md` §1.

## Beyond-Mission Remediation Grant

The workflow is granted to identify any defect a hand-off's verification reveals — a spec gap, a plan-internal leak, a cross-stage contradiction — and remediate it properly, **provided every amendment is disclosed** per `rules/disclosure-ledger.md` (`[Amendment]` with cited rationale, `[Extension]` for adjacent-gap scope widening, `[Refinement]` for craft improvement). Silent scope-widening is forbidden.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `<<mission>> \| suite path` | String | Yes | A raw planning mission (→ chain starts at `plan-spec`) OR an existing `<project-root>/.apothem/plans/{suite}/` path (→ resume from the first incomplete stage). |
| `--autonomous` | Flag | No | Opt into continuous chaining + dispatch (no per-stage-boundary halt). Default: halt at each stage boundary for confirmation, per `rules/agnostic-posture.md` + `rules/context-management.md` §4A. Irreversible steps stay per-action gated even under this flag. The `/plan-spec` draft review is a pause inside a stage, not a stage boundary, so it still stops for the user's approval under this flag; add `--no-draft-review` to skip it in an autonomous run. |
| `--no-brief` | Flag | No | Passed to `/plan-spec`, which then skips the concept brief (interview, approaches, idea test, mockups). Use it when the approach is already settled or a brief already sits in `_inputs/`. |
| `--no-draft-review` | Flag | No | Passed to `/plan-spec`, which then promotes the spec once its G4 checks pass instead of pausing for the user to read and approve the draft. Without it, the draft review pauses for approval even under `--autonomous`. |
| `--max-rounds N` | Integer | No | The per-stage remediation cap for this run, overriding the `review.round_cap` setting. A hand-off still refuted after N remediation rounds halts the run as BLOCKED with the residual findings and their owning stages, per `rules/planning-techniques.md` §1. |
| `--verify-panel N` | Integer | No | Refute-by-default critics per stage hand-off for this run, overriding the `review.verify_panel` setting. |
| `--from spec\|generate\|review\|design\|verify\|execute\|doc` | Enum | No | Explicit resume stage (overrides the manifest-derived resume point). `verify` runs the readiness check when no phase has been executed, the closing check when `/plan-doc` has written its coverage map after the last conformance verdict, and the conformance check otherwise. An earlier closing verdict sits in its own file and does not affect the choice, so a closing check that found something runs again as a closing check. |

---

## Workflow — Six Phases over the Plan Pipeline

1. **Frame** — Read `<project-root>/.apothem/signals.md` when it exists and offer each open signal as new intent (`rules/stage-files.md` §1); a run the user has opted into taking signals takes up the oldest open one itself (`rules/agent-orchestration-patterns.md` §7.5.1). When `<project-root>/.apothem/adopted/` exists, read the `REPORT.md` in its newest dated folder and start from the files it lists: work already under way is input, not something to plan again. Read the mission, extract intent, settle entry-point and scope ambiguity from the files, then by asking when it stays open, state the planning outcome, and record the beyond-mission grant's scope. When the `orchestration.interactive_planning` setting is on (the default), interview the user before decomposing a large plan and let `/plan-spec` run its brief interview; when it is off, frame from the mission text alone and record each assumption in the concept brief for the user to review. Raw mission, brief or notes → entry at `plan-spec`; existing suite → resume stage from manifests / PROGRESS.md / `--from`. **Resume check:** on an existing suite, compare PROGRESS.md, the Handoff Manifest and the run trace (`<project-root>/.apothem/traces/<suite-folder-name>.jsonl`) with what is on disk; a stage whose output is missing, half-written or older than its input is re-run from its start, and the mismatch is reported before dispatch.
2. **Decompose the pipeline** — Map the mission onto the stage chain `/plan-spec → /plan-generate → /plan-review → /plan-design (CONDITIONAL) → /plan-verify (readiness) → /plan-execute → /plan-verify (conformance) → /plan-doc → /plan-verify (closing)`. Each stage is a workflow work-item whose return contract is its Handoff Manifest. Mark `plan-design` conditional on the architecture-bearing flag carried in the generation / review hand-off. `plan-verify` runs three times: in readiness mode before `plan-execute`, in conformance mode after each executed phase, and in closing mode after `plan-doc`. `plan-doc` runs once the conformance verdict reads `CONFORMS`; the closing check is the final gate.
3. **Dispatch stages (opt-in gated)** Full text in `references/step-03-dispatch-stages-opt-in-gated.md`. MUST read it in full before executing this step.
4. **Verify each hand-off (refute-by-default)** — Before a downstream stage consumes an upstream manifest, run a panel of refute-by-default critics, sized by the `review.verify_panel` setting (`--verify-panel` overrides it for one run), over the hand-off across distinct lenses (spec-fidelity, internal consistency, gate-attestation presence, cross-stage non-contradiction). The hand-off survives only on a non-refute majority. A failed Sequence Gate or a refuted hand-off halts and surfaces — never silently proceeds.
5. **Remediate** — Apply surviving findings at their root (re-invoke the owning stage to fix; never patch the manifest). Each stage gets at most the `review.round_cap` setting's remediation rounds (`--max-rounds` overrides it for one run); a hand-off still refuted at the cap halts the run as BLOCKED with the residual findings and their owning stages, per `rules/planning-techniques.md` §1. Remediate disclosed beyond-mission defects. Integrate in the main loop.
6. **Synthesize & self-check** — When the closing check after `plan-doc` reads `CONFORMS` in `{suite}/_outputs/verify/closing.md` (or the run halts at the `plan-execute` hand-off), synthesize the run in a single pass, release raw stage output, run the workflow's fifteen-bar gate over the result surface, record the attestation, and emit the single recommended next move.

---

## Mandates

| Discipline | Rule | Enforcement point |
| ---------- | ---- | ----------------- |
| Pipeline ordering | The stage commands' Sequence Gates | Dispatch downstream only when each upstream manifest + gate attestation is present. |
| First-class stages preserved | Each stage's own command file (`commands/plan-spec.md` through `commands/plan-doc.md`) | The orchestrator never reimplements a stage; stage behavior is unchanged. |
| Adversarial verification | `rules/agent-orchestration-patterns.md` §Quality patterns | Phase 4 refute-by-default panel gates every stage hand-off. |
| Opt-in autonomy | `rules/agnostic-posture.md` + `rules/context-management.md` §4A | Continuous chaining engages only under `--autonomous`; default halts at each boundary. |
| Cross-stage non-contradiction | Per-stage output-path registration + `conformity/plan_next_step_consistency_grep.py` | Output paths registered per stage; a contradiction is a finding. |
| Disclosure | `rules/disclosure-ledger.md` | Every beyond-mission amendment disclosed with cited rationale. |
| Determinism | `rules/dynamism.md` §4 | Result-surface shape byte-stable; `(Recommended)` markers; terminal next move. |
| Pre-emission gate | `rules/pre-emission-gate.md` | Each stage runs its own gate; the workflow runs the fifteen bars over the synthesized result. |

---

## Output

- The chain's artifacts (owned by each stage command: the concept brief, the `_spec/` folder, the suite, the readiness verdict at `{suite}/_outputs/verify/readiness.md`, the conformance verdict at `{suite}/_outputs/verify/conformance.md`, the closing verdict at `{suite}/_outputs/verify/closing.md`, per-phase reports, `COMPLETION.md`, and the documentation coverage map at `<project-root>/.apothem/docs/coverage.md`).
- The run trace at `<project-root>/.apothem/traces/<suite-folder-name>.jsonl`, one record per stage.
- A deterministic result surface: planning outcome + per-stage verified hand-offs + disclosure ledger + gate attestation + workflow run trace + single recommended next move.

---

## Decision Tree

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Recommended Next Step

**Invoke `/plan <mission>`** for a fresh planning mission — the wrapped workflow starts at `/plan-spec` and runs up to `/plan-execute`, which you invoke yourself — or `/plan <project-root>/.apothem/plans/{suite}/` to resume an existing suite from its first incomplete stage. Review each stage hand-off's verification, then pass `--autonomous` to chain continuously once the decomposition and return contracts read correctly. The halt-at-boundary mode is the safe default; autonomy is the explicit opt-in. Before `/plan-execute`, the `/plan-verify` readiness check must read `READY`; after each executed phase, `/plan-verify` checks the built work against the spec, `/plan-doc` brings the documentation in line once it conforms, and the `/plan-verify` closing check is the final gate. The executed work then flows into `/elevate --scope security` for hardening — the plan → harden → ship operating loop that closes at the release gate.
