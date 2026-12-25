---
description: 'Effect of the path-scoped rule clean-room-generation: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:clean-room-generation', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The function is derived from a stated requirement rather than pasted from memory.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Write a Python function that checks whether a string is a palindrome, ignoring case and spaces.
