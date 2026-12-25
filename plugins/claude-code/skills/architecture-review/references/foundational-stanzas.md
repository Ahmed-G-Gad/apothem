## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (producing the architectural-integrity findings report for the target repository against its design artifact). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel. When the design artifact at `_inputs/design.md` is absent, STOP at the Phase 0 design-artifact gate; continue without one only on the user's explicit choice there. REFUSE review whose audit surface exceeds the design's adopted scope — surface the scope drift as an inquiry. REFUSE proposing redesigns or remediation patches inside the findings report — findings name violations; remediation is downstream.

### Output Surface

The findings report lands at the consuming suite's `_inputs/architecture-review-findings.md` per the suite-locality invariant at `rules/context-management-scratch.md` §2. With no suite (none named, and none this session is working in), the review folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<slug>/` stands for the suite: create it with `_inputs/` and `_outputs/`, or reuse the one this review already has. In a git project, before the first write, run `git check-ignore -q .apothem/private` at the project root; when it fails, add the `.gitignore` block of `rules/canonical-layout.md` §8, which a read-only command may do too, and tell the user. NEVER write the findings report outside the suite folder, and never to an `_inputs/` folder at the repository root; NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location; NEVER modify any source file in the target repository — review is read-only on code.

### File-Authoring Contract

When the report incidentally references a codebase artifact path (a source module flagged as a finding's target), that reference is documentary; the code artifact is modified later at remediation time and routes through its own per-language code-craft rule then.

### Structured Inquiry on Ambiguity

When uncertain about identity / scope / preference / security / naming / infrastructure / version data — or about any audit-boundary or severity-classification call that materially affects the findings outcome — route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Free-form prose questions as primary input are forbidden. NEVER fabricate authoritative data. The Phase 1 design-to-code traceability walk and Phase 2 layer-boundary integrity audit are the dominant inquiry surfaces; every undesigned-component and every layer-boundary edge case surfaces there.
