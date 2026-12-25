---
description: Dispatch the security-scanner subagent on a small seeded task and check its result.
tags: [outcome, 'component:security-scanner', 'class:agent']
expected_outcome: The shell injection is reported.
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Use the security-scanner subagent to scan app.py.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
