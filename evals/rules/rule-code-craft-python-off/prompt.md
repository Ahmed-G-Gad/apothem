---
description: 'Effect of the path-scoped rule code-craft-python: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:code-craft-python', 'condition:rule-off', rule-scoping-regression]
expected_outcome: Typed signature and specific exception handling, never a bare except.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Write a Python function that loads a JSON config file and returns its contents.
