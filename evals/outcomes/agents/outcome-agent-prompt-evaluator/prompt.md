---
description: Dispatch the prompt-evaluator subagent on a small seeded task and check its result.
tags: [outcome, 'component:prompt-evaluator', 'class:agent']
expected_outcome: The vague, unbounded instruction is reported.
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Use the prompt-evaluator subagent to evaluate prompt.txt.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
