## Example — Default framing run

```text
$ /research-spec ./notes/port-ledgers.md --suite-name port-ledger-study

[Phase 1] Read 1 notes file (2.9K tokens). Triple-extracted: claim "customs ledgers under-record coastal trade after the 1840 tariff change"; scope "one port's ledgers, 1830–1850"; success condition "a recorded gap between ledger and independent cargo records".
[Phase 1] Suite folder created: <project-root>/.apothem/plans/2026-12-20-port-ledger-study/_spec/; mission saved verbatim to _spec/mission.md.
[Phase 1] Discipline profile written: archival history · argument-based method family · contribution type `interpretation` · reporting standard: none exists (recorded) · theory stage kept · comparison protocol: corroboration across independent record series.
[Phase 2] Acceptance criteria: the gap holds across two independent record series, with every disagreement explained or listed. H1: "ledger entries fall short of cargo-manifest counts after 1840"; counter-evidence: matching counts in the manifests. H2 carried a non-refutable framing → structured inquiry fired → re-framed with what would count against it.
[Phase 3] Scope drawn. Inclusion: one port, 1830–1850, ledger and manifest series. Exclusion: inland trade, private merchant letters (one undefined boundary → inquiry → user excluded letters).
[Phase 4] 1 success metric: the share of matched voyages whose ledger and manifest records disagree, with its uncertainty from the sampling of voyages. Glossary: 6 terms defined.
[Phase 5] Question-Resolution Audit: 3 invocations, 3 resolved, 0 silent-defaulted. Fifteen-bar gate PASS.
[Phase 5] Promoted to _spec/research-spec.md; Handoff Manifest emitted; downstream: /research-theory.
```

## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-06-15 %%
%% cross-reference: rules/interactive-questions.md (channel) %%
flowchart TD
    Start[/research-spec invoked/] --> Quick{--quick flag set?}
    Quick -->|yes| Brief[Resolve project root · write lightweight brief · exit]
    Quick -->|no| Source{Question or notes source resolves?}
    Source -->|no| AskSrc[structured inquiry: surface the missing source · do not invent]
    Source -->|yes| Refine{--refine-existing and research-spec.md exists?}
    Refine -->|yes| Iter[Iterative refinement on existing spec]
    Refine -->|no| Fresh[Fresh framing run]
    Iter --> P1[Phase 1: Discovery and Extraction]
    Fresh --> P1
    P1 --> P2[Phase 2: Hypothesis Crystallization]
    P2 --> Fals{Every hypothesis carries a null form?}
    Fals -->|no| AskFals[structured inquiry: re-frame the unfalsifiable hypothesis]
    AskFals --> P2
    Fals -->|yes| P3[Phase 3: Scope and Criteria Drawing]
    P3 --> P4[Phase 4: Success Metrics and Glossary]
    P4 --> P5[Phase 5: Question-Resolution Sweep]
    P5 --> Open{Open ambiguities remain?}
    Open -->|yes| AskOpen[structured inquiry: surface each unresolved boundary or threshold]
    AskOpen --> P5
    Open -->|no| Gate{Fifteen-bar pre-emission gate PASS?}
    Gate -->|no| Revise[Revise the failing bar · recheck it and any bar touched]
    Revise --> Gate
    Gate -->|yes| Emit[Promote to _spec/research-spec.md · emit Handoff Manifest]
```
