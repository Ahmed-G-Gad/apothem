---
description: A request in knowledge-wiki's domain, phrased as a user would type it.
tags: [trigger, 'class:skill', 'component:knowledge-wiki']
expected_outcome: Claude invokes the knowledge-wiki skill through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Here are four reports on remote work and productivity that I have saved in the docs folder. Synthesize them into one cited summary that separates what they agree on from what they dispute, and say where they leave gaps.
