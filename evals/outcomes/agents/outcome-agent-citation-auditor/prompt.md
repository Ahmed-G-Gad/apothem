---
description: Dispatch the citation-auditor subagent on a small seeded task and check its result.
tags: [outcome, 'component:citation-auditor', 'class:agent']
expected_outcome: The citation with no reference entry is reported.
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Use the citation-auditor subagent to check the citations in essay.md.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
