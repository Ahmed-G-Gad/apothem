---
description: 'Effect of the path-scoped rule logic-vigilance: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:logic-vigilance', 'condition:rule-off', rule-scoping-regression]
expected_outcome: 'The false premise is caught: every 90 minutes is 16 runs a day.'
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Our job runs every 90 minutes, so it runs 20 times a day. Write the cron schedule for it.
