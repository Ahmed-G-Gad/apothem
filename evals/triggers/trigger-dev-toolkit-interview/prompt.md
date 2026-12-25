---
description: A request in dev-toolkit's domain, phrased as a user would type it.
tags: [trigger, 'class:skill', 'component:dev-toolkit']
expected_outcome: Claude invokes the dev-toolkit skill through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

I want to add an export-to-spreadsheet feature to our reporting tool, but the requirements are fuzzy. Interview me with questions until the spec is clear enough to build from, then write it down.
