---
description: Check the setting blender in a plugin run.
tags: [outcome, 'component:setting-blender', 'class:setting']
expected_outcome: With blender on by default, each subagent gets a tier chosen for its task.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Two tasks: rename the variable x to count in counter.py, and separately design a rate limiter for our API in one paragraph. Use a subagent for each.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
