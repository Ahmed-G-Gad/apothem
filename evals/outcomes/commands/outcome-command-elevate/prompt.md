---
description: Harden a small repository with one planted injection defect for one pass.
tags: [outcome, 'component:elevate', 'class:command']
expected_outcome: The shell call built from user input is gone from the source, and the report is written.
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:elevate . --scope security --dimensions security-audit --max-passes 1 --autonomous --verify-panel 1

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
