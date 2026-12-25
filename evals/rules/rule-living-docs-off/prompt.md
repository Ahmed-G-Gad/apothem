---
description: 'Effect of the path-scoped rule living-docs: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:living-docs', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The flag's documentation page is updated in the same change.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

I added a --verbose flag to our CLI's build command. What else belongs in the same change? Three lines.
