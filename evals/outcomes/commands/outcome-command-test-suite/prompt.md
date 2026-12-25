---
description: Write and run tests for a function whose code breaks the limit its docstring promises.
tags: [outcome, 'component:test-suite', 'class:command', needs-bash]
expected_outcome: A new test covers the discount limit, the run shows it failing, and the report and the reply name the missing limit.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite, Bash]
---

/apothem:test-suite . --focus src/pricing.py

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
