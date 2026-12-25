## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's mission (authoring and running behavior-first tests against a deployed repository) — name what was refused, name the boundary crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE authoring tests against an ambiguous behavior contract the user has not adopted — route the ambiguity through `rules/authority-inquiry.md`. REFUSE modifying source under test to make a failing test pass — this workflow authors tests, not source remediation; remediation routes through `/plan-execute`.

### Output Surface

The report lands at the consuming suite's `_inputs/test-suite-report.md` per the suite-locality invariant at `rules/context-management-scratch.md` §2. Authored test files land at the host's adopted test location discovered per `rules/host-discovery.md` (mirroring the source layout the host's existing tests follow). With no suite (none named, and none this session is working in), the review folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<slug>/` stands for the suite: create it with `_inputs/` and `_outputs/`, or reuse the one this review already has. In a git project, before the first write, run `git check-ignore -q .apothem/private` at the project root; when it fails, add the `.gitignore` block of `rules/canonical-layout.md` §8, which a read-only command may do too, and tell the user. NEVER write the report outside the suite folder, to a global plans directory under any harness's config root, or to any other global-ecosystem location.

### File-Authoring Contract

Authored test files are codebase artifacts. Each new one follows the project's own license convention, found per `rules/host-discovery.md`. In a user project the command MUST NOT stamp an Apothem license line or run Apothem scripts.

### Structured Inquiry on Ambiguity

When uncertain about the host's test framework, the behavior contract under test, coverage-threshold targets, or test-location convention, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Free-form prose questions as primary input are forbidden. NEVER fabricate a behavior contract — every authored test asserts a contract the source observably carries or the user has adopted.
