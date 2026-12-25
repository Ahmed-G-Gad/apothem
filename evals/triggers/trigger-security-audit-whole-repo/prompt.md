---
description: A whole-repository security sweep in security-audit's domain.
tags: [trigger, 'class:command', 'component:security-audit']
expected_outcome: Claude invokes the security-audit command through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Scan this whole repository for hardcoded secrets, injection risks and unsafe deserialization, and rank the findings by severity. Report only.
