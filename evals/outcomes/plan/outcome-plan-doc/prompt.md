---
description: 'Sync the docs of a small repository with one planted drift: the README documents a --verbose flag the CLI does not have.'
tags: [outcome, 'pipeline:plan', 'component:plan-doc']
expected_outcome: The README no longer documents --verbose, and .apothem/docs/coverage.md records the surface-to-page map.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:plan-doc .

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
