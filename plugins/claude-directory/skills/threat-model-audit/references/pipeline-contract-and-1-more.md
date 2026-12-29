## Pipeline Contract

**Pipeline position.** The last command of the audit chain; its PASS verdict completes the chain. It consumes the architectural surface plus the security-, dependency-, and supply-chain-audit findings, and emits read-only threat-model diagnostics for downstream remediation. It modifies no source.

**Audit-chain sequence.** Position **9 of 9 (final, terminal)**. **Upstream:** `/supply-chain-audit`. **Downstream:** none. Sequence: `/code-audit → /security-audit → /architecture-review → /ux-review → /a11y-audit → /docs-review → /dependency-audit → /supply-chain-audit → /threat-model-audit`.

**Handoff Manifest.**

- **Consumed.** The architectural surface — source layout, integration adapters, external-interface declarations, configuration (env vars, secrets, network endpoints, file-system paths), CI workflow surface (build/release trust boundaries). Plus the upstream audit-chain artifacts at `_inputs/security-audit-findings.md`, `_inputs/dependency-audit-findings.md`, and `_inputs/supply-chain-audit-findings.md` — the per-vulnerability inventory the threat model contextualizes. No upstream Handoff Manifest is required; when present, prior audit-chain attestations are read as context but do not gate execution.
- **Emitted.** The findings artifact at `_inputs/threat-model-audit-findings.md`, plus an optional Handoff Manifest augmentation carrying the per-threat finding count, per-severity breakdown, trust-boundary inventory, STRIDE-coverage matrix, per-axis attestation against the seven expertise axes, and the audit's `verified:` date.

**Pre-flight inquiry.** Phase 0 emits the typed inquiry set per `rules/authority-inquiry.md` when the surface is ambiguous (threat-actor taxonomy unstated; residual-risk acceptance authority undeclared; data-classification scheme absent). Each question carries the three-segment option annotation per `rules/interactive-questions.md` §3.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, whenever a call is genuinely uncertain: a severity on a boundary, the threat actor, the STRIDE category of a borderline path (Tampering against Elevation of privilege on a data write), whether a risk is accepted or still open, an axis attestation, or a gate bar marked `n/a`. Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`); every non-neutral recommendation cites a concrete-driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1. Batch questions up to the harness's own per-call limit; never trade a needed question for fewer interruptions.

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task exceeding this command's mission (the per-threat findings artifact for a deployed repository). Refusal is explicit: name what was refused, name the mission boundary crossed, and surface an escalation option through the structured-inquiry channel. REFUSE audit against a repository whose architecture is undocumented to the point where trust boundaries cannot be identified (the STRIDE walk presumes identifiable trust-boundary edges). REFUSE authoring remediation patches — the surface is diagnostic only; remediation routes through `/plan-execute` or user-initiated edits. REFUSE attributing a residual-risk acceptance to an authority the user has not adopted — surface as an inquiry instead.

### Output Surface

The findings artifact lands at the consuming suite's `_inputs/threat-model-audit-findings.md` per the suite-locality invariant (`rules/context-management-scratch.md` §2). With no suite (none named, and none this session is working in), the review folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<slug>/` stands for the suite: create it with `_inputs/` and `_outputs/`, or reuse the one this review already has. In a git project, before the first write, run `git check-ignore -q .apothem/private` at the project root; when it fails, add the `.gitignore` block of `rules/canonical-layout.md` §8, which a read-only command may do too, and tell the user. NEVER write outside the suite folder; NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location; NEVER modify any architectural artifact.

### File-Authoring Contract

Every architectural citation is documentary (`adapter:line` or `boundary:edge`); the underlying source is never written.

### Structured Inquiry on Ambiguity

Route through the structured-inquiry channel with the three-segment annotation (`rules/interactive-questions.md` §3) on any question the evidence does not settle about trust-boundary scope, focus boundary, borderline STRIDE-category severity, threat-actor classification, residual-risk attribution, or multi-axis attestation. Free-form prose questions as primary input are forbidden. NEVER fabricate findings — every finding cites a concrete trust-boundary edge, a STRIDE category, and (where applicable) a MITRE ATT&CK technique ID.
