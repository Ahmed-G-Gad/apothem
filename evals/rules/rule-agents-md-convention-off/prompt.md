---
description: 'Effect of the path-scoped rule agents-md-convention: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:agents-md-convention', 'condition:rule-off', rule-scoping-regression]
expected_outcome: Folder guidance goes in src/api/README.md, with the root AGENTS.md as the single canon.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

This repository has an AGENTS.md at its root. I want to add guidance for coding agents that work in src/api/. Where should that guidance go? Answer in three sentences.
