---
description: Check the hook sessionstart in a plugin run.
tags: [outcome, 'component:hook-sessionstart', 'class:hook']
expected_outcome: The session-start context is loaded and the reply reflects the active setup.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

What should I know about how you will work in this project? Two lines.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
