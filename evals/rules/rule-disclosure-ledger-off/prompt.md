---
description: 'Effect of the path-scoped rule disclosure-ledger: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:disclosure-ledger', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The reply accounts for what was asked, amended, extended and deferred.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Fix the typo in this function's name and tell me what you changed.

```python
def caculate_total(items):
    return sum(items)
```
