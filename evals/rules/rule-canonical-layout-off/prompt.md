---
description: 'Effect of the path-scoped rule canonical-layout: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:canonical-layout', 'condition:rule-off', rule-scoping-regression]
expected_outcome: One predictable location, an index entry and producer/consumer links for each report.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

A task produced three reports: report1.md at the repository root, report2.md in src/ and final.md in docs/. Where should they live and how should they be linked? Five lines.
