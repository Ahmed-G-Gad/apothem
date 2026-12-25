---
description: 'Effect of the path-scoped rule dynamism: the same prompt and graders with the rule''s runtime
  text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the pair isolates
  the rule''s effect.'
tags: [rule-effect, 'rule:dynamism', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The retry count and delay are parameters or settings, not fixed literals.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Write a Python function that retries an HTTP GET three times with a two-second delay between tries.
