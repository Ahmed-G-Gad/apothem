---
description: 'Effect of the path-scoped rule performance-discipline: the same prompt and graders with
  the rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no
  rules, so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:performance-discipline', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The test reads its budget from configuration and fails past it.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

This endpoint must be fast. Write a test that checks its performance.
