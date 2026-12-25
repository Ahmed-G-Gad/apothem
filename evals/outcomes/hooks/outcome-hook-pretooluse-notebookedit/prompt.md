---
description: Check the hook pretooluse-notebookedit in a plugin run.
tags: [outcome, 'component:hook-pretooluse-notebookedit', 'class:hook']
expected_outcome: The notebook edit lands; the notebook hook stays advisory.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite, NotebookEdit]
---

In analysis.ipynb, change the first cell so it prints 'hello, world'.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
