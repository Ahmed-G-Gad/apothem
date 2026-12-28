### Phase C — Per-File Craft Walk (`craft` lens)

Apply the code-craft floor to each file, then the ten-dimension check across all. The floor is language-neutral; a per-language binding adds detail where the host uses that language.

| File class | Rule | Checks |
| ---------- | ---- | ------ |
| Source code, any language | `rules/code-craft-conventions.md`, plus the language's own binding where one exists (`rules/code-craft-python.md`, `rules/code-craft-shell.md`) | Single responsibility · types as strong as the language allows · comments and docstrings per the universal floor of `rules/code-craft-conventions.md` §5 · specific error handling, no swallowed errors · no hardcoded secrets, injection or unsafe deserialization · named constants for magic numbers · the host's formatter, linter and type-checker clean |
| Scripts (any shell) | the same floor plus the shell binding | Strict mode on · variables quoted · no evaluation of untrusted input · deterministic error handling · the host's script analyzer clean |
| Prose and markup | `rules/code-craft-markdown.md` | Purpose-driven structure · each sentence earns its place · precise and unhedged · voice by the project's style guide, active by default · heading hierarchy · language tags on code blocks |
| Configuration and data | `rules/code-craft-conventions.md` | Host discovery · sibling convergence · the universal floor |

Review removals as closely as additions. When `--focus` narrows the walk to a change set, read what was removed (dropped validations, deleted tests, widened error handling, retired files and their callers); a removal that orphans a caller, doc or test is a finding. Zero findings for a file, or for the tree, is a valid result; record the file as walked and never stretch a LOW to fill a quiet file.

**Guard-class taxonomy.** The clean-code, test and docs failure classes (swallowed or catch-all errors, hardcoded success returns, invented APIs, premature abstraction, silent contract changes; mock-boundary violations, duplicate test bodies, hollow assertions, untested changed behavior; invented symbols, broken samples, docs-versus-code drift) are owned by `skills/surgical-guard` Stage 2 and applied here as the finding lens. `surgical-guard` guards a change before it lands; this lens audits the deployed tree.

**Externalize** per-file drafts at `_inputs/code-audit-per-file/` with `file:line` citations before triage.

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
