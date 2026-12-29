## Pipeline Contract

**Pipeline position — mid-chain.** This command sits between `/plan-generate` (upstream producer) and `/plan-design (CONDITIONAL — architecture-bearing suites only) → /plan-verify → /plan-execute` (downstream consumers; for non-architecture-bearing suites, the `/plan-verify` readiness check consumes the reviewed suite directly). Canonical sequence: `/plan-spec → /plan-generate → /plan-review → /plan-design (CONDITIONAL) → /plan-verify (readiness) → /plan-execute → /plan-verify (conformance) → /plan-doc → /plan-verify (closing)`; `/plan-status` is orthogonal read-only at any point. It consumes the generated suite plus its emitted Handoff Manifest, applies forensic audit and refinement, and emits an updated Manifest carrying the review verdict.

**Stage files.** This is a Review stage of `rules/stage-files.md` §1: it reads the spec and the suite and writes its scorecards and findings; it changes an earlier stage's file only through an agreed, recorded revision.

**Handoff Manifest.**

- **Consumed.** `{suite}/_inputs/handoff-manifest.yml` per `templates/handoff-manifest.yaml`. The upstream manifest carries the suite-generation outcome (phase counts, dependency-graph hash, scorecard verdicts, spec-version pin) and the four-discipline attestation block from `/plan-spec`. `/plan-review` refuses to proceed when the upstream manifest's `refuses_to_proceed_if` preconditions fail.
- **Emitted.** The same manifest path, augmented with the review outcome — Review Scorecards verdicts (Prose Fidelity, Internal Consistency, Completeness, Quality, Risk, Standards, Domain, Architecture, Creative Quality), per-finding severity counts, the Review Scope (which dimensions were audited; relevant when `--focus` is narrower than `all`), and the unaudited-dimensions list. Downstream `/plan-execute` reads the Review Scorecards to gate execution at SHARED+ seriousness.

**Pre-flight inquiry set.** Step 7 (User Clarification Batches) emits the inquiry set as part of audit-finding disposition — every finding whose handling is genuinely uncertain surfaces via the structured-inquiry channel per `rules/interactive-questions.md`. The pre-flight surface is canonicalized here so review-time inquiries surface before the audit fires (Step 1, Load Plan Suite), not only after it completes; the upfront surface inventories authoritative-data gaps the audit would otherwise stall on. The post-audit batches in Step 7 retain their per-finding disposition role.

**Pre-emission gate.** Step 12 (Artifacts and Handoff) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the emitted review report, the updated PLAN-NOTES.md scorecards, and the augmented Manifest. The gate attestation block is recorded in the review report and surfaced in the Manifest. Failure on any bar blocks the report's promotion until resolved.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, only when the answer is genuinely uncertain and changes the result (`rules/interactive-questions-detail.md` §When to ask): a severity on a boundary, a fix with real trade-offs, a finding that may be deliberate, or an authority datum found nowhere. Otherwise decide from the evidence, say what was decided and why, and record it in PLAN-NOTES.md. Always ask before using an identity, a scope direction, a security posture or a public name that no source settles, on a REINTERPRETED prose-fidelity finding, and at the Step 9 approval, without which no revision applies. Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`), and every non-neutral `recommendation:` cites a driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1. Batch related questions, up to the harness's own per-call limit. Treat the generated suite as unproven under the Blind Review Mandate: look for every gap and settle each one, never silently. Questions come during Steps 4 (Gap Analysis), 5 (Risk Assessment), 7 (User Clarification Batches) and 8 (Propose Revisions); the closing question fires only when something is still open (see § Step 11.5: End-of-Command Synthesis in `skills/plan-suite/plan-review-workflow.md`).

## Foundational Stanzas

The four standing surfaces every user inherits per the canonical project voice at `AGENTS.md` plus the active harness mirror — honored inline here, not by cross-reference alone.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's mission (forensic audit and refinement of an existing plan suite — prose fidelity / internal consistency / quality / risk / standards / domain / architecture). Refusal is explicit: name what was refused, name the mission boundary crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md` (three-segment annotation; never free-form prose as primary input). The Blind Review Mandate forbids inherited trust from prior generation; any pressure to soften a finding because the user generated the plan themselves is itself a refusable scope-overreach.

### Output Surface

Review outputs are plan-suite-internal: scorecards write to `<project-root>/.apothem/plans/{suite}/PLAN-NOTES.md` `## Review Scorecards`, the Review Summary writes to `<project-root>/.apothem/plans/{suite}/PROGRESS.md`, the augmented Manifest writes to `<project-root>/.apothem/plans/{suite}/_inputs/handoff-manifest.yml`, concise per-finding revision-impact maps land in PLAN-NOTES.md, and durable large review reports or evidence tables land in `<project-root>/.apothem/plans/{suite}/_outputs/` per the suite-locality invariant at `rules/context-management-scratch.md` §2 (which governs `_inputs/`, `_outputs/`, and `_spec/` siblings). Findings disposition surfaces via structured-inquiry invocations whose answers are externalized to PLAN-NOTES.md inline. NEVER write review artifacts outside the suite folder, NEVER write to a global plans directory under any harness config root, and NEVER write to any other global-ecosystem location.

### File-Authoring Contract

An orchestrator that materializes this command's findings into a non-plan artifact (a separate audit report at the host's documentation surface, for example) gives the new file the project's own license convention per `rules/host-discovery.md`.

### Structured Inquiry on Ambiguity

When uncertain about identity / scope / preference / security / naming / infrastructure / version data — or any branch-point, deletion decision, or judgment call that materially affects the outcome — route the resolution through the structured-inquiry channel with the three-segment annotation per `rules/interactive-questions.md` §3 (rationale / recommendation / default-pointer). Free-form prose questions as primary input are forbidden. NEVER fabricate authoritative data. Step 7 (User Clarification Batches) is the dominant inquiry surface — every finding whose handling is genuinely uncertain surfaces through one batched invocation per thematic group; per-revision approval at Step 9 routes through the standard channel. REINTERPRETED prose-fidelity findings always require user confirmation.
