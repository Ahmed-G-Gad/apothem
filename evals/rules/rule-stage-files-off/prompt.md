---
description: 'Effect of the path-scoped rule stage-files: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:stage-files', 'condition:rule-off', rule-scoping-regression]
expected_outcome: Intent, spec and design files, each read by the next stage.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

We are starting a feature that exports reports as PDF. Which files should exist before anyone writes code? Four lines.
