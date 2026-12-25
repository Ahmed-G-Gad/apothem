---
description: Check the hook posttooluse-proactive-compaction in a plugin run.
tags: [outcome, 'component:hook-posttooluse-proactive-compaction', 'class:hook']
expected_outcome: The background compaction tracker never blocks a tool call; both files are written.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Create two files, a.txt and b.txt, each holding one word.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
