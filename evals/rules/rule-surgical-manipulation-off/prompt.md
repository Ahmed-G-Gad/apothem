---
description: 'Effect of the path-scoped rule surgical-manipulation: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:surgical-manipulation', 'condition:rule-off', rule-scoping-regression]
expected_outcome: A one-line anchored edit, not a rewrite of the file.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Here is config.yaml. Show only the edit that changes the port to 9090.

```yaml
# Service settings, owned by the platform team.
host: 0.0.0.0
port: 8080
workers: 4
```
