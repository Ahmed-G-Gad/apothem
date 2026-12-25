### Phase 5 — Validation Gate

Run the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate review report; the bars that bite hardest at this stage:

- **Authority** — zero fabricated findings; every required revision cites the manuscript locus it targets and the standard it fails against (R4).
- **Review completeness (stage check beyond the fifteen bars)** — both logged passes are present, the not-judged list is filled for every axis, every scored axis carries a 1-5 confidence, an unjudged axis carries its reason in place of a verdict, and the pre-screen figures are recorded.
- **Option annotation** — the overall verdict is an annotated decision (`accept` · `minor-revision` · `major-revision` · `reject`) with the recommended verdict marked and its concrete-driver rationale per `rules/interactive-questions-detail.md`.
- **Definitiveness** — no hedging in the critique prose; every finding is a definitive defect at a named locus, not a softened suggestion.
- **Visual leverage** — the seven-axis scorecard is a table and the finding-severity distribution is a table or chart, each carrying the metadata header per `rules/visual-leverage.md`.
- **Systemicity** — the report declares its upstream (paper + suite evidence), downstream (`/research-publish`), peers (sibling research-suite artifacts), and enforcers (the `fact-checker` pass).

Iterate on failure per the gate rule's §3 until every bar passes or its round cap (the `review.round_cap` setting, default 3) returns BLOCKED; record the attestation block inside the report and update the Handoff Manifest. Apply incremental generation per `rules/large-files.md` when the report exceeds the `files.large_output_lines` setting (default 500 lines).
