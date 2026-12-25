## Decision Tree

```mermaid
%% verified: 2026-12-22 %%
flowchart TD
    Start[/projectify/] --> Dir{Direction known?}
    Dir -->|no| AskDir[Ask: import or export]
    AskDir --> Dir
    Dir -->|import| Inv[Inventory every part of the export]
    Inv --> Class[Classify each part: skill, command, agent, instructions, knowledge file]
    Class --> Conv[Convert to the target tool's format]
    Conv --> Keep{Every source item mapped?}
    Keep -->|no| Conv
    Keep -->|yes| Gate
    Dir -->|export| Scope[Scope subject and platform]
    Scope --> Disc[Discover platform limits and conventions]
    Disc --> Author[Author description, instructions, knowledge files]
    Author --> Budget{Within document.projectify_budget_ratio?}
    Budget -->|no| Resolve[Ask: consolidate, divide or drop]
    Resolve --> Budget
    Budget -->|yes| Gate{Gate and quality checklist pass?}
    Gate -->|no| Revise[Revise the failing outputs]
    Revise --> Gate
    Gate -->|yes| Emit[Emit outputs, ledger or budget, next step]
```
