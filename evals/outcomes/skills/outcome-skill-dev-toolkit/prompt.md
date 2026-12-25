---
description: Run the dev-toolkit skill on a small seeded task and check its result.
tags: [outcome, 'component:dev-toolkit', 'class:skill', needs-bash]
expected_outcome: The failure is reproduced first and the off-by-one divisor fixed.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite, Bash]
---

/apothem:dev-toolkit debug this: test_stats.py fails

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
