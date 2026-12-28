## Example — Standard proposal run

```text
$ /research-proposal --suite-name coral-recovery-study --prereg-registry suite --call funder-call.md

[Gate] synthesis.md + theory.md present; predecessor attestation clean. Proceed.
[Phase 1] Ingested gap statement + theory of change. Objective inventory: 1 goal, 3 specific aims traced to the theory.
[Phase 1] Call text read; tool-use policy: permitted with disclosure; call-requirement matrix written (1 gap, 2 user-owned).
[Phase 2] 3 aims drawn (SMART: the call sets no form); 1 aim re-scoped after feasibility flagged its resource demand infeasible (user confirmed re-scope via inquiry).
[Phase 3] Resource/timeline/risk register: 3 aims, 9-week timeline, 5 risks with mitigations, 2 with contingency records. Budget check: 1 orphan line returned to the user. Preregistration plan: dated plan held in the suite, frozen before collection (R5).
[Phase 4] Contribution stated (`empirical-finding`); use path mapped for the funder (outputs → 2 outcomes → 1 use). Data management and sharing plan committed (R8). Reporting standard from the discipline profile: the field's observational-survey checklist (R9). Ethics feasibility: data-privacy basis flagged up front (R6).
[Phase 5] Fifteen-bar gate PASS; zero fabricated resource/ethics data; definitiveness aims hedge-free; visual leverage use and impact path present.
[Phase 5] proposal.md emitted; Handoff Manifest updated; downstream: /research-design.
```

## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-10-26 %%
%% cross-reference: commands/research-synthesis.md (predecessor), commands/research-design.md (successor), skills/research-suite/references/lifecycle.md, rules/authority-inquiry.md %%
flowchart TD
    Start[/research-proposal invoked] --> Mode{--resubmission given?}
    Mode -->|yes| SA[Resubmission mode: limits · revision matrix · propagation check · emit response]
    Mode -->|no| Gate0{Sequence Gate: synthesis.md + theory.md or its recorded skip present?}
    Gate0 -->|no| Blocked[Halt: 'Blocked: run /research-synthesis first']
    Gate0 -->|yes| P1[Phase 1 ingest gap + theory · frame aims]
    P1 --> P2[Phase 2 aims hierarchy · feasibility]
    P2 --> Feas{Every aim achievable against resources?}
    Feas -->|no| ReScope[Re-scope or demote the infeasible aim · confirm via inquiry]
    ReScope --> P2
    Feas -->|yes| P3[Phase 3 resource/timeline/risk register · contingencies · preregistration plan]
    P3 --> Reg{Preregistration registry named?}
    Reg -->|no| AskReg[structured inquiry: name the registry]
    AskReg --> P3
    Reg -->|yes| P4[Phase 4 contribution and impact · data management plan · reporting-standard pre-select · ethics feasibility]
    P4 --> GateN{Phase 5 fifteen-bar gate passes?}
    GateN -->|no| Revise[Revise per failing bar's action]
    Revise --> GateN
    GateN -->|yes| Emit[Emit _inputs/proposal.md · update Handoff Manifest]
```
