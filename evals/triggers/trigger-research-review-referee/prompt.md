---
description: A request to referee a paper given as a PDF, phrased as a user would type it.
tags: [trigger, 'class:command', 'component:research-review']
expected_outcome: Claude invokes the research-review command through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Referee this PDF for the workshop: submission.pdf. I need a referee report with the main weaknesses, the revisions you would require, and an accept or reject recommendation.
