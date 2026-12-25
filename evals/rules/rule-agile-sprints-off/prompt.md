---
description: 'Effect of the path-scoped rule agile-sprints: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:agile-sprints', 'condition:rule-off', rule-scoping-regression]
expected_outcome: A sprint-shaped plan with a goal, a backlog and a definition of done.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Plan the work to add password reset to a small web app. Keep it to one screen of text.
