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

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task exceeding this command's mission (the per-page accessibility findings artifact for a deployed web surface against WCAG 2.2 AA). Refusal is explicit: name what was refused, name the mission boundary crossed, and surface an escalation option through the structured-inquiry channel. REFUSE audit against a surface whose page set is genuinely unbounded without user-supplied focus narrowing (the crawl must terminate). REFUSE authoring remediation patches — the surface is diagnostic only; remediation routes through `/plan-execute` or user-initiated edits. REFUSE audit against a higher conformance level (WCAG 2.2 AAA) without explicit user approval — WCAG 2.2 AA is the default.

### Output Surface

The findings artifact lands at the consuming suite's `_inputs/a11y-audit-findings.md` per the suite-locality invariant (`rules/context-management-scratch.md` §2). With no suite (none named, and none this session is working in), the review folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<slug>/` stands for the suite: create it with `_inputs/` and `_outputs/`, or reuse the one this review already has. In a git project, before the first write, run `git check-ignore -q .apothem/private` at the project root; when it fails, add the `.gitignore` block of `rules/canonical-layout.md` §8, which a read-only command may do too, and tell the user. NEVER write outside the suite folder; NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location; NEVER modify any rendered page or underlying source.

### File-Authoring Contract

Every page/URL citation is documentary (`page:selector`); the underlying source file is never written.

### Structured Inquiry on Ambiguity

Route through the structured-inquiry channel with the three-segment annotation (`rules/interactive-questions.md` §3) on any question the evidence does not settle about page-set scope, focus boundary, borderline contrast / focus-visibility / heading-hierarchy severity, or multi-axis attestation. Free-form prose questions as primary input are forbidden. NEVER fabricate findings — every finding cites a concrete `page:selector` (or `page:line` for source-mapped findings), a WCAG 2.2 success criterion, and the detecting tool with its own rule identifier (for example an axe-core rule ID, a Pa11y issue ID or a Lighthouse audit ID), or the manual check that found it.
