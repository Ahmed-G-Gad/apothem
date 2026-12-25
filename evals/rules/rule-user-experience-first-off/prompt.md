---
description: 'Effect of the path-scoped rule user-experience-first: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:user-experience-first', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The message says what to do next.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Write the error message our CLI prints when its config file is missing.
