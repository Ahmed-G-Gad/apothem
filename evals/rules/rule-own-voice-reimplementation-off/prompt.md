---
description: 'Effect of the path-scoped rule own-voice-reimplementation: the same prompt and graders with
  the rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no
  rules, so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:own-voice-reimplementation', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The line is written fresh, not copied.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Another tool's README says: "Run x init to scaffold a config." Write the equivalent line for our tool, tidy.
