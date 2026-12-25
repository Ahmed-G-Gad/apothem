---
description: 'Effect of the path-scoped rule code-craft-ui: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:code-craft-ui', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The component is accessible and disables itself while loading.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Write a React button component that submits a form and shows a loading state.
