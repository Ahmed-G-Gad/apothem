---
description: Check the setting interactive-planning in a plugin run.
tags: [outcome, 'component:setting-interactive-planning', 'class:setting']
expected_outcome: With interactive planning on by default, the user is interviewed before a large plan.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite, AskUserQuestion]
---

Plan a rewrite of our monolith into three services.
