---
description: The status line shows the active phase, its goal and the open questions of the newest plan suite.
tags: [outcome, 'component:statusline', 'class:statusline', needs-bash]
expected_outcome: The script prints one line with the phase, the goal and two open questions, and the reply quotes it.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite, Bash]
---

Apothem ships a status line script inside its plugin folder, at `lib/apothem/statuslines/render.py`. Run it once in the shell from this folder, with `{}` as its standard input, and quote the line it prints. Change no file.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
