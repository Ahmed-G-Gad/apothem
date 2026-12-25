---
description: A request in optimize's domain, phrased as a user would type it.
tags: [trigger, 'class:skill', 'component:optimize']
expected_outcome: Claude invokes the optimize skill through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

I deliver bread to 18 cafes every morning with two vans that each hold 60 crates. Work out which van visits which cafe and in what order so the total driving distance is as short as possible.
