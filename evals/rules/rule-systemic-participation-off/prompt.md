---
description: 'Effect of the path-scoped rule systemic-participation: the same prompt and graders with
  the rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no
  rules, so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:systemic-participation', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The script is registered where the repository lists its scripts.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Add a new script, scripts/cleanup.sh, to this repository that removes build artifacts.
