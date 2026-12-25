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
