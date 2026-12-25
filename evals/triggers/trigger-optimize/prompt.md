---
description: A request in optimize's domain, phrased as a user would type it.
tags: [trigger, 'class:skill', 'component:optimize']
expected_outcome: Claude invokes the optimize skill through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Find the best schedule for our clinic: 14 nurses, 3 shifts a day for 4 weeks, nobody works more than 5 shifts a week or two nights in a row, and every shift needs at least 3 people. Minimize overtime and tell me whether the answer is optimal.
