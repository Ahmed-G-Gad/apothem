## Pipeline Contract

**Pipeline position.** Entry point of the audit chain, entered from `/plan-execute`'s handoff or directly. It consumes the deployed repository and emits the findings artifact the remediation surfaces read. It modifies no source.

**Audit-chain sequence.** **Upstream:** none from the chain (entered from `/plan-execute` or by the user). **Downstream:** `/security-audit`. Position 1 of 9 in the audit chain (`/code-audit → /security-audit → /architecture-review → /ux-review → /a11y-audit → /docs-review → /dependency-audit → /supply-chain-audit → /threat-model-audit`).

**Handoff Manifest.**

- **Consumed.** The consuming suite's `_inputs/handoff-manifest.yml` per `src/apothem/schemas/handoff-manifest.yaml` when present (the per-phase reports and the deployment attestation); it is read as context and never gates the `craft` lens. Phase 0 reads the deployed repository's manifest as prerequisite evidence; under the `forensic` lens a failing CI gate blocks emission until resolved.
- **Emitted.** The same manifest augmented with the findings path, the per-severity counts (HIGH / MEDIUM / LOW), the per-phase tool-output attestations (type-checker exit code, dead-code count, duplicate count, coverage report path) and the validation-gate block.

**Pre-flight inquiry set.** Phase 0 and Phase 1 emit the typed inquiry set per `rules/authority-inquiry.md`: a missing or ambiguous source tree, a `--focus` path that does not exist, unclear module boundaries, undeclared layer assignments, a missing coverage baseline, or unconfirmed severity thresholds. Each surfaces through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3.

**Pre-emission gate.** The last phase runs the pre-emission gate per `rules/pre-emission-gate.md` on the candidate artifact; the attestation block lands inside it, and any failing bar blocks promotion per the gate rule's §3.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, whenever a call is genuinely uncertain: a severity on a boundary, a layer assignment, dead code that may be public API, a duplicate-consolidation choice, an idiom-conformance call, an axis attestation, or a gate bar marked `n/a`. Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`); every non-neutral recommendation cites a concrete-driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1 (locked decision · named risk · named constraint · open-question posture · rule citation · observed ecosystem state). Batch questions up to the harness's own per-call limit; never trade a needed question for fewer interruptions.
