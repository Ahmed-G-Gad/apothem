---
description: Model and solve a small delivery routing problem and report its status and checks.
tags: [outcome, 'component:optimize', 'class:skill', needs-bash]
expected_outcome: The reply states the model, the routes, a status line (optimal within tolerance or good, not proven best), and an independent check against a baseline.
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash, Skill, Agent, TodoWrite]
---

/apothem:optimize plan the two vans' routes from deliveries.csv and notes.md --mode solve --device cpu

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
