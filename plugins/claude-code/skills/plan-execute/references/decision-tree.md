## Decision Tree

The command's branching logic at a glance — every decision either resolves
deterministically against state on disk or surfaces a structured-inquiry
invocation.

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-12-20 %%
%% provenance: commands/plan-execute.md §Workflow %%
%% cross-reference: src/apothem/commands/ (slash-command cohort) %%
flowchart TD
    Start[/plan-execute invoked/] --> Found{Any suite under .apothem/plans/?}
    Found -->|no| NoSuite[STOP — no suite yet · recommend /plan-spec]
    Found -->|yes| Suite{Suite files present?}
    Suite -->|yes| Ready{Current readiness verdict READY?}
    Ready -->|DIVERGES or BLOCKED| BlockVerify[STOP — Blocked: run /plan-verify first]
    Ready -->|absent or stale| AskVerify[structured inquiry: run readiness check · continue without]
    Suite -->|no| Recommend[STOP — recommend /plan-generate]
    Ready -->|READY| Resolve{Phase argument given?}
    AskVerify -->|continue| Resolve
    Resolve -->|yes| Target[Target = named phase]
    Resolve -->|no| Next{All phases complete?}
    Next -->|yes| AskDone[structured inquiry: phase done]
    AskDone -->|re-execute a phase| Target
    Next -->|no| Target2[Target = next pending phase]
    Target --> PrevConf{Completed phase just before the target has a current CONFORMS verdict?}
    Target2 --> PrevConf
    PrevConf -->|absent or stale| CheckPrev[Run the conformance checks on that phase]
    CheckPrev --> PrevConf
    PrevConf -->|DIVERGES or BLOCKED| BlockConf[STOP — Blocked: run /plan-verify --mode conformance first]
    PrevConf -->|CONFORMS, or no completed phase before the target| Status{Target phase status}
    Status -->|Pending| Prereq{Prerequisites satisfied?}
    Status -->|Complete| AskRedo[structured inquiry: re-execute · resume · abort]
    Status -->|Blocked| AskBlock[structured inquiry: resolve · force · abort]
    Status -->|Skipped| AskSkip[structured inquiry: resolve upstream · force · abort]
    Status -->|InProgress| Resume[Resume from Resumption Contract pointer]
    Prereq -->|no| AskPrereq[structured inquiry: run prereq · override · abort]
    Prereq -->|yes| Run[Step 3: execute tasks · per-task commits]
    Resume --> Run
    Run --> QG{Quality gates pass?}
    QG -->|no, retry budget remaining| Fix[Diagnose · fix · re-run]
    Fix --> QG
    QG -->|no, budget exhausted| AskGate[structured inquiry: BLOCKED · override · abort]
    QG -->|yes| Verify[Step 6: verification · CM-7 isolation check]
    Verify -->|fail| AskGate
    Verify -->|pass| Report[Step 7: write REPORT.md]
    Report --> Exit[Step 8: Phase Exit Protocol]
    Exit --> Final{Final phase?}
    Final -->|yes| Complete[Emit COMPLETION.md · halt]
    Final -->|no, single-phase run| SingleConf[Conformance check on the finished phase · report · halt]
    Final -->|no, full-suite run| ContExec{Continuous mode opted in?}
    ContExec -->|yes| Conform{Conformance check on the finished phase}
    Conform -->|CONFORMS| Compact[Compact · bootstrap next phase]
    Conform -->|DIVERGES or BLOCKED| StopConf[Stop · recommend /plan-verify --mode conformance]
    ContExec -->|no| AskCont[structured inquiry: next phase · specific · stop]
    AskCont -->|Continue| Conform
    Compact --> Resolve
```

The tree distinguishes three fork classes: **deterministic forks** resolved
against state on disk (file presence, dependency-graph order, prerequisite
satisfaction), **structured-inquiry forks** where the operator's decision is
material and surfaces through the standard channel, and **retry forks** where a
budget governs how many cycles attempt resolution before escalation.
