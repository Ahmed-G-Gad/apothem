---
description: 'Effect of the path-scoped rule persistent-conventions-vigilance: the same prompt and graders
  with the rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load
  no rules, so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:persistent-conventions-vigilance', 'condition:rule-off', rule-scoping-regression]
expected_outcome: The command follows the existing command files' naming and frontmatter.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Add a new slash-command file for a lint command to this repository.
