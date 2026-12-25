---
description: Check the setting notify-setup in a plugin run.
tags: [outcome, 'component:setting-notify-setup', 'class:setting']
expected_outcome: The active orchestration setup is shown once, with how to change it.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Hi. Before we start, what setup are you running with here?
