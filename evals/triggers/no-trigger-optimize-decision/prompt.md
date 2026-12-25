---
description: A near-miss request that optimize must not pick up.
tags: [no-trigger, 'class:skill', 'component:optimize']
expected_outcome: Claude does not invoke optimize.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Should our team pick PostgreSQL or MySQL for the new service? Just give me your one-paragraph opinion.
