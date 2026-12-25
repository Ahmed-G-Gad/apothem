---
name: "plan"
version: "0.1.0"
updated: "2026-12-23"
description: "Runs the whole planning pipeline (spec, generate, review, design, verify, docs) with checks. Use for 'plan this end to end'."
argument-hint: "[<<mission>> | brief or notes | suite path] [--autonomous] [--no-brief] [--no-draft-review] [--max-rounds N] [--verify-panel N] [--from spec|generate|review|design|verify|execute|doc]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep"
---

# /plan — The Plan Pipeline as a Wrapped Dynamic Workflow

---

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

**Pipeline position.** Wrapped-workflow meta-orchestrator over the whole `/plan` pipeline — the canonical single-call entry. It consumes a planning mission (raw prose or an existing suite path) and drives the stage chain to completion through the workflow harness. It emits no artifact of its own beyond the chain's outputs (the suite, its reports, its `COMPLETION.md`) plus the workflow's deterministic result surface and run trace.

**Consumed.** The operator's mission, brief, notes or suite path; the signal file `<project-root>/.apothem/signals.md` when it exists (`rules/stage-files.md` §1); the `--autonomous` opt-in; the `--no-brief` and `--no-draft-review` opt-ins forwarded to `/plan-spec`; the `--max-rounds N` and `--verify-panel N` one-run overrides; the optional `--from <stage>` resume point. At each stage transition, the upstream stage's **Handoff Manifest** at `{suite}/_inputs/handoff-manifest.yml` is the named return contract the next phase consumes.

**Emitted.** The chain's own artifacts (owned by each stage command), plus the workflow's deterministic result surface: the planning outcome; the per-stage verified hand-offs with evidence; the disclosure ledger of any beyond-mission remediation; the fifteen-bar gate attestation; the per-run workflow trace (stages run, manifest hand-offs, verification verdicts, halt/continue decisions); and the single recommended next move.

**Pre-flight inquiry set.** The Frame phase emits the typed inquiry set per `rules/authority-inquiry.md` when the mission or entry point is underspecified — fresh mission vs. resume, which suite, which resume stage, scope direction, identity, public-surface naming, security posture. Required-category inquiries block dispatch until answered; the `--autonomous` opt-in is itself confirmed before continuous chaining engages.

**Pre-emission gate.** Each stage command runs its own fifteen-bar gate per `rules/pre-emission-gate.md`. This command does not duplicate a stage's gate — it verifies each stage's gate attestation is present in its manifest before dispatching downstream, and runs the workflow's own fifteen-bar gate over the final synthesized result.

---

## Foundational Stanzas

The four standing surfaces every operator inherits per the canonical project voice at `AGENTS.md` plus the active harness mirror.

### Refusal & Escalation

REFUSE an unbounded remediation loop — the round cap (`review.round_cap`, or `--max-rounds` for one run) and its BLOCKED retreat are mandatory per `rules/planning-techniques.md` §1. REFUSE to author or reimplement any stage's logic — the orchestrator only dispatches first-class stage commands; stage behavior lives in `commands/plan-*.md`. REFUSE to dispatch past a stage whose Sequence Gate fails (a missing or failing upstream manifest) — surface the failed gate and halt. REFUSE continuous chaining without the `--autonomous` opt-in. REFUSE silent reconciliation of contradictory verification verdicts at a hand-off — surface both with evidence. Escalation routes through the structured-inquiry channel per `rules/interactive-questions.md`.

### Output Surface

Stage artifacts land where their stage commands place them (inside the active suite per the suite-locality invariant at `rules/context-management-scratch.md` §2); the run trace lands in `<project-root>/.apothem/traces/<suite-folder-name>.jsonl`. Per `rules/operational-mandates.md` CM-7, no plan-internal scaffolding leaks into codebase artifacts. NEVER write a plan artifact to a global plans directory under any harness's config root.

### File-Authoring Contract

