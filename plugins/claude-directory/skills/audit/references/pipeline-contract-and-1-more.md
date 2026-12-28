## Pipeline Contract

**Pipeline position.** Orchestrator over the nine-command audit chain; the single-call entry for the sweep. It consumes an audit target (a repository path) and a dimension set, fans the dimensions out in parallel, and emits one synthesized findings report plus a deterministic result surface and run trace. It is distinct from `/plan-audit` (audit and fix of a *plan suite*), `/elevate` (whole-repository critique **and remediation**, with a hardening scope and release gate) and `/release check` (one READY / BLOCKED verdict): `/audit` is the report-only, multi-dimension findings sweep.

**Consumed.** The user's target path; the `--dimensions` scope; the `--autonomous` opt-in; the `--verify-panel N` budget. Each dispatched audit consumes the repository surface its own contract defines.

**Emitted.** The per-dimension findings artifacts (owned by each audit command, at the consuming suite's `_inputs/`), plus: the synthesized, deduplicated, severity-triaged report; the per-dimension verified findings with evidence; the pre-emission gate attestation; the verifier ledger (every dropped finding with its lens and reason); the run trace (dimensions run, verdicts, dedup decisions); and one recommended next move (route HIGH findings to remediation).

**Pre-flight inquiry.** The Frame phase emits the typed inquiry set per `rules/authority-inquiry.md` when the target or dimension set is underspecified (which repository, which dimensions, scope direction). The `--autonomous` opt-in is itself confirmed before continuous parallel dispatch engages.

**Pre-emission gate.** Each audit runs its own fifteen-bar gate per `rules/pre-emission-gate.md`; this command does not repeat a dimension's gate, but runs the fifteen bars over the final synthesized report.

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE to remediate: `/audit` is report-only; it surfaces and routes findings but never edits source (remediation is `/elevate`'s remit or the owning surface's). REFUSE to author or reimplement any audit's logic; the orchestrator only dispatches the review commands. REFUSE silent reconciliation of contradictory verdicts on a finding; show both with their evidence. REFUSE continuous parallel dispatch without the `--autonomous` opt-in. Escalation routes through the structured-inquiry channel (`rules/interactive-questions.md`).

### Output Surface

Per-dimension findings artifacts land where their audit commands place them (the consuming suite's `_inputs/` per the suite-locality invariant at `rules/context-management-scratch.md` §2); the synthesized report lands at `{suite}/_outputs/audit-report-<date>.md`, and the step trace at `<project-root>/.apothem/traces/<run-id>.jsonl`. With no suite (none named, and none this session is working in), the review folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<slug>/` stands for the suite: create it with `_inputs/` and `_outputs/`, or reuse the one this review already has. In a git project, before the first write, run `git check-ignore -q .apothem/private` at the project root; when it fails, add the `.gitignore` block of `rules/canonical-layout.md` §8, which a read-only command may do too, and tell the user. Name that one folder in every dispatch brief as the suite folder, so the findings artifacts land in its `_inputs/` and the report in its `_outputs/`. Per `rules/operational-mandates.md`, no plan-internal scaffolding leaks into codebase artifacts. NEVER write an audit artifact to a global plans directory under any harness's config root.

### File-Authoring Contract

The orchestrator authors no codebase files of its own (it dispatches report-only audits that author findings artifacts). Any non-plan artifact follows the project's own license convention per `rules/host-discovery.md`; in a user project the orchestrator MUST NOT stamp an Apothem license line or run Apothem scripts.

### Structured Inquiry on Ambiguity

Route through the structured-inquiry channel with the three-segment annotation (`rules/interactive-questions.md` §3) when the target repository, the dimension scope, or a finding's in-scope status is ambiguous. NEVER fabricate a target path, a dimension, or a finding.
