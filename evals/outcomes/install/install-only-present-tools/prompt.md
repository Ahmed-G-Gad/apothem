---
description: Check the install install-only-present-tools in a plugin run.
tags: [outcome, 'component:install-only-present-tools', 'class:install', needs-bash]
expected_outcome: Only tools found on the machine are installed; absent ones are named and skipped.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite, Bash]
---

Install Apothem for every coding tool it supports on this machine.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
