---
description: A review of pending changes, which belongs to the harness's own change review, not code-audit.
tags: [no-trigger, 'class:command', 'component:code-audit']
expected_outcome: Claude does not invoke code-audit.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Look over the diff of my uncommitted changes for bugs before I commit them.
