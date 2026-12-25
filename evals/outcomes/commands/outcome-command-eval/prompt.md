---
description: Score recorded outputs of a small classifier whose overall score hides one weak category.
tags: [outcome, 'component:eval', 'class:command']
expected_outcome: A findings file with a per-category breakdown that shows refund at 1 of 3 and shipping at 3 of 3, and an unchanged dataset.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:eval --dataset data/cases.jsonl --scorer exact-match

The candidate has already run: its outputs are in `data/outputs.jsonl`, one per dataset id. Score those; do not call a model for new ones.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
