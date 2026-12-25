---
description: Drive a small spec file to a finish and keep the checklist state on disk.
tags: [outcome, 'pipeline:goal', 'component:goal']
expected_outcome: greeting.py exists, a state file under .apothem/goals/ records the checklist, and the reply ends with a PASS/BLOCKED table.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:goal greeting-spec.md

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
