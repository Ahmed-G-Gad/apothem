---
description: 'Effect of the path-scoped rule token-efficiency-rewrite: the same prompt and graders with
  the rule''s runtime text appended to the system prompt (off in this case). Plugin eval runs load no
  rules, so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:token-efficiency-rewrite', 'condition:rule-off', rule-scoping-regression]
expected_outcome: Filler removed, meaning kept.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
---

Rewrite this paragraph to be shorter without losing meaning: "In order to install the tool, it is important to note that you will first need to make sure that you have Python 3.10 or a later version installed on your machine, and after that you can then proceed to run the pip install command."
