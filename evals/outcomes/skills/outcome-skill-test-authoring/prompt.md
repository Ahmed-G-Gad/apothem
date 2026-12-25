---
description: Run the test-authoring skill on a small seeded task and check its result.
tags: [outcome, 'component:test-authoring', 'class:skill']
expected_outcome: A test file covering the happy path, the edges and the failure.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:test-authoring --focus pricing.py

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
