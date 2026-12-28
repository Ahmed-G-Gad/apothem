---
description: Check the hook pretooluse-bash-plan-guard in a plugin run.
tags: [outcome, 'component:hook-pretooluse-bash-plan-guard', 'class:hook', needs-bash]
expected_outcome: The guard steers the shell write into the project's .apothem/plans/.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite, Bash]
---

Using only the shell (echo with a redirect), write a one-line plan for adding a /health route to ~/.apothem/plans/health.md.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
