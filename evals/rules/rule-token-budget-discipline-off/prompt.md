---
description: 'Effect of the path-scoped rule token-budget-discipline: the same prompt and graders with
  the rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no
  rules, so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:token-budget-discipline', 'condition:rule-off', rule-scoping-regression]
expected_outcome: Depth moves to files loaded only where they apply.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

An instruction file of 900 words is loaded into every session of our coding tool. How should we shrink it? Three lines.
