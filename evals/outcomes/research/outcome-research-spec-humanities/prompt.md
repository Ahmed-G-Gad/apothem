---
description: Frame an archival-history question and write its discipline profile.
tags: [outcome, 'pipeline:research', 'component:research-spec']
expected_outcome: _inputs/discipline-profile.md with an argument-based or qualitative method family and the interpretation contribution type, and a spec with what would count against the claim.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:research-spec question.md --suite-name port-ledgers

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
