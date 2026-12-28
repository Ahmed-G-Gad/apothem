## Pipeline Contract

**Pipeline position.** **Wrapping / orthogonal.** The canonical sequence is `/plan-spec → /plan-generate → /plan-review → /plan-design (CONDITIONAL) → /plan-verify (readiness) → /plan-execute → /plan-verify (conformance) → /plan-doc → /plan-verify (closing)`. `/plan-audit` encompasses its first three stages, `/plan-spec → /plan-generate → /plan-review`, and adds an active remediation loop. Invocable at any point; it inspects state and runs only the missing stages. It never executes phase implementation work — it leaves the suite ready for the `/plan-verify` readiness check that gates `/plan-execute`.

**Stage files.** Audit findings are a Review-stage record of `rules/stage-files.md` §1: each fix lands in the stage file that owns it, and the audit report names the files it read.

**Consumed.** The target suite's `_spec/spec.md`, `_inputs/handoff-manifest.yml`, infrastructure files, `phases/**/PHASE.md`, and any existing phase reports.

**Emitted.** A persistent, bounded report at `<suite>/_outputs/audit-report-<YYYY-MM-DD>.md`; an updated handoff manifest carrying the zero-finding verdict, the open-finding count, the remediation ledger, and any maintenance routing; and a non-zero terminal status when residual findings remain.
