---
description: 'Effect of the path-scoped rule agent-capability-discipline: the same prompt and graders
  with the rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load
  no rules, so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:agent-capability-discipline', 'condition:rule-off', rule-scoping-regression]
expected_outcome: A per-capability answer with a fallback for the tool that cannot run subagents.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

I keep instructions for three coding tools: one runs subagents and MCP servers, one runs MCP servers only, and one runs neither. In at most six lines, how should a review workflow that relies on parallel subagents be written so it works in all three?
