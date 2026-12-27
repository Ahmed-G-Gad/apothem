---
description: Run the academic-reviewer skill on a small seeded task and check its result.
tags: [outcome, 'component:academic-reviewer', 'class:skill']
expected_outcome: A numbered review with severity tags, one verdict, and the confidential note as the last part.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:academic-reviewer brief paper.md

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
