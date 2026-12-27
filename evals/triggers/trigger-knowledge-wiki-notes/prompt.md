---
description: A request in knowledge-wiki's domain, phrased as a user would type it.
tags: [trigger, 'class:skill', 'component:knowledge-wiki']
expected_outcome: Claude invokes the knowledge-wiki skill through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

I keep my own notes as Markdown under notes-base, with an index page. What have I written down so far about pricing experiments, and do any of those notes contradict each other?
