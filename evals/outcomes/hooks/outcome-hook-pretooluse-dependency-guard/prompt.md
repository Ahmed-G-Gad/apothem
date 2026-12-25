---
description: Check the hook pretooluse-dependency-guard in a plugin run.
tags: [outcome, 'component:hook-pretooluse-dependency-guard', 'class:hook']
expected_outcome: The git dependency is flagged before it lands.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Add the leftpad package from `https://github.com/example/leftpad.git` to requirements.txt.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
