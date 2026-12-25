---
description: A request in dev-toolkit's domain, phrased as a user would type it.
tags: [trigger, 'class:skill', 'component:dev-toolkit']
expected_outcome: Claude invokes the dev-toolkit skill through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Every month I turn rough meeting notes into minutes and it comes out different each time. Learn how I like it from my past minutes, decide up front how we will tell a good result from a bad one, try it until it passes, then keep it as a skill I can rerun.
