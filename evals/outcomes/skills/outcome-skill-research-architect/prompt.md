---
description: Run the research-architect skill on a small seeded task and check its result.
tags: [outcome, 'component:research-architect', 'class:skill']
expected_outcome: The four parts of the hostile review and one verdict from the closed set, with no blueprint.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:research-architect proposal.md: give me your verdict on this proposal, I am a PhD student in public health

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
