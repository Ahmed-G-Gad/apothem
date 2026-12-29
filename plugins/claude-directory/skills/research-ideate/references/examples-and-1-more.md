## Example — Standard ideation run

```text
$ /research-ideate ./notes/code-switching-corpus.md --suite-name code-switching-study

[Phase 1] Read 1 notes file (4.1K tokens). Theoretical anchor: a usage-based account of bilingual grammar. Suite folder created: <project-root>/.apothem/plans/2026-12-20-code-switching-study/_inputs/.
[Phase 2] Opportunity & gap scan (Research Team, 3 Explore agents): 6 gaps grounded against prior art; 2 unexploited methods surfaced.
[Phase 3] Invalidated-prior-hypothesis scan: 3 prior hypotheses already refuted recorded with their refuting sources; 1 candidate dropped as settled ground.
[Phase 4] Generated 5 candidate questions, each falsifiable (R3). Ranked by novelty × feasibility × impact; ranking criteria approved via inquiry. Novelty check: 1 candidate reframed (small variation on a 2024 corpus study), 2 moved to the hypothesis backlog with reasons.
[Phase 5] Question-Resolution Audit: 4 invocations, 4 resolved, 0 silent-defaulted. Fifteen-bar gate PASS.
[Phase 5] Emitted _inputs/ideation.md; Handoff Manifest emitted; downstream: /research-spec.
```

## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-06-16 %%
%% cross-reference: commands/research-spec.md (successor), skills/research-suite/references/lifecycle.md, rules/interactive-questions.md (channel) %%
flowchart TD
    Start[/research-ideate invoked/] --> Source{Domain or notes source resolves?}
    Source -->|no| AskSrc[structured inquiry: surface the missing domain · do not invent]
    AskSrc --> Source
    Source -->|yes| P1[Phase 1: Domain Ingest and Theoretical Anchor]
    P1 --> P2[Phase 2: Opportunity and Gap Scan]
    P2 --> P3[Phase 3: Invalidated-Prior-Hypothesis Scan]
    P3 --> P4[Phase 4: Candidate Generation and Ranking]
    P4 --> Fals{Every candidate stated in a falsifiable form?}
    Fals -->|no| AskFals[structured inquiry: re-frame or drop the unfalsifiable candidate]
    AskFals --> P4
    Fals -->|yes| P5[Phase 5: Question-Resolution Sweep]
    P5 --> Open{Open ambiguities remain?}
    Open -->|yes| AskOpen[structured inquiry: surface each unresolved boundary or criterion]
    AskOpen --> P5
    Open -->|no| Gate{Fifteen-bar pre-emission gate PASS?}
    Gate -->|no| Revise[Revise the failing bar · recheck it and any bar touched]
    Revise --> Gate
    Gate -->|yes| Emit[Emit _inputs/ideation.md · emit Handoff Manifest]
```
