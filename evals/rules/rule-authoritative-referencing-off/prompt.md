---
description: 'Effect of the path-scoped rule authoritative-referencing: the same prompt and graders with
  the rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no
  rules, so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:authoritative-referencing', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The answer cites the official Python documentation.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Does a Python dict keep insertion order? Answer in two sentences.
