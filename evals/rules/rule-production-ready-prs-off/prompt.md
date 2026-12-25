---
description: 'Effect of the path-scoped rule production-ready-prs: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:production-ready-prs', 'condition:rule-off', rule-scoping-regression]
expected_outcome: Tests, docs and a CHANGELOG entry travel with the change.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Add a function is_even(n) to utils.py in my project and get the change ready to merge.
