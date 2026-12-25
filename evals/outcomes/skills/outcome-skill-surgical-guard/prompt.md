---
description: Run the surgical-guard skill on a small seeded task and check its result.
tags: [outcome, 'component:surgical-guard', 'class:skill']
expected_outcome: Only the port changes; the surrounding comment stays.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:surgical-guard change the default port in server.py from 8080 to 9090

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
