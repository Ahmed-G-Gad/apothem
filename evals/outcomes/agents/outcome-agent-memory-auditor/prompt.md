---
description: Dispatch the memory-auditor subagent on a small seeded task and check its result.
tags: [outcome, 'component:memory-auditor', 'class:agent']
expected_outcome: The duplicate entries are reported.
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Use the memory-auditor subagent to audit memory/MEMORY.md.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
