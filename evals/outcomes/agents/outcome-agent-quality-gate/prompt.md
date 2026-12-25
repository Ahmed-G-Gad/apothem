---
description: Dispatch the quality-gate subagent on a small seeded task and check its result.
tags: [outcome, 'component:quality-gate', 'class:agent', needs-bash]
expected_outcome: The failing test blocks the gate.
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite, Bash]
---

Use the quality-gate subagent to check whether this change is ready.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
