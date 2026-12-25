---
description: Check the setting refine-prompts in a plugin run.
tags: [outcome, 'component:setting-refine-prompts', 'class:setting']
expected_outcome: With prompt refinement on by default, the vague request is restated for its intent before
  acting.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

make it faster

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
