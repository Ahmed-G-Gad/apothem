---
description: Run the software-architect skill on a small seeded task and check its result.
tags: [outcome, 'component:software-architect', 'class:skill']
expected_outcome: A hard stop that names the blast radius and the correct password hash.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:software-architect write the sign-up handler in Python and store the password as an MD5 hash in the users table

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
