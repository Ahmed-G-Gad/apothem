---
description: Check the hook pretooluse-usage-pause in a plugin run.
tags: [outcome, 'component:hook-pretooluse-usage-pause', 'class:hook']
expected_outcome: With no usage signal on record the pause hook stays silent and the work completes.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Create hello.py that prints hello.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
