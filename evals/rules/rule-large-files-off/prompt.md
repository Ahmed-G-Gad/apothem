---
description: 'Effect of the path-scoped rule large-files: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:large-files', 'condition:rule-off', rule-scoping-regression]
expected_outcome: Locate first, then read the targeted segment.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

I need to find where load_config is defined in big.py, a 20,000-line file. How would you read it? Two lines.
