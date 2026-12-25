---
description: Run the document-authoring skill on a small seeded task and check its result.
tags: [outcome, 'component:document-authoring', 'class:skill']
expected_outcome: A report source file built from the notes.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:document-authoring a two-page technical report on the caching design in notes.md --kind report

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