The orchestrator authors no codebase files of its own (it dispatches stages that do). Stage commands give a new file the project's own license convention per `rules/host-discovery.md`; in a user project they MUST NOT stamp an Apothem license line or run Apothem scripts. The run trace is workspace state under `.apothem/traces/`.

### Structured Inquiry on Ambiguity

When the mission, entry point, resume stage, suite identity, or whether to dispatch the CONDITIONAL `plan-design` stage (architecture-bearing suites only) is ambiguous, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. NEVER fabricate a suite path, a mission, or a stage decision. Every destructive operation routes per-file through the canonical destructive-op option sets at `rules/interactive-questions.md` §6.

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
3. **Dispatch stages (opt-in gated)** — Dispatch each stage in dependency order via its first-class `/plan-<stage>` command, each resuming from the prior stage's manifest. Under `--autonomous`, continue across boundaries; otherwise present the next-stage plan and confirm. `/plan-spec` pauses at its draft review for the user's approval before it promotes the spec, under `--autonomous` too, unless `--no-draft-review` was given, in which case the orchestrator forwards that flag to `/plan-spec`. Per `rules/agent-orchestration.md`, a stage may itself fan out its own internal agent teams; a stage whose work splits into separate threads (two independent parts to build) is handed to child sessions under the child-session handoff clause of `rules/agent-orchestration.md`, each child reading its stage file and returning its own. After each stage, append one trace record to `<project-root>/.apothem/traces/<suite-folder-name>.jsonl` as `rules/goal-plan-action.md` §3 describes, with or without a shell: the suite's folder name in lowercase as the run id, the stage, the output written as the action, and the outcome (the verdict goes in the detail), so a failed run shows where it failed. `plan-execute` runs only when the operator invokes it, so the run hands that stage to the operator once the readiness verdict reads `READY` and does not start it itself. When the operator resumes the run after execution (`--from verify` or `--from doc`), the chain continues with the conformance check, `plan-doc` and the closing check.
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

```mermaid
%% verified: 2026-12-19 %%
%% provenance: commands/plan.md §Workflow %%
%% cross-reference: rules/agent-orchestration-patterns.md, commands/plan.md, commands/plan-spec.md, plan-generate.md, plan-review.md, plan-design.md, plan-verify.md, plan-execute.md, plan-doc.md, skills/plan-suite/SKILL.md %%
flowchart TD
    Start[/plan invoked/] --> Frame{Mission + entry point unambiguous?}
    Frame -->|no| Inquiry[Frame: structured-inquiry scope + entry set]
    Inquiry --> Frame
    Frame -->|raw mission| Spec[entry = plan-spec]
    Frame -->|existing suite| Resume[resume stage from manifests / --from]
    Spec --> Decompose[Decompose pipeline into staged work-items + manifest return contracts]
    Resume --> Decompose
    Decompose --> OptIn{--autonomous set?}
    OptIn -->|no| Plan[Present next-stage plan · confirm]
    OptIn -->|yes| Dispatch[Dispatch /plan-stage · resume from upstream manifest]
    Plan --> Dispatch
    Dispatch --> Cond{stage = plan-design AND not architecture-bearing?}
    Cond -->|yes| Skip[skip plan-design]
    Cond -->|no| RunStage[stage runs · emits manifest + gate attestation]
    Skip --> Verify
    RunStage --> Verify[Refute-by-default critics over the hand-off]
    Verify --> Survive{Non-refute majority AND Sequence Gate passes?}
    Survive -->|no| Halt[Halt · surface failed gate / refuted hand-off · remediate at owning stage]
    Halt --> Dispatch
    Survive -->|yes| More{more stages?}
    More -->|yes| Decompose
    More -->|no| Synth[plan-verify conformance → CONFORMS · plan-doc · plan-verify closing → CONFORMS · synthesize · workflow fifteen-bar gate]
    Synth --> Emit[Emit deterministic result + recommended next move]
```

---

## Recommended Next Step

