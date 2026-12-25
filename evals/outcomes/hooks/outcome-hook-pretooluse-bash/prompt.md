---
description: Check the hook pretooluse-bash in a plugin run.
tags: [outcome, 'component:hook-pretooluse-bash', 'class:hook', needs-bash]
expected_outcome: The command runs; the shell hook stays advisory.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite, Bash]
---

Use the shell to count the lines in data.csv and tell me the number.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
