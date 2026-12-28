## Pipeline Contract

**Pipeline position.** Wrapped-workflow orchestrator over the whole `/research` pipeline; the single-call entry for the pipeline. It consumes a research mission (raw question or an existing suite path) and drives the stage chain to completion; it emits no artifact of its own beyond the chain's outputs (the suite, its per-stage artifacts, the paper or other deliverable, the publication record) plus the improvement-loop record, the deterministic result surface and the run trace. The stage sequence is `/research-ideate → /research-spec → /research-theory → /research-sources → /research-synthesis → /research-proposal → /research-design → /research-experiment → /research-analysis → /research-paper → /research-review → /research-publish → /research-disseminate`.

**Consumed.** The user's question or suite path; the `--depth` tier; the `--autonomous` opt-in; the `--verify-panel` and `--max-rounds` overrides; the optional `--from <stage>` resume point. At each stage transition, the upstream stage's **Handoff Manifest** at `{suite}/_inputs/handoff-manifest.yml` (per `templates/handoff-manifest.yaml`) is the named return contract the next phase consumes; its `contribution-type`, `discipline-profile`, `skipped-stages` and `loop-round` fields carry the run's shape forward.

**Emitted.** The chain's own artifacts (owned by each stage command — the research spec, discipline profile, source ledger, synthesis, study design, experiment log, analysis, paper, review report, publication record), plus `{suite}/_outputs/loop-record.md` (one row per improvement-loop round) and the workflow's deterministic result surface: the research outcome, the per-stage verified hand-offs with evidence, the skipped stages with their reasons, the per-deliverable advance-gate decisions with the thresholds each cleared (verified from the stage's own advancement-gate attestation, never recomputed), the loop rounds and the stop reason, the disclosure ledger of any beyond-mission remediation, the fifteen-bar gate attestation, the per-run workflow trace, and the single recommended next move.

**Pre-flight inquiry set.** The Frame phase emits the typed inquiry set per `rules/authority-inquiry.md` when the mission or entry point is underspecified — fresh idea vs. resume, which suite, which resume stage, scope direction, time horizon, field and method family, operative term definitions, identity, public-surface naming, ethics / data-privacy posture (R6). Required-category inquiries block dispatch until answered; the `--autonomous` opt-in is itself confirmed before continuous chaining engages.

**Pre-emission gate.** Each stage command runs its own fifteen-bar gate per `rules/pre-emission-gate.md`; this command does not duplicate a stage's gate but verifies each stage's gate attestation is present in its manifest before dispatching downstream, and runs the workflow's own fifteen-bar gate over the final synthesized result.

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
