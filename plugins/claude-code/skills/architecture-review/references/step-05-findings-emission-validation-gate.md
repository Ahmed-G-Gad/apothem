### Phase 4 — Findings Emission + Validation Gate

Emit the suite's `_inputs/architecture-review-findings.md` with the sections:

1. **`## §1 Executive Summary`** — mission + audited surface counts (components · files per layer · cross-package edges) + per-severity tally (HIGH / MEDIUM / LOW).
2. **`## §2 Findings — HIGH Severity`** — one subsection per finding: identifier (`F-H<N>`), title, design-section back-reference, code-surface evidence (file:line-range), concrete-driver rationale per `rules/interactive-questions-canonical-shapes.md` §3.2.1, recommended remediation surface (the downstream phase that owns the fix). Order by impact: the layer the others depend on first (with the default layers: domain > application > infrastructure > presentation), then by the number of dependents.
3. **`## §3 Findings — MEDIUM Severity`** — §2 shape (`F-M<N>`).
4. **`## §4 Findings — LOW Severity`** — §2 shape (`F-L<N>`).
5. **`## §5 Per-Layer Attestation`** — one subsection per audited layer with a layer-integrity verdict (PASS · WATCH · FAIL) and its load-bearing finding identifiers.
6. **`## §6 Expertise-Axes Coverage`** — per-axis verdict against the seven expertise axes (`rules/cognitive-identity.md` §1).
7. **`## §7 Drift Report`** — every place the code and the design document disagree, in both directions: design elements with no code (unbuilt or removed), code with no design element (undocumented growth), and renamed, moved or re-layered elements. Each row names the design section, the code location, the direction of drift, and whether the fix belongs in the code or in the design. A drift-free result is stated as such.
8. **`## §8 Validation Gate Outcome`** — the fifteen-bar gate attestation block per `rules/pre-emission-gate-bars.md` §2.
9. **`## §9 Bindings`** — the report's outward bindings (upstream design artifact; downstream remediation phases).

Apply incremental generation per `rules/large-files.md` above the `files.large_output_lines` setting (default 500) (plan sections first; Write the first; Edit-append the rest; verify transition coherence at each boundary).

**Validation gate.** Run the fifteen-bar gate per `rules/pre-emission-gate.md`; the per-bar table is at `rules/pre-emission-gate-bars.md` §1. Architecture-review deltas: **Authority** (every cited file path, line range, and import statement is verified to exist; zero fabrication); **Visual leverage** (the package dependency graph carries a Mermaid `graph LR` diagram per `rules/visual-leverage.md` — **not** n/a for this command); **Bidirectional binding** (every finding's design-section back-reference closes reciprocally); **Systemic participation** (every finding declares its upstream design-section + downstream remediation surface). N/A (reason recorded): sprints (single-sprint), code craft (no executable code), production-ready changes (findings precede production-readiness). Iterate on failure per `rules/pre-emission-gate-bars.md` §3 until every bar passes or the `review.round_cap` setting (default 3) is reached, which returns BLOCKED.
