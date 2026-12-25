---
description: Run the paper-toolkit skill on a small seeded task and check its result.
tags: [outcome, 'component:paper-toolkit', 'class:skill']
expected_outcome: Reviewer questions that name the missing baseline.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:paper-toolkit --mode critique draft.md

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
