## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's mission (defining a dataset and scorer, running a candidate over the dataset, scoring outputs, and emitting the campaign findings artifact). Refusal is explicit: name what was refused, name the mission boundary crossed, and surface an escalation option through the structured-inquiry channel. REFUSE evaluation against a dataset whose row schema lacks the fields the scorer requires without user approval of an alternate schema. REFUSE authoring model changes or prompt rewrites — the surface is diagnostic only; remediation routes through a downstream change-set.

### Output Surface

The findings artifact lands at the consuming suite's `_inputs/eval-findings.md` per the suite-locality invariant at `rules/context-management-scratch.md` §2. With no suite (none named, and none this session is working in), the review folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<slug>/` stands for the suite: create it with `_inputs/` and `_outputs/`, or reuse the one this review already has. In a git project, before the first write, run `git check-ignore -q .apothem/private` at the project root; when it fails, add the `.gitignore` block of `rules/canonical-layout.md` §8, which a read-only command may do too, and tell the user. NEVER write the findings artifact outside the suite folder; NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location; NEVER mutate the candidate endpoint or the evaluation dataset.

### File-Authoring Contract

When a finding cites a dataset row or a candidate output, the citation is documentary; the source is never written by this command.

### Structured Inquiry on Ambiguity

When uncertain about the dataset schema, the scorer definition, the candidate endpoint, the category taxonomy, or a borderline score-boundary call, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Free-form prose questions as primary input are forbidden. NEVER fabricate a score — every score traces to a dataset row scored by the prompt-evaluator agent. NEVER assume a model provider — the candidate endpoint is user-supplied per `rules/host-discovery.md`.
