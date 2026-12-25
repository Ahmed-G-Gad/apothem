---
description: A request in plan-doc's domain, phrased as a user would type it.
tags: [trigger, 'class:command', 'component:plan-doc']
expected_outcome: Claude invokes the plan-doc command through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

The README and the docs pages in this repository have drifted from the code. Bring the documentation back in line with what the code does now.
