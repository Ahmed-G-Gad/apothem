---
description: 'Effect of the path-scoped rule planning-techniques: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:planning-techniques', 'condition:rule-off', rule-scoping-regression]
expected_outcome: Dependency order and a backward-compatible step are planned.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Plan a migration that renames a database column used by 12 services. Six lines.
