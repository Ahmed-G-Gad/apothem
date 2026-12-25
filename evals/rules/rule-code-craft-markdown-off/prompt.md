---
description: 'Effect of the path-scoped rule code-craft-markdown: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:code-craft-markdown', 'condition:rule-off', rule-scoping-regression]
expected_outcome: Direct prose without filler words.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Write a short Markdown section that explains how to install the tidy CLI with pip.
