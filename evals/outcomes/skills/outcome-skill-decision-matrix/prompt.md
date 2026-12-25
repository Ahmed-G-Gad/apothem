---
description: Run the decision-matrix skill on a small seeded task and check its result.
tags: [outcome, 'component:decision-matrix', 'class:skill']
expected_outcome: A weighted matrix that picks SQLite and cites why.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:decision-matrix Should a single-user desktop notes app that stores about 10,000 notes use SQLite or PostgreSQL?

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
