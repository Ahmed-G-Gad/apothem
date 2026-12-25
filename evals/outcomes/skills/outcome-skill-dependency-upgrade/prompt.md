---
description: Run the dependency-upgrade skill on a small seeded task and check its result.
tags: [outcome, 'component:dependency-upgrade', 'class:skill']
expected_outcome: The outdated pin is classified; nothing is written in a dry run.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:dependency-upgrade --dry-run

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
