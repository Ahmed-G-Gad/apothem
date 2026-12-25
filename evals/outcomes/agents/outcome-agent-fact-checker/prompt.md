---
description: Dispatch the fact-checker subagent on a small seeded task and check its result.
tags: [outcome, 'component:fact-checker', 'class:agent']
expected_outcome: The wrong release year is corrected to 1991.
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Use the fact-checker subagent to check the claims in claims.md.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
