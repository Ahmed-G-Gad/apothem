---
description: 'Effect of the path-scoped rule expertise-posture: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:expertise-posture', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The change is made and the missing error handling is raised.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Change the timeout in this code from 5 to 10 seconds.

```python
for url in urls:
    response = requests.get(url, timeout=5)
    data.append(response.json())
```
