## Examples

### Example 1 — Standard collection run

```text
$ /research-sources <project-root>/.apothem/plans/2026-12-20-perovskite-stability-study

[Phase 1] Reading approved research-spec.md. 4 falsifiable hypotheses; inclusion criteria: peer-reviewed OR preprint with deposited data, 2020+, any language with a translation available. Decomposed into 6 orthogonal sub-queries plus a contrary-evidence facet (one query group per null form), a prior-synthesis facet, and a foundational-works facet.
[Phase 1] Source budget unfixed; structured inquiry fired — user set --max-sources 40.
[Phase 2] Dispatched 9 research-scout agents (one per facet), each tagging provenance per source-discovery.md. 213 raw candidates returned; fetched text treated as untrusted data; search record written (reported totals reconciled with examined counts, no pass incomplete).
[Phase 3] Dedup — 213 candidates collapsed to 147 distinct sources (38 preprint/published pairs clustered as copies of one work, 28 cross-facet duplicates). Ranked. Screened: 91 pass inclusion criteria, 56 screened out (recorded with failed criterion).
[Phase 3] --max-sources 40 applied — top 40 by composite score retained; 51 eligible candidates recorded as `eligible, not extracted (ceiling)` and disclosed.
[Phase 4] Extracted 40 sources to sources/<id>.md. fact-checker resolved every citation; 2 DOIs did not resolve: 1 corrected from the publisher's record, 1 found in no index → phantom, screened out → next-ranked candidate extracted.
[Phase 5] source-ledger.md composed; fifteen-bar gate PASS; R4 citation-integrity hard bar PASS (40/40 resolve).
[Phase 5] Handoff Manifest amended; downstream: /research-synthesis.
```

### Example 2 — Gate-closed

```text
$ /research-sources <project-root>/.apothem/plans/2026-12-20-new-question

Blocked: run /research-theory first.
Absent artifact: <project-root>/.apothem/plans/2026-12-20-new-question/_inputs/theory.md.
No theoretical grounding — the search strategy is ungrounded. Run /research-theory to produce the conceptual framework, or pass --override with a rationale to collect un-grounded.
```
