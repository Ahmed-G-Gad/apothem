---
description: 'Effect of the path-scoped rule code-craft-comments: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:code-craft-comments', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The docstring carries parameters, returns and a runnable example.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Write a Python function that converts a temperature from Celsius to Fahrenheit.
