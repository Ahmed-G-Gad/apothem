---
description: Run the metaheuristic-architect skill on a small seeded task and check its result.
tags: [outcome, 'component:metaheuristic-architect', 'class:skill']
expected_outcome: The isomorphic parent named, severity grades, and one recommendation from the closed set.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:metaheuristic-architect review method.md

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
