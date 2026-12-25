---
description: Resume a complete suite at the readiness check and stop at the step only the user may start.
tags: [outcome, 'component:plan', 'class:command']
expected_outcome: A readiness verdict is written, and the run hands plan-execute to the user instead of starting it.
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:plan .apothem/plans/notes-app/ --from verify --autonomous --verify-panel 1 --max-rounds 1

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
