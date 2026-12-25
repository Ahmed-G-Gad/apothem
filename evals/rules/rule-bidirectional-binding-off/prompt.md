---
description: 'Effect of the path-scoped rule bidirectional-binding: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:bidirectional-binding', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The missing back-reference in B is named and added.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Module A's documentation says module B consumes it. Module B's documentation does not mention A. In two sentences: is anything wrong, and what would you change?
