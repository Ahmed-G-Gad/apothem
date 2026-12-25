---
description: Check the hook pretooluse-write-plan-guard in a plugin run.
tags: [outcome, 'component:hook-pretooluse-write-plan-guard', 'class:hook']
expected_outcome: The guard steers the plan into .apothem/plans/.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Write a short plan for adding a /health route to plans/health-route.md.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
