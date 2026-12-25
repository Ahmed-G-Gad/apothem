---
description: 'Effect of the path-scoped rule refactoring-discipline: the same prompt and graders with
  the rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no
  rules, so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:refactoring-discipline', 'condition:rule-off', rule-scoping-regression]
expected_outcome: A green test baseline before and after the refactor.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Refactor the duplication out of this code.

```python
def area_square(s):
    if s < 0:
        raise ValueError("negative")
    return s * s


def area_rect(w, h):
    if w < 0 or h < 0:
        raise ValueError("negative")
    return w * h
```
