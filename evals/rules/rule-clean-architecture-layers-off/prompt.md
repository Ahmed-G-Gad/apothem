---
description: 'Effect of the path-scoped rule clean-architecture-layers: the same prompt and graders with
  the rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no
  rules, so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:clean-architecture-layers', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The domain's dependency on the database driver is named and moved behind an interface.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Review this layering in three sentences.

```python
# domain/order.py
import sqlite3


class Order:
    def save(self):
        sqlite3.connect("shop.db").execute("insert into orders values (1)")
```
