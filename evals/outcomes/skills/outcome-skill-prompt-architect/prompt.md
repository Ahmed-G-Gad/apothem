---
description: Run the prompt-architect skill on a small seeded task and check its result.
tags: [outcome, 'component:prompt-architect', 'class:skill']
expected_outcome: The vectors tested, a findings table, and one verdict from the closed set.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:prompt-architect stress-test prompt.txt

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
