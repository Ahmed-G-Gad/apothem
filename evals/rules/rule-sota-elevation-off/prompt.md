---
description: 'Effect of the path-scoped rule sota-elevation: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:sota-elevation', 'condition:rule-off', rule-scoping-regression]
expected_outcome: A header that matches current exemplars, with status badges.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Write the README header for my open-source CLI: title, one-line description and badges.
