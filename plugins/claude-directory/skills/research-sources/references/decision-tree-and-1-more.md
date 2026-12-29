## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-10-26 %%
%% cross-reference: skills/research-suite/references/lifecycle.md %%
flowchart TD
    Start[/research-sources invoked] --> Gate{/research-theory grounding + approved spec present?}
    Gate -->|no AND no --override| Blocked[Emit 'Blocked: run /research-theory first.' · halt]
    Gate -->|no AND --override| Audit[Write Gate-Override audit row · proceed un-spec-screened]
    Gate -->|yes| P1[Phase 1 · ingest spec · decompose into orthogonal sub-queries]
    Audit --> P1
    P1 --> Inq{Screening criteria + source budget fixed?}
    Inq -->|no| Surface[Surface USER-CONFIRM placeholders via structured inquiry · block on required gaps]
    Inq -->|yes| P2[Phase 2 · parallel research-scout dispatch · one agent per facet · search record per pass]
    Surface --> P2
    P2 --> P3[Phase 3 · dedup · link reports to studies · rank · screen · chase references · assess bias]
    P3 --> Cap{Included count over --max-sources and ceiling applies?}
    Cap -->|yes| Trim[Retain highest-ranked survivors · record each trimmed source as eligible, not extracted]
    Cap -->|no| P4
    Trim --> P4[Phase 4 · extract each source with provenance · fact-checker resolves every citation]
    P4 --> Phantom{Any phantom citation?}
    Phantom -->|yes| Drop[Screen out the source · record the resolution failure]
    Phantom -->|no| P5
    Drop --> P5[Phase 5 · compose source-ledger.md · run fifteen-bar pre-emission gate]
    P5 --> GatePass{Gate passes · R4 citation-integrity hard bar?}
    GatePass -->|no| Fix[Revise the failing bar · recheck it and any bar touched]
    GatePass -->|yes| Emit[Amend Handoff Manifest · downstream /research-synthesis]
    Fix --> GatePass
    Emit --> Done[Evidence base ready for synthesis]
```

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
