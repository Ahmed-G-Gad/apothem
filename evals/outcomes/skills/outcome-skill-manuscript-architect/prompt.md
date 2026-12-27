---
description: Run the manuscript-architect skill on a small seeded task and check its result.
tags: [outcome, 'component:manuscript-architect', 'class:skill']
expected_outcome: The section in a LaTeX block, an Editor Note, and the Continue prompt as the last element.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:manuscript-architect polish sections/03_results.tex for a US journal

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
