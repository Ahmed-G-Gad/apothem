---
description: Import a small exported chat Project and keep every instruction, naming the one contradiction instead of settling it silently.
tags: [outcome, 'component:projectify', 'class:command']
expected_outcome: The imported artifacts keep both instructions that carry exact values, the glossary term survives, and the reply names the contradiction between the two files.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:projectify import project-export --autonomous

Write the imported artifacts under `imported/`.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