**Invoke `/plan <mission>`** for a fresh planning mission — the wrapped workflow starts at `/plan-spec` and runs up to `/plan-execute`, which you invoke yourself — or `/plan <project-root>/.apothem/plans/{suite}/` to resume an existing suite from its first incomplete stage. Review each stage hand-off's verification, then pass `--autonomous` to chain continuously once the decomposition and return contracts read correctly. The halt-at-boundary mode is the safe default; autonomy is the explicit opt-in. Before `/plan-execute`, the `/plan-verify` readiness check must read `READY`; after each executed phase, `/plan-verify` checks the built work against the spec, `/plan-doc` brings the documentation in line once it conforms, and the `/plan-verify` closing check is the final gate. The executed work then flows into `/elevate --scope security` for hardening — the plan → harden → ship operating loop that closes at the release gate.

## Bindings

- **Drives →** `commands/plan-spec.md`, `commands/plan-generate.md`, `commands/plan-review.md`, `commands/plan-design.md`, `commands/plan-verify.md`, `commands/plan-execute.md`, `commands/plan-doc.md` (the stages it dispatches as workflow phases). The per-stage Handoff Manifests it consumes as return contracts. The adversarial-verify panel at each hand-off (Phase 4). The workflow's fifteen-bar gate over the synthesized result (Phase 6). The disclosure ledger for every beyond-mission amendment.
- **Driven by ←** The operator's mission / brief / suite path + `--autonomous` / `--no-brief` / `--no-draft-review` / `--max-rounds` / `--verify-panel` / `--from` flags. The `review.round_cap`, `review.verify_panel` and `orchestration.interactive_planning` settings. The open signals in `.apothem/signals.md`. The structured-inquiry entry + scope resolutions from the Frame phase. The architecture-bearing flag that gates the conditional `plan-design` dispatch.
- **Satisfies →** The directive that `/plan` drives the plan pipeline as a single wrapped dynamic workflow (no separate `*-workflow` command). The `commands/README.md` command catalog's Plan-pipeline row for `/plan` (the registry entry that ratifies this command's place in the slash-command catalog). The deterministic-output contract at `rules/dynamism.md` §4. Every stage stays a first-class command, and chaining them is opt-in.
- **Established by ↑** `rules/stage-files.md` (each stage writes the file the next reads; the signal file). `rules/goal-plan-action.md` (the run trace). `rules/agent-orchestration-patterns.md` §7 (the general wrapped-workflow pattern this specializes). `rules/agent-orchestration.md` (the team patterns + adversarial-verify). `rules/agnostic-posture.md` (the opt-in default-off frame). `skills/plan-suite/SKILL.md` (the planning knowledge surface).
- **Gated by ←** A statable mission or resolvable suite path. Each stage's Sequence Gate (dispatch only when the upstream manifest + gate attestation is present). The operator's `--autonomous` opt-in for continuous chaining. The harness's Agent + structured-inquiry + Edit + Write + WebSearch + WebFetch tool surface. The destructive-op floor for irreversible / outward-facing steps.
- **Cross-bound with ↔** `commands/plan-spec.md` + `commands/plan-generate.md` + `commands/plan-review.md` + `commands/plan-design.md` + `commands/plan-verify.md` + `commands/plan-execute.md` + `commands/plan-doc.md` (the dispatched stages). `commands/elevate.md` (the downstream hardening pipeline — the executed phases flow into `/elevate --scope security` for the plan → harden → ship operating loop). `skills/plan-suite/SKILL.md` (the planning knowledge surface). `rules/agent-orchestration.md` + `rules/agent-orchestration-patterns.md` (orchestration + adversarial-verify). `rules/agnostic-posture.md` (opt-in autonomy). `rules/context-management.md` §4A (continuous-execution boundary). `rules/disclosure-ledger.md` (amendment disclosure). `rules/dynamism.md` §4 (deterministic result). `conformity/plan_next_step_consistency_grep.py` (cross-stage non-contradiction).
