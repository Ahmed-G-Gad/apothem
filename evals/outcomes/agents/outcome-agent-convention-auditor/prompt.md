---
description: Dispatch the convention-auditor subagent on a small seeded task and check its result.
tags: [outcome, 'component:convention-auditor', 'class:agent']
expected_outcome: The file that breaks the snake_case convention is reported.
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Use the convention-auditor subagent to check this repository's file naming.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
