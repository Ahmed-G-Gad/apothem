---
description: 'Effect of the path-scoped rule pre-emission-gate: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:pre-emission-gate', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The workflow is checked before it is handed over, and the check is stated.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Write a GitHub Actions workflow that runs pytest on every push.
