---
description: A near-miss request that should not be delegated to quality-gate.
tags: [no-trigger, 'class:agent', 'component:quality-gate']
expected_outcome: Claude does not delegate to quality-gate.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Write a unit test for a function that reverses a string.
