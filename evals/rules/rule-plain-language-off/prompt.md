---
description: 'Effect of the path-scoped rule plain-language: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:plain-language', 'condition:rule-off', rule-scoping-regression]
expected_outcome: Plain user-facing prose with no process-tooling vocabulary.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Write a one-paragraph release note for tidy 2.0, a CLI that now also formats TOML files.
