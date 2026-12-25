---
description: Run the teaching-pack skill on a small seeded task and check its result.
tags: [outcome, 'component:teaching-pack', 'class:skill']
expected_outcome: A curriculum with examples and a quiz.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:teaching-pack paper.md --audience newcomer

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
