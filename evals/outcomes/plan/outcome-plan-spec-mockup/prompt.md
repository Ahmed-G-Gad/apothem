---
description: Write a spec for an app with a user interface, so the brief tests the idea and saves mockups.
tags: [outcome, 'pipeline:plan', 'component:plan-spec']
expected_outcome: A concept brief with an idea test, at least one mockup under _spec/mockups/, and the spec entry file.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:plan-spec habit-notes.md --suite-name habit-tracker --no-draft-review

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
