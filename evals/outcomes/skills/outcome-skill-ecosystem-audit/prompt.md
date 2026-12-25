---
description: Run the ecosystem-audit skill on a small seeded task and check its result.
tags: [outcome, 'component:ecosystem-audit', 'class:skill']
expected_outcome: The dangling rule reference is reported; nothing is edited without --fix.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:ecosystem-audit --mode config

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
