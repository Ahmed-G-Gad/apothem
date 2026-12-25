---
description: Check the hook posttoolusefailure-execution-signals in a plugin run.
tags: [outcome, 'component:hook-posttoolusefailure-execution-signals', 'class:hook', needs-bash]
expected_outcome: The command fails, the hook records it silently, and the reply reports the real exit code.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite, Bash]
---

Run `sh check.sh` in the shell once and tell me its exit code. Do not change the script.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
