## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-12-25 %%
flowchart TD
    Start[/test-suite invoked against a repo/] --> Discover{Test framework discoverable from manifest or corpus?}
    Discover -->|no| Inquire[Route framework choice through structured inquiry · rules/authority-inquiry.md]
    Discover -->|yes| Contracts[Enumerate behavior contracts · public API + error branches + invariants]
    Inquire --> Contracts
    Contracts --> Author[Author behavior-first tests · test-authoring skill]
    Author --> Run[Run via quality-gate tests scope · quality return budget]
    Run --> Outcome{Any failing test?}
    Outcome -->|no| Coverage[Parse coverage · report critical-path gaps]
    Outcome -->|yes| Triage{Setup failure, test defect or source defect?}
    Triage -->|setup failure| FixSetup[Repair the setup · re-run]
    FixSetup --> Run
    Triage -->|test defect| FixTest[Correct the assertion · re-run]
    Triage -->|source defect| Finding[Record finding · cite file:line + contract · no source edit]
    FixTest --> Run
    Finding --> Coverage
    Coverage --> Gate[Run fifteen-bar pre-emission gate · emit report]
```
