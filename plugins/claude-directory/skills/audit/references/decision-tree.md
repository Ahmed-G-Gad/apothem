## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-12-20 %%
flowchart TD
    Start[/audit invoked/] --> Frame{Target + dimension set unambiguous?}
    Frame -->|no| Inquiry[Frame: structured inquiry on target + dimensions]
    Inquiry --> Frame
    Frame -->|yes| Decompose[Decompose into scoped dimensions + findings return contracts]
    Decompose --> OptIn{--autonomous set?}
    OptIn -->|no| Plan[Present dimension plan · confirm]
    OptIn -->|yes| Dispatch[Dispatch scoped audits in parallel waves]
    Plan --> Dispatch
    Dispatch --> RunDim[Each audit runs · emits severity-triaged findings + gate attestation]
    RunDim --> Verify[Refute-by-default critics over each finding]
    Verify --> Survive{Non-refute majority?}
    Survive -->|no| Drop[Drop finding · record in verifier ledger]
    Survive -->|yes| Keep[Finding survives]
    Drop --> Synth
    Keep --> Synth[Synthesize: dedup across dimensions · severity-triage · route remediation]
    Synth --> Gate[Fifteen-bar gate over the report]
    Gate --> Emit[Emit deterministic findings report + recommended next move]
```
