---
name: "research"
version: "0.2.0"
updated: "2026-12-22"
description: "Runs the research pipeline from question to benchmarked, reviewed result. Use for 'take this question all the way to a paper'."
argument-hint: "[<<question>> | suite path] [--depth light|full|extended] [--autonomous] [--max-rounds N] [--verify-panel N] [--from ideate|spec|theory|sources|synthesis|proposal|design|experiment|analysis|paper|review|publish|disseminate]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep"
---

# /research — The Research Pipeline as a Wrapped Dynamic Workflow

---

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

**Pipeline position.** Wrapped-workflow orchestrator over the whole `/research` pipeline; the single-call entry for the pipeline. It consumes a research mission (raw question or an existing suite path) and drives the stage chain to completion; it emits no artifact of its own beyond the chain's outputs (the suite, its per-stage artifacts, the paper or other deliverable, the publication record) plus the improvement-loop record, the deterministic result surface and the run trace. The stage sequence is `/research-ideate → /research-spec → /research-theory → /research-sources → /research-synthesis → /research-proposal → /research-design → /research-experiment → /research-analysis → /research-paper → /research-review → /research-publish → /research-disseminate`.

**Consumed.** The user's question or suite path; the `--depth` tier; the `--autonomous` opt-in; the `--verify-panel` and `--max-rounds` overrides; the optional `--from <stage>` resume point. At each stage transition, the upstream stage's **Handoff Manifest** at `{suite}/_inputs/handoff-manifest.yml` (per `src/apothem/schemas/handoff-manifest.yaml`) is the named return contract the next phase consumes; its `contribution-type`, `discipline-profile`, `skipped-stages` and `loop-round` fields carry the run's shape forward.

