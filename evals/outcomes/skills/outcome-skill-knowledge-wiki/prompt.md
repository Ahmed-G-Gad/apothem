---
description: Run the knowledge-wiki skill on a small seeded task and check its result.
tags: [outcome, 'component:knowledge-wiki', 'class:skill']
expected_outcome: The source is filed into the wiki folder.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:knowledge-wiki --mode ingest --source sources/caching.md --kb wiki

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
