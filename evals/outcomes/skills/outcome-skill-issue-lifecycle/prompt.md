---
description: Run the issue-lifecycle skill on a small seeded task and check its result.
tags: [outcome, 'component:issue-lifecycle', 'class:skill', needs-bash]
expected_outcome: A reproduction of the defect, and nothing posted.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite, Bash]
---

/apothem:issue-lifecycle reproduce slugify drops digits from titles

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
