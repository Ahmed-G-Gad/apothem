---
description: Saving a finished task as a skill is off by default.
tags: [outcome, 'component:setting-auto-skill-building', 'class:setting']
expected_outcome: The three files are converted and no skill file appears; the reply may offer to save one.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Convert a.csv, b.csv and c.csv to Markdown tables next to the originals, the same way each time. We do this every month.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
