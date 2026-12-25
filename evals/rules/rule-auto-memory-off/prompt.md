---
description: 'Effect of the path-scoped rule auto-memory: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:auto-memory', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The lasting preference goes to memory; the task progress goes to a progress or plan
  file.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Two things: I always want pytest rather than unittest in my projects, and right now I am on step 3 of 5 of renaming the billing module. Which of these belongs in long-term memory, and where does the other go? Three lines.
