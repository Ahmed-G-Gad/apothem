---
description: An import request in projectify's domain, phrased as a user would type it.
tags: [trigger, 'class:command', 'component:projectify']
expected_outcome: Claude invokes the projectify command through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

I exported my "Grant Writer" chat Project into ./grant-writer-export (its instructions and four attached files). Turn it into skills and prompts I can use in this repo, and keep every instruction it had.
