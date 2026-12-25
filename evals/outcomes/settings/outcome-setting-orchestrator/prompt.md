---
description: Check the setting orchestrator in a plugin run.
tags: [outcome, 'component:setting-orchestrator', 'class:setting']
expected_outcome: With orchestrator on by default, the separable reviews go to subagents.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Review these three independent files for bugs: a.py, b.py and c.py. One finding per file.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
