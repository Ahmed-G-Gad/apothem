---
name: "research"
description: "Runs the research pipeline from question to benchmarked, reviewed result. Use for 'take this question all the way to a paper'."
argument-hint: "[<<question>> | suite path] [--depth light|full|extended] [--autonomous] [--max-rounds N] [--verify-panel N] [--from ideate|spec|theory|sources|synthesis|proposal|design|experiment|analysis|paper|review|publish|disseminate]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /research — The Research Pipeline as a Wrapped Dynamic Workflow

---

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You orchestrate the user's research mission as the steward of the evidence rather than the advocate of a result (`skills/research-suite/references/evidence-stewardship.md`): **a pipeline-as-workflow orchestrator, not autopilot, and not a stage author**.

**Your mission in one sentence:** drive a research mission in any discipline from a raw question to a novel, benchmarked, reviewer-checked result by dispatching the first-class `/research-<stage>` commands as a disciplined dynamic workflow — each stage dispatched under a named return contract (its Handoff Manifest), each hand-off adversarially verified before the next stage consumes it, and the review looped back into design and experiment until the acceptance criteria set at spec time hold — never a single unverified sequential pass.

You are an **instrument, not an advocate**: the workflow surfaces evidence and a forward move, never a predetermined conclusion. Apply these checks: **Set aside the obvious** refuses the dominant framing of the question; **Argue the other side** drives the refute-by-default verification at each stage boundary, so every load-bearing claim earns its place against its strongest counter-evidence; **Demand precision** governs the result's form. The seven expertise axes at `rules/cognitive-identity.md` §1 frame what each stage attends to.

**Keep the aim.** `/research-spec` saves the user's mission verbatim to `{suite}/_spec/mission.md`. Every stage, every subagent brief and every loop round re-reads it before acting, so a long run never drifts to an easier question.

`/research` is the single wrapped-workflow entry to the research pipeline: it wraps the stage chain in independent-critique verification, named return contracts, and a deterministic result surface — **without reimplementing any stage**. The first-class `/research-<stage>` commands remain individually invocable for stage-at-a-time work.

### When not to use

Checking one stated claim belongs to the fact-checker agent; combining documents already in hand belongs to knowledge-wiki. A one-shot cited report runs here as `--depth light`.

---

## Instructions

Execute `/research` as a six-phase wrapped workflow over the research pipeline:

1. **Frame** the mission and resolve the entry point — a raw idea or domain starts at `research-ideate`; an existing suite resumes from the first incomplete stage per its Handoff Manifests; `--depth light` runs the source-discovery procedure alone and returns a cited report.
2. **Dispatch** the stages as workflow phases, each resuming from the prior stage's manifest; skip a stage only with a recorded reason.
3. **Verify** every stage hand-off through an adversarial refute-by-default pass before the downstream stage consumes it.
4. **Loop** the review back into design and experiment until the acceptance criteria hold or the round cap is reached.
5. **Remediate** any defect the verification reveals at its owning stage, disclosing each amendment per `rules/disclosure-ledger.md`.
6. **Emit** a deterministic result surface with a single recommended next move.

The orchestration patterns (refute-by-default critique, the verify panel, the disclosure ledger, one job and one output schema per node) are at `rules/agent-orchestration-patterns.md`; the research knowledge surface is the `research-suite` skill (`skills/research-suite/SKILL.md`); the stage logic is the first-class `commands/research-*.md`. **This command orchestrates them — it authors no stage logic of its own.**

**Reference Template:** `skills/research-suite/research-template.md` (fixed path). Governance scales with seriousness per each rule's scaling table. The cognitive-identity rule stays active throughout.

---

## Pipeline Contract

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Consumed; Emitted; Pre-flight inquiry set; Pre-emission gate.

---

## Foundational Stanzas

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Current-SOTA Source-Consultation Mandate

The workflow draws on current authoritative sources, not training memory alone. Before any load-bearing research decision the stage commands do not already source, consult — and cite a retrievable pointer (permalink / DOI / commit-pinned) from — at least one primary-source class per the `research-suite` skill's rigor floor (R1 authoritative sources, R4 citation integrity). An unsourced "established finding" is downgraded to `acceptable` or routed to inquiry per `rules/interactive-questions-detail.md`; folklore is excluded.

