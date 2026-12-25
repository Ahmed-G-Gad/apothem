---
description: Run the vuln-triage skill on a small seeded task and check its result.
tags: [outcome, 'component:vuln-triage', 'class:skill']
expected_outcome: The pinned requests version is affected; the fix route is 2.31.0 or later.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:vuln-triage --advisory CVE-2023-32681

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
