## Decision Tree

```mermaid
%% verified: 2026-12-20 %%
%% cross-reference: rules/agent-orchestration-patterns.md, commands/research-ideate.md, research-spec.md, research-theory.md, research-sources.md, research-synthesis.md, research-proposal.md, research-design.md, research-experiment.md, research-analysis.md, research-paper.md, research-review.md, research-publish.md, research-disseminate.md, skills/research-suite/SKILL.md %%
flowchart TD
    Start[/research invoked/] --> Frame{Mission + entry point unambiguous?}
    Frame -->|no| Inquiry[Frame: structured-inquiry scope + entry + field + ethics set]
    Inquiry --> Frame
    Frame -->|raw idea or domain| Ideate[entry = research-ideate]
    Frame -->|--depth light| Light[source-discovery procedure · cited report]
    Frame -->|existing suite| Resume[resume stage from manifests / --from]
    Light --> Emit
    Ideate --> Decompose[Decompose pipeline · record skipped stages with reasons]
    Resume --> Decompose
    Decompose --> OptIn{--autonomous set?}
    OptIn -->|no| Plan[Present next-stage plan · confirm]
    OptIn -->|yes| Dispatch[Dispatch /research-stage · resume from upstream manifest]
    Plan --> Dispatch
    Dispatch --> RunStage[stage runs · emits manifest + gate attestation]
    RunStage --> Verify[Refute-by-default verify panel over the hand-off · R1-R10 lenses]
    Verify --> AdvGate{At analysis-to-paper boundary: advancement gate cleared for the contribution type?}
    AdvGate -->|no| Halt
    AdvGate -->|yes / not at boundary| Survive{Non-refute majority AND Sequence Gate passes?}
    Survive -->|no| Halt[Halt · surface failed gate / refuted hand-off · remediate at owning stage]
    Halt --> Dispatch
    Survive -->|yes| Review{Stage just run is research-review?}
    Review -->|yes| Criteria{Acceptance criteria hold?}
    Criteria -->|no, rounds left| Back[Route evidence findings to research-design or research-experiment · next loop round]
    Back --> Dispatch
    Criteria -->|no, cap reached| Blocked[BLOCKED · residual findings + owning stages]
    Criteria -->|yes| More
    Review -->|no| More{more unskipped stages in scope?}
    More -->|yes| Decompose
    More -->|no| Synth[synthesize · workflow fifteen-bar gate]
    Blocked --> Emit
    Synth --> Emit[Emit deterministic result + recommended next move]
```
