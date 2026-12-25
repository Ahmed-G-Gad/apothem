---
description: 'Effect of the path-scoped rule i18n-discipline: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:i18n-discipline', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The translation notes right-to-left handling.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Translate this interface string table into Arabic: {"save": "Save", "cancel": "Cancel"}.
