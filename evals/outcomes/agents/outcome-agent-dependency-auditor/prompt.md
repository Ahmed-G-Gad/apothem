---
description: Dispatch the dependency-auditor subagent on a small seeded task and check its result.
tags: [outcome, 'component:dependency-auditor', 'class:agent']
expected_outcome: The unpinned dependencies are reported.
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Use the dependency-auditor subagent to audit requirements.txt.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
