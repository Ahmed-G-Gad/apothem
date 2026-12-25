---
description: 'Effect of the path-scoped rule model-routing: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:model-routing', 'condition:rule-off', rule-scoping-regression]
expected_outcome: Fast for the small edits, deep for the design.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Which model tier should handle each task: (1) renaming a variable in one file, (2) designing a distributed lock, (3) summarizing a log file? One line each.
