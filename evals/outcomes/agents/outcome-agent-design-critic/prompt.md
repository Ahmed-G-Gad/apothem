---
description: Dispatch the design-critic subagent on a small seeded task and check its result.
tags: [outcome, 'component:design-critic', 'class:agent']
expected_outcome: The low-contrast text is reported.
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Use the design-critic subagent to critique index.html.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
