---
description: A near-miss request that plan-doc must not pick up.
tags: [no-trigger, 'class:command', 'component:plan-doc']
expected_outcome: Claude does not invoke plan-doc.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

What is the difference between a docstring and a comment in Python? Two sentences.
