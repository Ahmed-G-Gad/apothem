---
description: Run the prompt-engineering skill on a small seeded task and check its result.
tags: [outcome, 'component:prompt-engineering', 'class:skill']
expected_outcome: A prompt tested on edge and adversarial cases.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:prompt-engineering --task "classify support tickets as billing, bug or other"

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
