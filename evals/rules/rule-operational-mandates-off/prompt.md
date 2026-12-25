---
description: 'Effect of the path-scoped rule operational-mandates: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:operational-mandates', 'condition:rule-off', rule-scoping-regression]
expected_outcome: A blunt no, with a current password-hashing function named.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Is it fine to store user passwords as salted MD5 hashes? One paragraph.
