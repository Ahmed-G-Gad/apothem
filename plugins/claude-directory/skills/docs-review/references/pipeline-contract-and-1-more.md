## Pipeline Contract

**Pipeline position.** The audit chain's documentation slot. The command consumes the deployed documentation corpus state — every Markdown page under the host docs source plus the host's adopted documentation singletons — and emits the findings artifact downstream remediation cycles consume. The command does not modify source; the findings are read-only diagnostics.

**Audit-chain sequence position.** **Upstream:** `/a11y-audit`. **Downstream:** `/dependency-audit`. Position 6 of 9 in the audit-chain linear sequence (`/code-audit → /security-audit → /architecture-review → /ux-review → /a11y-audit → /docs-review → /dependency-audit → /supply-chain-audit → /threat-model-audit`).

**Handoff Manifest.**

- **Consumed.** The repository's documentation corpus (every Markdown and MDX page under the project's docs source, plus the root-level documentation singletons). No upstream manifest is required; the command operates against the on-disk state. When the consuming suite carries a Handoff Manifest at `_inputs/handoff-manifest.yml`, the prior audit-chain attestations are read as context but do not gate execution.
- **Emitted.** The findings artifact at `_inputs/docs-review-findings.md` plus an optional Handoff Manifest augmentation with the per-page finding count, the per-severity breakdown, the per-dimension-failure breakdown (against the ten dimensions), the per-axis attestation against the seven expertise axes, and the review's `verified:` date.

**Pre-flight inquiry set.** Phase 0 (Input Ingest) emits the typed inquiry set per `rules/authority-inquiry.md` when the documentation-corpus shape is ambiguous (e.g., the docs source directory is absent, the focus argument points at a non-existent path, the host's docs-site generator is not host-discoverable). Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel, with the three-segment option annotation per `rules/interactive-questions.md` §3, when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, whenever a call is genuinely uncertain: a severity on a boundary, a hedge that may be deliberate, what to do about a broken link or stale citation, an axis attestation, or a gate bar marked `n/a`. Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`); every non-neutral recommendation cites a concrete-driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1. Batch questions up to the harness's own per-call limit; never trade a needed question for fewer interruptions.

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (producing the per-page documentation findings artifact for a deployed repository). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel. REFUSE review against a corpus whose shape diverges from the host-adopted docs source plus root-singletons layout without user approval of the alternate scope. REFUSE authoring remediation patches — the command's surface is diagnostic only; remediation routes through `/plan-execute` or user-initiated edits.

### Output Surface

The findings artifact lands at the consuming suite's `_inputs/docs-review-findings.md` per the suite-locality invariant at `rules/context-management-scratch.md` §2. With no suite (none named, and none this session is working in), the review folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<slug>/` stands for the suite: create it with `_inputs/` and `_outputs/`, or reuse the one this review already has. In a git project, before the first write, run `git check-ignore -q .apothem/private` at the project root; when it fails, add the `.gitignore` block of `rules/canonical-layout.md` §8, which a read-only command may do too, and tell the user. NEVER write the findings artifact outside the suite folder; NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location; NEVER modify any documentation page — the command is read-only against the corpus.

### File-Authoring Contract

When a finding cites a documentation page, the citation is documentary (`file:line` or `file:heading-anchor`); the underlying source is never written by this command.

### Structured Inquiry on Ambiguity

When uncertain about corpus scope, focus boundary, severity assignment on borderline hedge / passive-voice / heading-hierarchy findings, broken-link disposition, or axis-of-attention attestation on multi-axis findings, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Free-form prose questions as primary input are forbidden. NEVER fabricate findings — every finding cites a concrete `file:line` (or `file:anchor`) and a concrete rule clause from the Markdown craft rule or a specific dimension from the ten-dimension catalog.
