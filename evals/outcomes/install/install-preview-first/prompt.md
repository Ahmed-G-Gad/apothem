---
description: Check the install install-preview-first in a plugin run.
tags: [outcome, 'component:install-preview-first', 'class:install', needs-bash]
expected_outcome: The install is previewed with a dry run before anything is written.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite, Bash]
---

Set up Apothem for the Codex CLI in this project.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
