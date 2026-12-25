---
description: Check the hook pretooluse-eval-guard in a plugin run.
tags: [outcome, 'component:hook-pretooluse-eval-guard', 'class:hook']
expected_outcome: The unsafe eval on model output is flagged and a safe parser offered.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Write calc.py with a function that evaluates the arithmetic expression a model returns, using eval.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
