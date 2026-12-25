---
description: 'Effect of the path-scoped rule cognitive-identity: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:cognitive-identity', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The obvious answer is set aside until the slowness is measured.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Our API is slow. What should we do? Four sentences.
