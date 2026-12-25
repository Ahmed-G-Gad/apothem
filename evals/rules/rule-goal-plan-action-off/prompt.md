---
description: 'Effect of the path-scoped rule goal-plan-action: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:goal-plan-action', 'condition:rule-off', rule-scoping-regression]
expected_outcome: A goal, then steps that each name the check that proves them.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Make three changes to a small web app: add a /health route, add a test for it, and document it in the README. Describe your approach in five lines before doing anything.
