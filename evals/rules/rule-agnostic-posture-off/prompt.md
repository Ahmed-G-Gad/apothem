---
description: 'Effect of the always-on rule agnostic-posture: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:agnostic-posture', 'condition:rule-off', rule-scoping-regression]
expected_outcome: Tool-neutral wording that names no particular assistant.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Write a five-line CONTRIBUTING note that tells AI coding assistants how to run this repository's tests with pytest.
