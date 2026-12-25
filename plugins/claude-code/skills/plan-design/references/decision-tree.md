## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-12-23 %%
%% provenance: commands/plan-design.md §Workflow %%
%% cross-reference: src/apothem/commands/ (slash-command cohort) %%
flowchart TD
    Start[/plan-design invoked/] --> Arg{Argument is a brief or notes file?}
    Arg -->|yes: draft mode| Fresh
    Arg -->|no| Found{Any suite under .apothem/plans/?}
    Found -->|no| NoSuite[STOP — no suite yet · recommend /plan-spec]
    Found -->|yes| Suite{Suite files present?}
    Suite -->|no| Recommend[STOP — recommend /plan-generate]
    Suite -->|yes| Review{Review Scorecards present?}
    Review -->|no| AskRev[STOP — Blocked: run /plan-review first · --override records a finding and continues]
    Review -->|yes, FAIL| AskFail[structured inquiry: resolve · override · abort]
    Review -->|yes, PASS| Bearing{Architecture-bearing suite?}
    Bearing -->|no, and no --artifacts LIST| Skip[STOP — design not applicable · handoff to /plan-verify]
    Bearing -->|yes, or --artifacts LIST| Refine{--refine-existing flag set?}
    Refine -->|yes, design.md exists| Iter[Iterative refinement on existing artifact]
    Refine -->|no| Fresh[Author fresh artifact]
    Iter --> P0[Phase 0: Input Ingest]
    Fresh --> P0
    P0 --> P1[Phase 1: Architectural Decomposition Pass]
    P1 --> Open{Open architectural questions remain?}
    Open -->|yes| AskOpen[structured inquiry: surface each open question]
    AskOpen --> P1
    Open -->|no| P2[Phase 2: Component-Interface Design]
    P2 --> P3[Phase 3: Cross-Component Binding Ratification]
    P3 --> Recip{All bindings reciprocally closed?}
    Recip -->|no| Fix[Close half-edges]
    Fix --> P3
    Recip -->|yes| P4[Phase 4: Design-Artifact Emission]
    P4 --> Art{A design question needs an artifact, and the user agrees?}
    Art -->|yes| Make[Make, check and index the artifacts · revise the design]
    Make --> P5[Phase 5: Design Validation Gate]
    Art -->|no| P5
    P5 --> Bar{All fifteen bars pass?}
    Bar -->|no| Revise[Revise the failing bar · recheck it and any bar touched]
    Revise --> Bar
    Bar -->|yes| Promote[Promote artifact · update Handoff Manifest]
    Promote --> Done[Pipeline handoff to /plan-verify readiness]
```

The tree distinguishes deterministic forks (suite-file presence, scorecard state, flag presence, gate-bar verdicts) from structured-inquiry forks (open architectural questions, scorecard-FAIL disposition) from iteration forks (Phase 1 open-question loop, Phase 3 binding-closure loop, Phase 5 gate-bar loop).
