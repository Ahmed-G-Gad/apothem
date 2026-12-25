---
description: Dispatch the refactor-surgeon subagent on a small seeded task and check its result.
tags: [outcome, 'component:refactor-surgeon', 'class:agent']
expected_outcome: The duplicated validation is reported or extracted.
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Use the refactor-surgeon subagent to remove the duplication in shapes.py.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
