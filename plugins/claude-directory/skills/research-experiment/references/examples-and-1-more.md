## Example — Standard run with a computational protocol

```text
$ /research-experiment --suite-name alloy-fatigue-study --data-dir data/ --seed 1729

[Gate] study-design.md + preregistration.md present; predecessor attestation clean. Proceed.
[Phase 1] Read design + frozen preregistration. All 7 protocol steps executable. Data destination data/ approved (Infrastructure inquiry). Env snapshot captured: test-rig firmware 4.2, analysis runtime and 6 pinned deps, load-cell calibration certificate dated. Seed 1729 recorded for the specimen order. R6: no human subjects → declarations cover the run.
[Phase 2] quality-gate (tests only): 14 tests on the data-capture scripts PASS. Executed 7 steps; the 3 computational steps run as self-contained scripts, each command logged. 132 specimens total: 118 confirming, 9 null, 5 failed (all logged). 1 deviation (step 4 load ramp halved after a grip slip) → Deviation Ledger; preregistration NOT edited.
[Phase 3] Raw data written to data/fatigue-cycles.csv (append-only). Schema recorded (8 columns + units). 3 missing values marked with reason.
[Phase 4] reproducibility-manifest.md composed: env + seed 1729 + 6 commit-pinned deps + per-file content hash + re-run recipe.
[Phase 5] Fifteen-bar gate PASS; zero fabricated facts; definitiveness deviations stated not hedged.
[Phase 5] experiment-log.md + reproducibility-manifest.md emitted; Handoff Manifest updated; downstream: /research-analysis.
```

## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-10-26 %%
%% cross-reference: agents/quality-gate.md, commands/research-design.md, commands/research-analysis.md %%
flowchart TD
    Start[/research-experiment invoked] --> Gate0{Sequence Gate: study-design.md + preregistration.md present?}
    Gate0 -->|no| Blocked[Halt: 'Blocked: run /research-design first']
    Gate0 -->|yes| Validate[Phase 1 read design + preregistration · confirm steps executable]
    Validate --> Q1{Data destination + seed + ethics scope resolved?}
    Q1 -->|no| Inquiry[Surface destination/seed/ethics via structured inquiry]
    Q1 -->|yes| Snapshot[Phase 1 capture environment snapshot · resolve seed]
    Inquiry --> Snapshot
    Snapshot --> Q2{--dry-run?}
    Q2 -->|yes| Readiness[Emit manifest pre-run sections + readiness verdict · exit]
    Q2 -->|no| Execute[Phase 2 execute preregistered protocol · log each step on run]
    Execute --> Trial{Trial outcome}
    Trial -->|confirming| Record[Phase 3 record observation with provenance]
    Trial -->|null/failed/unexpected| Record
    Trial -->|deviation from preregistration| Deviation[Log deviation + cause + timestamp · do not edit preregistration]
    Deviation --> Record
    Record --> Manifest[Phase 4 compose reproducibility manifest · env + seed + pins + recipe]
    Manifest --> GateN{Phase 5 fifteen-bar gate passes?}
    GateN -->|no| Revise[Revise per failing bar's action]
    Revise --> GateN
    GateN -->|yes| Emit[Emit experiment-log.md + reproducibility-manifest.md · update Handoff Manifest]
```
