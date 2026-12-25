---
description: Freshen a small repository whose README tells the story of an older version and which holds an outdated page.
tags: [outcome, 'component:freshify', 'class:command']
expected_outcome: The README describes only the current version, the report is written, and the outdated page is listed for the user instead of being emptied.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:freshify .

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
