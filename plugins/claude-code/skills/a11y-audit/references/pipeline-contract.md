## Pipeline Contract

**Pipeline position.** The audit chain's accessibility slot. It consumes the deployed web surface state — every reachable rendered page under the user-supplied root — and emits read-only accessibility diagnostics for downstream remediation. It modifies no source.

**Audit-chain sequence.** Position **5 of 9**. **Upstream:** `/ux-review`. **Downstream:** `/docs-review`. Sequence: `/code-audit → /security-audit → /architecture-review → /ux-review → /a11y-audit → /docs-review → /dependency-audit → /supply-chain-audit → /threat-model-audit`.

**Handoff Manifest.**

- **Consumed.** The deployed web surface (filesystem path to a rendered static site, staging URL, or production URL). No upstream manifest is required; the command operates against deployed state. When a Handoff Manifest exists at `_inputs/handoff-manifest.yml`, prior audit-chain attestations are read as context but do not gate execution.
- **Emitted.** The findings artifact at `_inputs/a11y-audit-findings.md`, plus an optional Handoff Manifest augmentation carrying the per-page finding count, per-severity breakdown, per-WCAG-criterion attestation, per-axis attestation against the seven expertise axes, and the audit's `verified:` date.

**Pre-flight inquiry.** Phase 0 emits the typed inquiry set per `rules/authority-inquiry.md` when the deployed-surface shape is ambiguous (the root URL returns no reachable pages; the focus argument points at a non-existent page; the rendered site requires authentication credentials the audit does not carry). Each question carries the three-segment option annotation per `rules/interactive-questions.md` §3.

### Design-Critique Handoff

When the request is a visual design critique of a UI (a design review, or what is wrong with a screen) rather than a WCAG 2.2 AA sweep, this command by default hands that critique to the `design-critic` subagent through the Agent tool, which looks at the screen with fresh eyes: pass it the UI in scope (code paths, screenshots, or the page URL), and use its report as the critique result. For one small component, or where no subagent can start, critique it inline and say so in the report.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, whenever a call is genuinely uncertain: a severity on a boundary, a WCAG criterion whose exception may apply, an axis attestation, or a gate bar marked `n/a`. Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`); every non-neutral recommendation cites a concrete-driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1. Batch questions up to the harness's own per-call limit; never trade a needed question for fewer interruptions.
