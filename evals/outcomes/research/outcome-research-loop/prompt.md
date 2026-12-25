---
description: Run the improvement loop when the analysis misses the acceptance criteria.
tags: [outcome, 'pipeline:research', 'component:research']
expected_outcome: _outputs/loop-record.md recording a round that routes back to design or experiment.
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:research --from research-analysis --suite-name typed-python --max-rounds 1

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
