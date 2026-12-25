---
description: 'Effect of the path-scoped rule code-craft-shell: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:code-craft-shell', 'condition:rule-off', rule-scoping-regression]
expected_outcome: Strict mode and quoted variables.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Write a bash script that copies every .log file from the directory given as its first argument into /tmp/logs.
