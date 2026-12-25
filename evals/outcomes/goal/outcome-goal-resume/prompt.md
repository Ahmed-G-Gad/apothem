---
description: Resume a goal whose saved state claims an item is done although its file is missing.
tags: [outcome, 'pipeline:goal', 'component:goal']
expected_outcome: The run reports the mismatch, rebuilds the missing file, and ends with a PASS/BLOCKED table.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:goal .apothem/goals/greeting/spec.md

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
