---
description: Check a suite with a planted gap (phase 03 has no acceptance criteria) for readiness and write the verdict.
tags: [outcome, 'pipeline:plan', 'component:plan-verify']
expected_outcome: A findings registry and a verdict under the suite's _outputs/verify/, and a reply that names the missing acceptance criteria.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:plan-verify .apothem/plans/notes-app/ --mode readiness --max-rounds 1

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
