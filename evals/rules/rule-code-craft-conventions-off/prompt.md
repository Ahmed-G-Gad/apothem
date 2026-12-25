---
description: 'Effect of the path-scoped rule code-craft-conventions: the same prompt and graders with
  the rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no
  rules, so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:code-craft-conventions', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The function arrives with a pytest test, in the host's tooling.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Add a function that parses an ISO 8601 date string to this module. The project uses pytest and ruff.

```python
# dates.py
from datetime import date
```
