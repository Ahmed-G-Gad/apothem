---
description: Answer the journal reviewers and check the revision against the response.
tags: [outcome, 'pipeline:research', 'component:research-review']
expected_outcome: _outputs/rebuttal-1.md with every comment numbered as the journal numbers it and a status per comment.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:research-review --suite-name typed-python --rebuttal reviews.md

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
