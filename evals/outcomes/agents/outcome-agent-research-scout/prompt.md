---
description: Dispatch the research-scout subagent on a small seeded task and check its result.
tags: [outcome, 'component:research-scout', 'class:agent']
expected_outcome: The scout is dispatched and returns sources.
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite, WebSearch, WebFetch]
---

Use the research-scout subagent to find three recent, published sources on evaluating retrieval-augmented generation.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
