---
description: A near-miss request that plan-verify must not pick up.
tags: [no-trigger, 'class:command', 'component:plan-verify']
expected_outcome: Claude does not invoke plan-verify.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

How do I check the checksum of a downloaded file on Linux? One command.
