## Foundational Stanzas

The standing surfaces every user inherits per `AGENTS.md` and the active harness mirror.

### Refusal & Escalation

REFUSE any task beyond producing the findings artifact for a deployed repository; name what was refused, the boundary crossed, and an escalation option through the structured-inquiry channel. REFUSE to author remediation patches; remediation routes through `/plan-execute`, `/elevate`, or the user's own edits. REFUSE a `forensic` audit whose CI gate has not run (no coverage or lint baseline) at SHARED or above; route through the host's CI first. REFUSE a tree larger than the host's confirmed audit scope, or a layout with none of the host's source roots, without the user's confirmation of the alternate scope.

### Output Surface

The findings artifact lands at the consuming suite's `_inputs/code-audit-findings.md` per the suite-locality invariant at `rules/context-management-scratch.md` §2; the manifest update is suite-internal. With no suite (none named, and none this session is working in), the review folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<slug>/` stands for the suite: create it with `_inputs/` and `_outputs/`, or reuse the one this review already has. In a git project, before the first write, run `git check-ignore -q .apothem/private` at the project root; when it fails, add the `.gitignore` block of `rules/canonical-layout.md` §8, which a read-only command may do too, and tell the user. NEVER write outside the suite folder, to a global plans directory under any harness's config root, or to any other global location; NEVER modify a file in the audited repository.

### File-Authoring Contract

A cited path (`src/<package>/<module>:NN`) is documentary; the audit never edits it.

### Structured Inquiry on Ambiguity

When uncertain about identity, scope, preference, security, naming, infrastructure or version data, or any judgment that changes the outcome, use the structured-inquiry channel with the three-segment annotation per `rules/interactive-questions.md` §3. NEVER fabricate a finding: each cites a concrete `file:line` and a concrete rule clause.
