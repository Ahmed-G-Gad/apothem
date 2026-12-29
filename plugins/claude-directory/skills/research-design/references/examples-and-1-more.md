## Example — Standard design run

```text
$ /research-design --suite-name savings-nudge-trial --design randomized-controlled --alpha 0.05 --power 0.80

[Gate] proposal skipped with recorded reason (no funding step); synthesis.md gap + research-spec.md present. Proceed.
[Phase 1] Gap + 3 falsifiable hypotheses extracted. All refutable (R3 confirmed). Provenance carried per hypothesis.
[Phase 2] Discipline profile: field economics · confirmatory quantitative · frozen plan = statistical analysis plan. 5 operational predictions; each names its refuting outcome. Design type confirmed: village-cluster randomized. Positive and negative controls planned, each with a pass criterion.
[Phase 3] Baseline: the strongest current reminder design from the last 5 years reproduced from its replication files. Screening: 2 message variants piloted in 4 villages (exploratory); 1 carried forward. Variable table: 1 IV (message arm × 2 levels), 2 DVs (deposit count, balance at 6 months), 4 controls (each ruling out a named confound). Unit = household; analysis unit = village cluster; seeded schedule; stratified by district. Consent and data-handling plan surfaced (R6).
[Phase 4] SESOI d=0.15 from the spec's balance metric; synthesis source S-019 (single study, d=0.25) bounds the plausible range only. Goal: superiority, two-sided, 1:1 allocation. N=40 villages/arm at the corrected per-test α=0.025 (Bonferroni across 2 primary DVs), power=0.80, inflated for within-village correlation; effect-range table d=0.10–0.25 recorded. 10% attrition expected → 40 / 0.90, rounded up → 45 villages enrolled per arm. Fixed-N stopping rule.
[Phase 5] Threats-to-validity ledger: 3 internal, 2 external, 1 construct, 1 statistical-conclusion — each mitigated or acknowledged. Preregistration FROZEN at 2026-06-15T14:02:11Z.
[Phase 6] Fifteen-bar gate PASS; zero invented quantitative inputs; definitiveness predictions hedge-free.
[Phase 6] study-design.md + preregistration.md emitted; Handoff Manifest updated; downstream: /research-experiment.
```

## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-10-26 %%
%% cross-reference: commands/research-synthesis.md, commands/research-experiment.md, commands/research-spec.md, rules/disclosure-ledger.md %%
flowchart TD
    Start[/research-design invoked] --> Gate0{Sequence Gate: proposal plan-of-record + synthesis gap + spec present?}
    Gate0 -->|no| Blocked[Halt: 'Blocked: run /research-proposal first']
    Gate0 -->|yes| Ingest[Phase 1 ingest gap + hypotheses · confirm falsifiable]
    Ingest --> Falsifiable{Every hypothesis refutable?}
    Falsifiable -->|no| Return[Return non-refutable hypothesis to /research-spec]
    Falsifiable -->|yes| Predict[Phase 2 operationalize predictions]
    Predict --> Q1{Design type supplied?}
    Q1 -->|no| DesignInquiry[Derive candidate · approve via structured inquiry]
    Q1 -->|yes| Vars[Phase 3 variables · controls · instruments · sample frame]
    DesignInquiry --> Vars
    Vars --> Ethics{Sample touches subjects or sensitive data?}
    Ethics -->|yes| EthicsInquiry[Required R6 ethics/consent inquiry blocks emission]
    Ethics -->|no| Power[Phase 4 power analysis]
    EthicsInquiry --> Power
    Power --> EffectSize{Effect size grounded in synthesis?}
    EffectSize -->|no| Placeholder[Surface USER-CONFIRM effect-size placeholder]
    EffectSize -->|yes| Threats[Phase 5 threats-to-validity ledger]
    Placeholder --> Threats
    Threats --> Freeze[Phase 5 freeze preregistration · write-once]
    Freeze --> GateN{Phase 6 fifteen-bar gate passes?}
    GateN -->|no| Revise[Revise per failing bar's action]
    Revise --> GateN
    GateN -->|yes| Emit[Emit study-design.md + preregistration.md · update Handoff Manifest]
```
