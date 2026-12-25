## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-12-20 %%
flowchart TD
    Start[/release mode/] --> Forge[Discover the forge and release surface]
    Forge --> Check[Run the five check stanzas]
    Check --> Verdict{READY?}
    Verdict -->|no| Blocked[Emit BLOCKED with the ordered blocking list]
    Verdict -->|yes| Mode{Mode}
    Mode -->|check| Ready[Emit READY verdict]
    Mode -->|first| Fresh[Freshen · trace inventory · green automation · release commit · first changelog]
    Mode -->|next| Next[Ready changes · close issues · derive bump · roll changelog]
    Fresh --> Publish[Confirm · tag · publish release and notes]
    Next --> Publish
    Publish --> Sweep[Stale-trace sweep · each removal confirmed]
    Sweep --> Clean{Only the new release is current?}
    Clean -->|no| Sweep
    Clean -->|yes| Report[Write the report]
```
