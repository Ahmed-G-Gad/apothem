---
description: Check the hook pretooluse-edit in a plugin run.
tags: [outcome, 'component:hook-pretooluse-edit', 'class:hook']
expected_outcome: The edit lands; the edit hook stays advisory.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

In guide.md, change the word 'colour' to 'color'.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
