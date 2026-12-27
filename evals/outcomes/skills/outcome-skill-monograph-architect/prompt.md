---
description: Run the monograph-architect skill on a small seeded task and check its result.
tags: [outcome, 'component:monograph-architect', 'class:skill']
expected_outcome: A roadmap by severity that rejects the journal structure and ends on Architect's Notes.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:monograph-architect outline.md: critique this book outline for a university press

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
