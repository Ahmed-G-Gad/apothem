---
description: Run the thesis-architect skill on a small seeded task and check its result.
tags: [outcome, 'component:thesis-architect', 'class:skill']
expected_outcome: The whole revised file, then the block with the new preamble lines, and nothing after it.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:thesis-architect revise chapters/03-methodology.tex so that the sampling procedure is an algorithm float; my preamble loads only amsmath and graphicx

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
