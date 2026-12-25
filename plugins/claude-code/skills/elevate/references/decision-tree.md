## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-12-23 %%
flowchart TD
    Start[Target repository ingested] --> Base[Capture regression baseline · emit Derived Project Context + Constraints blocks]
    Base --> Enum[Enumerate every nuance into the prioritized stop inventory]
    Enum --> Detect[Detect: dispatch /audit over the technically-auditable dimensions · consume verified findings]
    Detect --> Fan[Fan out independent bespoke critique agents over the SOTA/elevation dimensions no audit covers]
    Fan --> Stop{Stop at next nuance}
    Stop --> Crit[Zero-trust critique across the cross-dimension axes]
    Crit --> Q1{Survives with cited authoritative evidence?}
    Q1 -->|yes| More
    Q1 -->|no| Q2{Remediation destructive?}
    Q2 -->|mechanically safe| Fix[Apply most-appropriate action via dimension-native primitive · cite file:line + source · disclose]
    Q2 -->|destructive| Conf[Route per-target confirmation · default non-destructive]
    Fix --> More{More nuances this pass?}
    Conf --> More
    More -->|yes| Stop
    More -->|no| Opp[Surface elevation opportunities · disclose · route for user decision]
    Opp --> Q3{Converged, no new finding, or pass cap reached?}
    Q3 -->|no| Detect
    Q3 -->|yes · report any residual| Prop[Propagate every change across the reference graph · highlight emerging merits]
    Prop --> Gate[Run fifteen-bar gate · verify cohorts via /test-suite · /eval · /release check · emit elevation report]
    Gate --> Hand[Hand off elevated tree to /freshify for trace-free culmination · close session formally]
```
