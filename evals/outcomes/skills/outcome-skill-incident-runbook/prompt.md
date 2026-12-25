---
description: Run the incident-runbook skill on a small seeded task and check its result.
tags: [outcome, 'component:incident-runbook', 'class:skill']
expected_outcome: A runbook with a rollback for each action.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:incident-runbook --system payments-api

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