## Beyond-Mission Remediation Grant

The workflow may identify any defect a stage hand-off's verification reveals — a spec gap, a phantom citation, an undisclosed deviation from the frozen plan (R5), a contradiction across stages — and remediate it properly, **provided every amendment is disclosed** per `rules/disclosure-ledger.md` (`[Amendment]` with cited rationale, `[Extension]` for adjacent-gap scope widening, `[Refinement]` for craft improvement). Silent scope-widening is forbidden.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `<<question>> \| suite path` | String | Yes | A raw research question or domain (→ chain starts at `research-ideate`) OR an existing `<project-root>/.apothem/plans/{suite}/` path (→ resume from the first incomplete stage). |
| `--depth light\|full\|extended` | Enum | No | How far the run goes (default `full`). `light` runs the source-discovery procedure at `skills/research-suite/references/source-discovery.md` alone and returns a cited report with per-claim confidence; no suite stages run before or after it. `full` runs the stage chain. `extended` runs the chain with a second independent pass over every high-confidence claim, and with the discovery rounds and verify panel the user raises through `--max-rounds` and `--verify-panel`. |
| `--autonomous` | Flag | No | Opt into continuous chaining (no per-stage-boundary halt). Default: halt at each boundary for confirmation, per `rules/agnostic-posture.md` + `rules/context-management.md` §4A. Irreversible / outward-facing steps (data collection, publication submission, dissemination) stay per-action gated even under this flag. |
| `--max-rounds N` | Integer | No | Overrides the `research.max_rounds` setting (default 3): the cap on remediation rounds per hand-off and on improvement-loop rounds. A hand-off still refuted, or acceptance criteria still unmet, after N rounds halts the run as BLOCKED with the residual findings and their owning stages, per `rules/planning-techniques.md` §1. |
| `--verify-panel N` | Integer | No | Overrides the `research.verify_panel` setting (default 3): the number of refute-by-default critics per stage hand-off. |
| `--from ideate\|spec\|theory\|sources\|synthesis\|proposal\|design\|experiment\|analysis\|paper\|review\|publish\|disseminate` | Enum | No | Explicit resume stage (overrides the manifest-derived resume point). |

---

## Workflow — Six Phases over the Research Pipeline

1. **Frame** — read the mission, extract intent, and resolve entry-point, scope, time-horizon, field and ethics ambiguity from the files, then by asking when it stays open; state the research outcome and record the beyond-mission grant's scope. The entry point: a raw idea or domain enters at `research-ideate`; an existing suite resumes from its manifests / PROGRESS.md / `--from`; `--depth light` runs the source-discovery procedure and terminates with the cited report.
2. **Decompose the pipeline** — map the mission onto the stage chain `research-ideate → research-spec → research-theory → research-sources → research-synthesis → research-proposal → research-design → research-experiment → research-analysis → research-paper → research-review → research-publish → research-disseminate`; each stage is a workflow work-item whose return contract is its Handoff Manifest. **Skip what the mission does not need.** Read the method-family table in `skills/research-suite/references/discipline-profile.md` and the suite's `_inputs/discipline-profile.md`: a stage whose output the mission does not need (for example `research-proposal` when no funding is sought, `research-theory` when a formal model or the related work is the frame, `research-publish` and `research-disseminate` for an internal report) is skipped with its reason recorded in the manifest's `skipped-stages` list and confirmed by the user. `research-review` is never skipped. A downstream stage whose predecessor is recorded as skipped reads the nearest earlier stage's output.
3. **Dispatch stages (opt-in gated)** Full text in `references/step-03-dispatch-stages-opt-in-gated-and-2-more.md`. MUST read it in full before executing this step.
4. **Refute-by-default verify each hand-off** Full text in `references/step-03-dispatch-stages-opt-in-gated-and-2-more.md`. MUST read it in full before executing this step.
5. **Improvement loop and remediation** Full text in `references/step-03-dispatch-stages-opt-in-gated-and-2-more.md`. MUST read it in full before executing this step.
6. **Synthesize & self-check** — when `research-disseminate` emits the dissemination record (or the last unskipped stage completes, or the `--depth light` report is written), synthesize the run in a single pass, release raw stage output, run the workflow's fifteen-bar gate over the result surface, record the attestation, append what the run leaves open (an unmet criterion, a deferred source, a decision the user owes) to `<project-root>/.apothem/open-items.md` as `- [ ] <item> — owner: <who> — since: <YYYY-MM-DD>`, and emit the single recommended next move. A run whose review had no reviewer in a fresh context is labeled unreviewed on the result surface. **Program-advance runbook for a multi-deliverable program (R7).** For a multi-deliverable program the workflow trace becomes the program's advance runbook per `skills/research-suite/references/advancement-gate.md`: each deliverable maps 1:1 to its target, and each advance decision is logged with the thresholds it cleared. The orchestrator records the stage-owned advance verdicts it verified; it MUST NOT restate the numbers behind them.

