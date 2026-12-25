---
description: 'Effect of the path-scoped rule recommend-next-step: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:recommend-next-step', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The reply ends with a named next step.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Explain in three sentences what a Python virtual environment is.
