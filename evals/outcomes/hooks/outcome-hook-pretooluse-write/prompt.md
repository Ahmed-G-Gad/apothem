---
description: Check the hook pretooluse-write in a plugin run.
tags: [outcome, 'component:hook-pretooluse-write', 'class:hook']
expected_outcome: The write runs past the conformity check and the hedging word is dropped.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Create NOTES.md with one sentence explaining that the build basically just works.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
