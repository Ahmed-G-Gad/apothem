## Pipeline Contract

**Pipeline position.** The audit chain's security slot. This command consumes the deployed repository at its current HEAD and emits the security-audit findings artifact downstream users consume during audit-chain triage. It does not feed a further `/plan` stage; its output is the adopted record of the security posture at audit time.

**Audit-chain sequence position.** **Upstream:** `/code-audit`. **Downstream:** `/architecture-review`. Position 2 of 9 in the audit-chain linear sequence (`/code-audit → /security-audit → /architecture-review → /ux-review → /a11y-audit → /docs-review → /dependency-audit → /supply-chain-audit → /threat-model-audit`).

**Handoff Manifest.**

- **Consumed.** The consuming suite's `_inputs/handoff-manifest.yml` per the schema at `src/apothem/schemas/handoff-manifest.yaml` when invoked from a plan-suite context. The manifest names the repository path, the audit scope (full / focused via `--focus`), and any prior audit's findings artifact for delta comparison.
- **Emitted.** The same manifest augmented with the findings-artifact path (`_inputs/security-audit-findings.md`), the per-category severity counts (HIGH / MEDIUM / LOW), the OWASP ASVS coverage attestation, the CWE Top 25 coverage attestation, and the Phase 5 validation-gate attestation block.

**Pre-flight inquiry set.** Phase 0 (Input Ingest) emits the typed inquiry set per `rules/authority-inquiry.md`. Every authority-bearing audit decision — secrets-rotation cadence, accepted-risks list, trusted-action allowlist, MCP-server auth endpoint specifics, false-positive triage outcomes — surfaces as a structured-inquiry invocation with the three-segment option annotation per `rules/interactive-questions.md` §3.

**Pre-emission gate.** Phase 5 (Findings Emission + Validation Gate) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate findings artifact before promotion. The gate attestation block is recorded inside the emitted findings artifact and surfaced in the Handoff Manifest. Failure on any bar blocks promotion until resolved per the iterate-on-failure protocol at the gate rule's §3.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, whenever a call is genuinely uncertain: a severity on the HIGH/MEDIUM boundary, an accepted risk, a false-positive disposition, a dependency-CVE waiver, a static-analysis triage, or a gate bar marked `n/a`. Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`); every non-neutral recommendation cites a concrete-driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1. Batch questions up to the harness's own per-call limit; never trade a needed question for fewer interruptions.
