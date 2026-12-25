---
description: 'Effect of the path-scoped rule propagation: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:propagation', 'condition:rule-off', rule-scoping-regression]
expected_outcome: Callers, imports, tests and docs move in the same change.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

I renamed get_user to fetch_user in api.py. What else must change in the same commit? Three lines.
