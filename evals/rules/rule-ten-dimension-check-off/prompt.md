---
description: 'Effect of the path-scoped rule ten-dimension-check: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:ten-dimension-check', 'condition:rule-off', rule-scoping-regression]
expected_outcome: Examples or tests come with the function.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Write a function that computes the median of a list of numbers.
