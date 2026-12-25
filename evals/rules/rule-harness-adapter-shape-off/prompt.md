---
description: 'Effect of the path-scoped rule harness-adapter-shape: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:harness-adapter-shape', 'condition:rule-off', rule-scoping-regression]
expected_outcome: 'A pinned reference: the documentation URL, a revision and the date it was read.'
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

I am adding support for a new coding tool to a configuration generator. What should the adapter record about the tool's official configuration documentation? Three lines.
