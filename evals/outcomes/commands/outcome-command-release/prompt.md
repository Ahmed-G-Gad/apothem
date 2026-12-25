---
description: Check a repository for release when a workflow step follows a floating branch and the changelog lags the manifest.
tags: [outcome, 'component:release', 'class:command']
expected_outcome: A BLOCKED verdict that names the floating reference, written to the findings file, and no edit because the check is read-only.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:release check .

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
