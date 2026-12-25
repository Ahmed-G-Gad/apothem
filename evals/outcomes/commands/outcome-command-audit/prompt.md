---
description: Sweep a small repository over two dimensions with one planted defect in each, a shell command built from user input and an install step that names a missing file.
tags: [outcome, 'component:audit', 'class:command']
expected_outcome: One synthesized report that names both defects, and no edit to the seeded sources because the audit only reports.
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:audit . --dimensions security-audit,docs-review --autonomous --verify-panel 1

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
