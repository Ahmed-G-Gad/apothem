## Pipeline Contract

**Pipeline position.** Entry point of the audit chain, entered from `/plan-execute`'s handoff or directly. It consumes the deployed repository and emits the findings artifact the remediation surfaces read. It modifies no source.

**Audit-chain sequence.** **Upstream:** none from the chain (entered from `/plan-execute` or by the user). **Downstream:** `/security-audit`. Position 1 of 9 in the audit chain (`/code-audit → /security-audit → /architecture-review → /ux-review → /a11y-audit → /docs-review → /dependency-audit → /supply-chain-audit → /threat-model-audit`).

**Handoff Manifest.**

- **Consumed.** The consuming suite's `_inputs/handoff-manifest.yml` per `templates/handoff-manifest.yaml` when present (the per-phase reports and the deployment attestation); it is read as context and never gates the `craft` lens. Phase 0 reads the deployed repository's manifest as prerequisite evidence; under the `forensic` lens a failing CI gate blocks emission until resolved.
- **Emitted.** The same manifest augmented with the findings path, the per-severity counts (HIGH / MEDIUM / LOW), the per-phase tool-output attestations (type-checker exit code, dead-code count, duplicate count, coverage report path) and the validation-gate block.

**Pre-flight inquiry set.** Phase 0 and Phase 1 emit the typed inquiry set per `rules/authority-inquiry.md`: a missing or ambiguous source tree, a `--focus` path that does not exist, unclear module boundaries, undeclared layer assignments, a missing coverage baseline, or unconfirmed severity thresholds. Each surfaces through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3.

**Pre-emission gate.** The last phase runs the pre-emission gate per `rules/pre-emission-gate.md` on the candidate artifact; the attestation block lands inside it, and any failing bar blocks promotion per the gate rule's §3.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, whenever a call is genuinely uncertain: a severity on a boundary, a layer assignment, dead code that may be public API, a duplicate-consolidation choice, an idiom-conformance call, an axis attestation, or a gate bar marked `n/a`. Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`); every non-neutral recommendation cites a concrete-driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1 (locked decision · named risk · named constraint · open-question posture · rule citation · observed ecosystem state). Batch questions up to the harness's own per-call limit; never trade a needed question for fewer interruptions.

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