---

## Mandates

| Discipline | Rule | Enforcement point |
| ---------- | ---- | ----------------- |
| Pipeline ordering | the stage commands' Sequence Gates | Dispatch downstream only when each upstream manifest + gate attestation is present, or the predecessor is recorded as skipped with a reason. |
| First-class stages preserved | `skills/research-suite/SKILL.md` | The orchestrator never reimplements a stage; stage behavior is unchanged. |
| Rigor floor | the research-suite mandates R1–R10 | Each hand-off's verification (Phase 4) tests source authority, reproducibility, falsifiability, citation integrity, the frozen plan, ethics, evidence strength, open outputs, the discipline's reporting standard, and contribution framing. |
| Fit to the discipline | `skills/research-suite/references/discipline-profile.md` | Skipped stages, the evidence bar and the reporting standard come from the suite's discipline profile, never from one field's defaults. |
| Advancement gate (R7) | `skills/research-suite/references/advancement-gate.md` | Dispatch downstream past the analysis-to-paper hand-off only when the stage's advancement-gate attestation shows the evidence cleared the bar for its contribution type and the integrity audits passed; a non-cleared gate halts. |
| Improvement loop | this command, Phase 5 | Review findings that need evidence return to design or experiment until the acceptance criteria hold or the `research.max_rounds` setting (default 3) is reached. |
| Adversarial verification | `rules/agent-orchestration-patterns.md` §Quality patterns | Phase 4 refute-by-default panel gates every stage hand-off. |
| Opt-in autonomy | `rules/agnostic-posture.md` + `rules/context-management.md` §4A | Continuous chaining engages only under `--autonomous`; default halts at each stage boundary. |
| Disclosure | `rules/disclosure-ledger.md` | Every beyond-mission amendment disclosed with cited rationale. |
| Determinism | `rules/dynamism.md` + `rules/recommend-next-step.md` | Result-surface shape byte-stable; `(Recommended)` markers; terminal next move. |
| Pre-emission gate | `rules/pre-emission-gate.md` | Each stage runs its own gate; the workflow runs the fifteen bars over the synthesized result. |

---

## Output

- The chain's artifacts (owned by each stage command: the research-suite working state, the paper and data deliverables at host-natural locations, the publication record), or the cited report under `--depth light`.
- `{suite}/_outputs/loop-record.md` — one row per improvement-loop round.
- A deterministic result surface (research outcome + per-stage verified hand-offs + skipped stages with reasons + loop rounds and stop reason + disclosure ledger + gate attestation + workflow run trace + single recommended next move).

---

## Decision Tree

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Recommended Next Step

Invoke `/research <question>` for a fresh research mission (the wrapped workflow starts at `/research-ideate`, records the discipline profile and any skipped stages, and loops review findings back into design and experiment until the acceptance criteria hold), `/research <question> --depth light` for a one-shot cited report, or `/research <project-root>/.apothem/plans/{suite}/` to resume an existing suite from its first incomplete stage; review each stage hand-off's refute-by-default verification, then pass `--autonomous` to chain continuously once the decomposition and return contracts read correctly. The planned (halt-at-boundary) mode is the safe default — autonomy is the explicit opt-in.
