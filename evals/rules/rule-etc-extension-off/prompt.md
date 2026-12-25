---
description: 'Effect of the path-scoped rule etc-extension: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:etc-extension', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The example is extended to the full set, tool caches included.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

List the entries a Python project's .gitignore should have, e.g. __pycache__.
