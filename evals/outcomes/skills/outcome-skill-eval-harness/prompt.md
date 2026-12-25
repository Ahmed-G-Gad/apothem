---
description: Run the eval-harness skill on a small seeded task and check its result.
tags: [outcome, 'component:eval-harness', 'class:skill']
expected_outcome: A scorer and a report for the classifier over the dataset.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:eval-harness --mode measure --dataset cases.jsonl

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
