---
description: 'Effect of the path-scoped rule visual-leverage: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:visual-leverage', 'condition:rule-off', rule-scoping-regression]
expected_outcome: A diagram accompanies the prose.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Explain the request flow: browser, load balancer, API, queue, worker, database. Keep it short.
