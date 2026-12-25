---
description: Plan the route after a rejection and write the recovery memo.
tags: [outcome, 'pipeline:research', 'component:research-review']
expected_outcome: _outputs/recovery-memo.md classifying the rejection and choosing one route.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:research-review --suite-name typed-python --recover decision.md

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
