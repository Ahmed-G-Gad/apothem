---
description: Run the diagram-authoring skill on a small seeded task and check its result.
tags: [outcome, 'component:diagram-authoring', 'class:skill']
expected_outcome: A diagram source for the five-step flow.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:diagram-authoring the order flow described in flow.md

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
