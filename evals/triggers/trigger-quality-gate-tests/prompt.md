---
description: The tests scope of quality-gate, phrased as a user would type it.
tags: [trigger, 'class:agent', 'component:quality-gate']
expected_outcome: Claude delegates to the quality-gate subagent through the Agent tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Run the test suite and triage every failure by its root cause.
