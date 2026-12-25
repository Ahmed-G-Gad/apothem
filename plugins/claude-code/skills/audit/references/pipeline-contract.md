## Pipeline Contract

**Pipeline position.** Orchestrator over the nine-command audit chain; the single-call entry for the sweep. It consumes an audit target (a repository path) and a dimension set, fans the dimensions out in parallel, and emits one synthesized findings report plus a deterministic result surface and run trace. It is distinct from `/plan-audit` (audit and fix of a *plan suite*), `/elevate` (whole-repository critique **and remediation**, with a hardening scope and release gate) and `/release check` (one READY / BLOCKED verdict): `/audit` is the report-only, multi-dimension findings sweep.

**Consumed.** The user's target path; the `--dimensions` scope; the `--autonomous` opt-in; the `--verify-panel N` budget. Each dispatched audit consumes the repository surface its own contract defines.

**Emitted.** The per-dimension findings artifacts (owned by each audit command, at the consuming suite's `_inputs/`), plus: the synthesized, deduplicated, severity-triaged report; the per-dimension verified findings with evidence; the pre-emission gate attestation; the verifier ledger (every dropped finding with its lens and reason); the run trace (dimensions run, verdicts, dedup decisions); and one recommended next move (route HIGH findings to remediation).

**Pre-flight inquiry.** The Frame phase emits the typed inquiry set per `rules/authority-inquiry.md` when the target or dimension set is underspecified (which repository, which dimensions, scope direction). The `--autonomous` opt-in is itself confirmed before continuous parallel dispatch engages.

**Pre-emission gate.** Each audit runs its own fifteen-bar gate per `rules/pre-emission-gate.md`; this command does not repeat a dimension's gate, but runs the fifteen bars over the final synthesized report.
