---
description: Run the perspectives skill on a small seeded task and check its result.
tags: [outcome, 'component:perspectives', 'class:skill']
expected_outcome: Several viewpoints, then a reconciled answer.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:perspectives Should a five-person startup adopt microservices?

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
