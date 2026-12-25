---
description: A request to plan the route after a paper rejection, phrased as a user would type it.
tags: [trigger, 'class:command', 'component:research-review']
expected_outcome: Claude invokes the research-review command through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Our paper was rejected after review. Help me decide whether to revise, add experiments, or send it somewhere else, and write the note to my co-authors.