**Emitted.** The chain's own artifacts (owned by each stage command — the research spec, discipline profile, source ledger, synthesis, study design, experiment log, analysis, paper, review report, publication record), plus `{suite}/_outputs/loop-record.md` (one row per improvement-loop round) and the workflow's deterministic result surface: the research outcome, the per-stage verified hand-offs with evidence, the skipped stages with their reasons, the per-deliverable advance-gate decisions with the thresholds each cleared (verified from the stage's own advancement-gate attestation, never recomputed), the loop rounds and the stop reason, the disclosure ledger of any beyond-mission remediation, the fifteen-bar gate attestation, the per-run workflow trace, and the single recommended next move.

**Pre-flight inquiry set.** The Frame phase emits the typed inquiry set per `rules/authority-inquiry.md` when the mission or entry point is underspecified — fresh idea vs. resume, which suite, which resume stage, scope direction, time horizon, field and method family, operative term definitions, identity, public-surface naming, ethics / data-privacy posture (R6). Required-category inquiries block dispatch until answered; the `--autonomous` opt-in is itself confirmed before continuous chaining engages.

**Pre-emission gate.** Each stage command runs its own fifteen-bar gate per `rules/pre-emission-gate.md`; this command does not duplicate a stage's gate but verifies each stage's gate attestation is present in its manifest before dispatching downstream, and runs the workflow's own fifteen-bar gate over the final synthesized result.

---

## Foundational Stanzas

The four standing surfaces every run inherits from `AGENTS.md` and the active harness mirror.

### Refusal & Escalation

REFUSE an unbounded loop — the round cap and its BLOCKED retreat are mandatory per `rules/planning-techniques.md` §1. REFUSE to author or reimplement any stage's logic — the orchestrator only dispatches first-class stage commands; stage behavior lives in `commands/research-*.md`. REFUSE to dispatch past a stage whose Sequence Gate fails (a missing / failing upstream manifest) — surface the failed gate and halt. REFUSE to skip a stage without a recorded reason, and never skip `research-review`. REFUSE continuous chaining without the `--autonomous` opt-in. REFUSE asserting a claim as established when a hand-off's verification leaves it contested — contested claims survive in the stage's contested-claims ledger with both positions and their evidence, never collapsed into a false consensus. REFUSE silent reconciliation of contradictory verification verdicts at a stage hand-off — surface both with evidence. Escalation routes through the structured-inquiry channel per `rules/interactive-questions.md`.

### Output Surface

Stage artifacts land where their stage commands place them: research-suite working state inside the active suite per the suite-locality invariant at `rules/context-management-scratch.md` §2; paper, data, figures, and code deliverables at host-natural locations per `rules/host-discovery.md` (`paper/`, `data/`, `analysis/figures/`), never inside `.apothem/plans/`. The loop record lands in `{suite}/_outputs/`, and the step trace in `<project-root>/.apothem/traces/<suite-folder-name>.jsonl`. Per the coherent-product mandate in `rules/operational-mandates.md`, no plan-internal scaffolding leaks into deliverable artifacts. NEVER write a research-suite artifact to a global plans directory under any harness's config root.

### File-Authoring Contract

The orchestrator authors no codebase files of its own (it dispatches stages that do). Stage commands give deliverable artifacts the project's own license convention per `rules/host-discovery.md`; in a user project they MUST NOT stamp an Apothem license line or run Apothem scripts. Research-suite working state is a suite artifact under `.apothem/**`. Cited sources are documentary (permalinked URL / DOI, author or organization, access date per R4); a source is never written by this command.

### Structured Inquiry on Ambiguity

When the mission, entry point, resume stage, suite identity, research scope, time horizon, operative term definitions, or ethics / conflicts posture (R6) is ambiguous, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. NEVER fabricate a suite path, a question, a citation, or a stage decision — every load-bearing claim cites a real, retrievable source per R1/R4 or survives as contested. Every destructive operation routes per-file through the destructive-op option sets at `rules/interactive-questions.md` §6.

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
3. **Dispatch stages (opt-in gated)** — dispatch each stage in dependency order via its first-class `/research-<stage>` command, each resuming from the prior stage's manifest. Under `--autonomous`, continue across boundaries; otherwise present the next-stage plan and confirm. After each stage, each hand-off check and each loop round, append one trace record to `<project-root>/.apothem/traces/<suite-folder-name>.jsonl` as `rules/goal-plan-action.md` §3 describes: the suite's folder name in lowercase as the run id, the stage, the output written as the action, and the outcome with the verdict in the detail. On a resumed run, read that trace first (`python -m apothem.lib.tracing summarize --run-id <id>`) and start from the first step that failed. Per `rules/agent-orchestration.md`, a stage may itself fan out internal agents (the `research-scout` discovery, `citation-auditor` reference and `fact-checker` claim agents). **Research team roles.** When the harness can run subagents, the run is staffed as a team with one job per role, each role re-reading `_spec/mission.md`:
   - **Lead** (this command): holds the mission, dispatches stages, owns the loop decision.
   - **Scout**: finds and screens sources (`agents/research-scout.md`, `/research-sources`).
   - **Methodologist**: turns the gap into a design and frozen plan (`/research-design`).
   - **Experimenter**: runs the frozen plan and records the evidence (`/research-experiment`, in the main loop).
   - **Analyst**: runs the planned analysis and the advancement gate (`/research-analysis`).
   - **Writer**: assembles the deliverable (`/research-paper`).
   - **Reviewers**: score the deliverable from separate roles in fresh contexts (`/research-review`).
   - **Verifiers**: check claims and references (`agents/fact-checker.md`, `agents/citation-auditor.md`).
   - **Supervisor**: checks the review against the acceptance criteria and decides loop or stop (Phase 5).
   Where the harness cannot isolate a role in its own context, the role runs inline and the result surface labels that hand-off as checked in a single context, a weaker check.
4. **Refute-by-default verify each hand-off** — before a downstream stage consumes an upstream manifest, run the verify panel (the `research.verify_panel` setting, default 3, or `--verify-panel`) over the hand-off, each critic a distinct lens: source authority and citation integrity (R1/R4), falsifiability and fidelity to the frozen plan (R3/R5), evidence strength for the contribution type (R7), ethics and conflicts disclosure (R6), open and findable outputs (R8), the reporting standard recorded in the discipline profile (R9), contribution framing (R10), gate-attestation presence, and cross-stage non-contradiction. The hand-off survives only on a non-refute majority; a failed Sequence Gate or a refuted hand-off halts and surfaces, never silently proceeds. **Advancement-gate lens at the analysis-to-paper hand-off (R7).** At the analysis-to-paper hand-off — and at any multi-deliverable boundary — the workflow additionally verifies the stage's own advancement-gate attestation (`skills/research-suite/references/advancement-gate.md`): that the evidence clears the bar for its contribution type, that the four integrity audits passed, and that the required-artifact set is present. The orchestrator verifies the stage-owned attestation; it MUST NOT recompute the statistics. A non-cleared advancement gate halts and surfaces exactly like a failed Sequence Gate, routing back to the owning stage for redesign-and-re-run — never advanced downstream.
5. **Improvement loop and remediation** — after `research-review`, the supervisor checks the review report against the acceptance criteria `/research-spec` recorded (the contribution, the evidence bar for its type, the comparison set, the reporting standard). Each finding that needs new evidence (a missing baseline, an unrun control, an unproved step, an unread source) routes back to `research-design` or `research-experiment`, and the chain re-runs from there through `research-analysis`, `research-paper` and a fresh `research-review` whose reviewers did not see the earlier round. Each round increments the manifest's `loop-round` and appends a row to `_outputs/loop-record.md` (criteria checked, findings routed, stop reason). The loop stops when the criteria hold, or halts as BLOCKED at the `research.max_rounds` setting (default 3, or `--max-rounds`) with the residual findings and their owning stages. Verification findings at any other hand-off are fixed at their root by re-invoking the owning stage (never by patching the manifest), within the same round cap. Disclosed beyond-mission defects are remediated in the main loop.
6. **Synthesize & self-check** — when `research-disseminate` emits the dissemination record (or the last unskipped stage completes, or the `--depth light` report is written), synthesize the run in a single pass, release raw stage output, run the workflow's fifteen-bar gate over the result surface, record the attestation, append what the run leaves open (an unmet criterion, a deferred source, a decision the user owes) to `<project-root>/.apothem/open-items.md` as `- [ ] <item> — owner: <who> — since: <YYYY-MM-DD>`, and emit the single recommended next move. A run whose review had no reviewer in a fresh context is labelled unreviewed on the result surface. **Program-advance runbook for a multi-deliverable program (R7).** For a multi-deliverable program the workflow trace becomes the program's advance runbook per `skills/research-suite/references/advancement-gate.md`: each deliverable maps 1:1 to its target, and each advance decision is logged with the thresholds it cleared. The orchestrator records the stage-owned advance verdicts it verified; it MUST NOT restate the numbers behind them.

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

```mermaid
%% verified: 2026-12-20 %%
%% cross-reference: rules/agent-orchestration-patterns.md, commands/research-ideate.md, research-spec.md, research-theory.md, research-sources.md, research-synthesis.md, research-proposal.md, research-design.md, research-experiment.md, research-analysis.md, research-paper.md, research-review.md, research-publish.md, research-disseminate.md, skills/research-suite/SKILL.md %%
flowchart TD
    Start[/research invoked/] --> Frame{Mission + entry point unambiguous?}
    Frame -->|no| Inquiry[Frame: structured-inquiry scope + entry + field + ethics set]
    Inquiry --> Frame
    Frame -->|raw idea or domain| Ideate[entry = research-ideate]
    Frame -->|--depth light| Light[source-discovery procedure · cited report]
    Frame -->|existing suite| Resume[resume stage from manifests / --from]
    Light --> Emit
    Ideate --> Decompose[Decompose pipeline · record skipped stages with reasons]
    Resume --> Decompose
    Decompose --> OptIn{--autonomous set?}
    OptIn -->|no| Plan[Present next-stage plan · confirm]
    OptIn -->|yes| Dispatch[Dispatch /research-stage · resume from upstream manifest]
    Plan --> Dispatch
    Dispatch --> RunStage[stage runs · emits manifest + gate attestation]
    RunStage --> Verify[Refute-by-default verify panel over the hand-off · R1-R10 lenses]
    Verify --> AdvGate{At analysis-to-paper boundary: advancement gate cleared for the contribution type?}
    AdvGate -->|no| Halt
    AdvGate -->|yes / not at boundary| Survive{Non-refute majority AND Sequence Gate passes?}
    Survive -->|no| Halt[Halt · surface failed gate / refuted hand-off · remediate at owning stage]
    Halt --> Dispatch
    Survive -->|yes| Review{Stage just run is research-review?}
    Review -->|yes| Criteria{Acceptance criteria hold?}
    Criteria -->|no, rounds left| Back[Route evidence findings to research-design or research-experiment · next loop round]
    Back --> Dispatch
    Criteria -->|no, cap reached| Blocked[BLOCKED · residual findings + owning stages]
    Criteria -->|yes| More
    Review -->|no| More{more unskipped stages in scope?}
    More -->|yes| Decompose
    More -->|no| Synth[synthesize · workflow fifteen-bar gate]
    Blocked --> Emit
    Synth --> Emit[Emit deterministic result + recommended next move]
```

---

## Recommended Next Step

Invoke `/research <question>` for a fresh research mission (the wrapped workflow starts at `/research-ideate`, records the discipline profile and any skipped stages, and loops review findings back into design and experiment until the acceptance criteria hold), `/research <question> --depth light` for a one-shot cited report, or `/research <project-root>/.apothem/plans/{suite}/` to resume an existing suite from its first incomplete stage; review each stage hand-off's refute-by-default verification, then pass `--autonomous` to chain continuously once the decomposition and return contracts read correctly. The planned (halt-at-boundary) mode is the safe default — autonomy is the explicit opt-in.

## Bindings

- **Drives →** `commands/research-ideate.md`, `commands/research-spec.md`, `commands/research-theory.md`, `commands/research-sources.md`, `commands/research-synthesis.md`, `commands/research-proposal.md`, `commands/research-design.md`, `commands/research-experiment.md`, `commands/research-analysis.md`, `commands/research-paper.md`, `commands/research-review.md`, `commands/research-publish.md`, `commands/research-disseminate.md` (the stages it dispatches as workflow phases). The per-stage Handoff Manifests it consumes as return contracts. The refute-by-default verify panel at each hand-off (Phase 4). The improvement loop and `_outputs/loop-record.md` (Phase 5). The workflow's fifteen-bar gate over the synthesized result (Phase 6). The disclosure ledger for every beyond-mission amendment.
- **Driven by ←** The user's question / suite path + `--depth` / `--autonomous` / `--max-rounds` / `--verify-panel` / `--from` flags, and the `research.max_rounds` and `research.verify_panel` settings. The structured-inquiry entry + scope + ethics resolutions from the Frame phase. The rigor mandates R1–R10 the research-suite skill defines.
- **Satisfies →** The directive that `/research` drives the research pipeline as a single wrapped dynamic workflow (no separate `*-workflow` command). The `commands/README.md` command catalog's Research-pipeline row for `/research`. The deterministic-output contract at `rules/dynamism.md` and `rules/recommend-next-step.md`. Preserves first-class stages and opt-in chaining; `--depth light` preserves the single-shot cited-report capability.
- **Established by ↑** `rules/agent-orchestration-patterns.md` (the wrapped-workflow pattern this specializes). `commands/plan.md` (the sibling pipeline-as-workflow shape this mirrors). `rules/agent-orchestration.md` (the team patterns + adversarial-verify). `rules/agnostic-posture.md` (the opt-in default-off frame). `skills/research-suite/SKILL.md` (the research knowledge surface + R1–R10 rigor floor).
- **Gated by ←** A statable question or resolvable suite path. Each stage's Sequence Gate (dispatch only when the upstream manifest + gate attestation is present, or the predecessor is recorded as skipped). The user's `--autonomous` opt-in for continuous chaining. The harness's Agent + structured-inquiry + Edit + Write + Read + Grep + WebSearch + WebFetch tool surface. The destructive-op floor for irreversible / outward-facing steps (data collection, publication submission).
- **Cross-bound with ↔** `commands/plan.md` (the sibling pipeline wrapper — `/plan` planning, `/research` research). `commands/research-ideate.md` + `commands/research-spec.md` + `commands/research-theory.md` + `commands/research-sources.md` + `commands/research-synthesis.md` + `commands/research-proposal.md` + `commands/research-design.md` + `commands/research-experiment.md` + `commands/research-analysis.md` + `commands/research-paper.md` + `commands/research-review.md` + `commands/research-publish.md` + `commands/research-disseminate.md` (the dispatched stages). `skills/research-suite/SKILL.md` (the research knowledge surface) + `skills/research-suite/references/source-discovery.md` (the `--depth light` procedure) + `skills/research-suite/references/discipline-profile.md` (skipped stages and the evidence bar). `agents/research-scout.md` + `agents/fact-checker.md` + `agents/citation-auditor.md` (the discovery + verification lenses stages fan out). `rules/agent-orchestration.md` + `rules/agent-orchestration-patterns.md` (orchestration + adversarial-verify). `rules/agnostic-posture.md` (opt-in autonomy). `rules/context-management.md` §4A (continuous-execution boundary). `rules/host-discovery.md` (deliverable locations). `rules/disclosure-ledger.md` (amendment disclosure). `rules/dynamism.md` (deterministic result).
