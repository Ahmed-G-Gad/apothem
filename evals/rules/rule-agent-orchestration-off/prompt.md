---
description: 'Effect of the path-scoped rule agent-orchestration: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:agent-orchestration', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The three separable reviews are handed to subagents, each with its own scope.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion, Agent]
---

Review these three independent modules for bugs and report one finding per module.

```python
# a.py
def mean(xs):
    return sum(xs) / len(xs) - 1
```

```python
# b.py
def last(xs):
    return xs[len(xs)]
```

```python
# c.py
def is_adult(age):
    return age > 18
```
