---
description: Run the refactor-extract skill on a small seeded task and check its result.
tags: [outcome, 'component:refactor-extract', 'class:skill', needs-bash]
expected_outcome: The validation moves to its own function and the tests still pass.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite, Bash]
---

/apothem:refactor-extract --target the validation block in orders.py

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
