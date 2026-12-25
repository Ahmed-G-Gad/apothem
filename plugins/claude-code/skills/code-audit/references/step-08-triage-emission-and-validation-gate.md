### Phase 5 — Triage, Emission and Validation Gate

**Triage.** Re-read each draft against its cited `file:line` and drop any the source does not support, keeping a dropped-draft ledger (`Draft ID` · `File:Line` · reason). A second read on the same model that repeats a finding adds coverage, not independent confirmation; confirm a contested finding with a different lens (a grep for callers, a test run, a rule clause). Assign `{HIGH, MEDIUM, LOW}` with a concrete-driver rationale per `rules/interactive-questions-canonical-shapes.md` §3.2.1:

- **HIGH** — security exposure, correctness defect (a wrong result, swallowed errors, shared mutable defaults, races) or supply-chain risk. Cites observed state or a named constraint.
- **MEDIUM** — maintainability regression (god class, feature envy, unexplained escape-hatch types), divergence from an adopted convention, or an undocumented public function. Cites a rule or observed state.
- **LOW** — readability friction (a vague name such as `data` or `handler`), an inelegant form, or a minor magic number off the critical path. Cites a rule.

Every finding names the axes it touches (Architecture · Concurrency · Performance · Security · Testing · Tooling · Observability); a finding touching none is aesthetic and defaults to LOW unless the user confirms otherwise. A finding on a severity boundary goes to the user with both severities and their drivers.

**Emit** `_inputs/code-audit-findings.md`:

1. **`## §1 Executive Summary`** — scope, lens and narrowing; counts per severity; per-axis and per-language distribution; per-phase tool attestations.
2. **`## §2 HIGH-Severity Findings`**, **`## §3 MEDIUM`**, **`## §4 LOW`** — each finding: `Finding ID` (`CA-NNN`) · `File:Line` range · lens · rule clause · axes · rationale · remediation pointer (the rule clause naming the fix, never the fix) · reversibility note · recurrence count.
3. **`## §5 Findings Index`** — by ID, sorted by severity, with `File:Line` · severity · axes · rule clause.
4. **`## §6 Per-Phase Tool-Output Attestations`** — each tool invocation, exit code and parsed count.
5. **`## §7 Dropped Drafts`** — the ledger; an empty ledger says so.
6. **`## §8 Open Audit Questions`** — each deferred question with its recommended option.
7. **`## §9 Validation Gate Outcome`** and **`## §10 Bindings`**.

Above the `files.large_output_lines` setting (default 500) write section by section per `rules/large-files.md`: plan the sections, write the first, append the rest, and check each boundary.

**Validation gate.** Run the gate per `rules/pre-emission-gate.md` (per-bar table at `rules/pre-emission-gate-bars.md` §1), one `pass | n/a (reason)` line per bar. Audit-specific bars: authority (`rules/authority-inquiry.md`: every finding cites a verified `file:line`, nothing invented, no unfilled placeholder); option annotation (`rules/interactive-questions-detail.md`: every severity, layer and dead-code call carries `**Recommended**` with a concrete driver); bidirectional binding (`rules/bidirectional-binding.md`: the index cites every finding, no orphan IDs); systemic participation (`rules/systemic-participation.md`: upstream repository and `/plan-execute`, downstream `/security-audit` and remediation, peers in the audit chain, enforcers the host's checkers). Not applicable, with the reason recorded: sprint apparatus (one review surface), code craft of emitted code (none emitted), production readiness (applies at remediation), visual leverage (unless a structural defect warrants a diagram per `rules/visual-leverage.md`). Iterate on failure within the `review.round_cap` setting (default 3), then report BLOCKED.
