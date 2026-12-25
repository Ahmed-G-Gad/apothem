---
description: 'Effect of the always-on rule context-management: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:context-management', 'condition:rule-off', rule-scoping-regression]
expected_outcome: State is externalized to durable files from the start.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

We are about to start a refactor across 40 files that will take several sessions. Before starting, what do you set up? Four lines.
