## Pipeline Contract

**Pipeline position.** Wrapped-workflow meta-orchestrator over the whole `/plan` pipeline — the canonical single-call entry. It consumes a planning mission (raw prose or an existing suite path) and drives the stage chain to completion through the workflow harness. It emits no artifact of its own beyond the chain's outputs (the suite, its reports, its `COMPLETION.md`) plus the workflow's deterministic result surface and run trace.

**Consumed.** The user's mission, brief, notes or suite path; the signal file `<project-root>/.apothem/signals.md` when it exists (`rules/stage-files.md` §1); the `--autonomous` opt-in; the `--no-brief` and `--no-draft-review` opt-ins forwarded to `/plan-spec`; the `--max-rounds N` and `--verify-panel N` one-run overrides; the optional `--from <stage>` resume point. At each stage transition, the upstream stage's **Handoff Manifest** at `{suite}/_inputs/handoff-manifest.yml` is the named return contract the next phase consumes.

**Emitted.** The chain's own artifacts (owned by each stage command), plus the workflow's deterministic result surface: the planning outcome; the per-stage verified hand-offs with evidence; the disclosure ledger of any beyond-mission remediation; the fifteen-bar gate attestation; the per-run workflow trace (stages run, manifest hand-offs, verification verdicts, halt/continue decisions); and the single recommended next move.

**Pre-flight inquiry set.** The Frame phase emits the typed inquiry set per `rules/authority-inquiry.md` when the mission or entry point is underspecified — fresh mission vs. resume, which suite, which resume stage, scope direction, identity, public-surface naming, security posture. Required-category inquiries block dispatch until answered; the `--autonomous` opt-in is itself confirmed before continuous chaining engages.

**Pre-emission gate.** Each stage command runs its own fifteen-bar gate per `rules/pre-emission-gate.md`. This command does not duplicate a stage's gate — it verifies each stage's gate attestation is present in its manifest before dispatching downstream, and runs the workflow's own fifteen-bar gate over the final synthesized result.

## Foundational Stanzas

The four standing surfaces every user inherits per the canonical project voice at `AGENTS.md` plus the active harness mirror.

### Refusal & Escalation

REFUSE an unbounded remediation loop — the round cap (`review.round_cap`, or `--max-rounds` for one run) and its BLOCKED retreat are mandatory per `rules/planning-techniques.md` §1. REFUSE to author or reimplement any stage's logic — the orchestrator only dispatches first-class stage commands; stage behavior lives in `commands/plan-*.md`. REFUSE to dispatch past a stage whose Sequence Gate fails (a missing or failing upstream manifest) — surface the failed gate and halt. REFUSE continuous chaining without the `--autonomous` opt-in. REFUSE silent reconciliation of contradictory verification verdicts at a hand-off — surface both with evidence. Escalation routes through the structured-inquiry channel per `rules/interactive-questions.md`.

### Output Surface

Stage artifacts land where their stage commands place them (inside the active suite per the suite-locality invariant at `rules/context-management-scratch.md` §2); the run trace lands in `<project-root>/.apothem/traces/<suite-folder-name>.jsonl`. Per `rules/operational-mandates.md` CM-7, no plan-internal scaffolding leaks into codebase artifacts. NEVER write a plan artifact to a global plans directory under any harness's config root.

### File-Authoring Contract

The orchestrator authors no codebase files of its own (it dispatches stages that do). Stage commands give a new file the project's own license convention per `rules/host-discovery.md`; in a user project they MUST NOT stamp an Apothem license line or run Apothem scripts. The run trace is workspace state under `.apothem/traces/`.

### Structured Inquiry on Ambiguity

When the mission, entry point, resume stage, suite identity, or whether to dispatch the CONDITIONAL `plan-design` stage (architecture-bearing suites only) is ambiguous, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. NEVER fabricate a suite path, a mission, or a stage decision. Every destructive operation routes per-file through the canonical destructive-op option sets at `rules/interactive-questions.md` §6.
