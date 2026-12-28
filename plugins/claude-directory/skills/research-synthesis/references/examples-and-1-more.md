## Example — Standard synthesis run

```text
$ /research-synthesis --suite-name shift-work-sleep-review --matrix-dimensions design,population,exposure,outcome

[Gate] source-ledger.md + sources/ present; predecessor attestation clean. Proceed.
[Phase 1] Ingested 40 extractions. Claim inventory: 86 load-bearing claims keyed by source ID; clustered into 9 topics.
[Phase 2] Matrix built: 40 rows × 4 dimensions. 17 cells marked '—' (explicit coverage gaps).
[Phase 3] fact-checker Audit Team (4 agents) over 86 claims: 61 corroborated, 18 contested, 7 unverified.
[Phase 4] The synthesis procedure reconciled the 61 corroborated claims into the SOTA map. Gap statement: "Prior cohort studies link shift work to sleep loss in hospital staff but leave the dose-response with consecutive night shifts unmeasured." Novelty check: no study from the last 5 years closes it; failure class none.
[Phase 5] Fifteen-bar gate PASS; zero phantom citations (86/86 resolve); definitiveness gap statement hedge-free.
[Phase 5] synthesis.md emitted; Handoff Manifest updated; downstream: /research-proposal (or /research-design when the proposal stage is skipped with a recorded reason).
```

## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-10-26 %%
%% cross-reference: agents/fact-checker.md, skills/knowledge-wiki/SKILL.md, commands/research-sources.md, commands/research-proposal.md %%
flowchart TD
    Start[/research-synthesis invoked] --> Gate0{Sequence Gate: source-ledger.md + sources/ present?}
    Gate0 -->|no| Blocked[Halt: 'Blocked: run /research-sources first']
    Gate0 -->|yes| Ingest[Phase 1 ingest corpus · build claim inventory with study id, class, integrity status · cluster by topic]
    Ingest --> Q1{Matrix dimensions supplied?}
    Q1 -->|no| DimInquiry[Phase 2 derive dimensions · approve via structured inquiry]
    Q1 -->|yes| Matrix[Phase 2 build source-by-dimension literature matrix]
    DimInquiry --> Matrix
    Matrix --> Verify[Phase 3 count studies, not reports · fact-checker refute-by-default per claim]
    Verify --> Outcome{Claim verdict}
    Outcome -->|corroborated| Map[Phase 4 anchor SOTA map · synthesis procedure]
    Outcome -->|contested| Ledger[Record both positions in contested-findings ledger]
    Outcome -->|unverified| Ledger
    Map --> Gap[Phase 4 state explicit gap from matrix coverage gaps · name the search-record coverage]
    Ledger --> Gap
    Gap --> GateN{Phase 5 fifteen-bar gate passes?}
    GateN -->|no| Revise[Revise per failing bar's action]
    Revise --> GateN
    GateN -->|yes| Emit[Emit _inputs/synthesis.md · update Handoff Manifest]
```
