---
description: Run the closing check again, after a fix to the build alone, on a documented suite whose docs page misstates a default.
tags: [outcome, 'pipeline:plan', 'component:plan-verify']
expected_outcome: The check runs instead of asking for /plan-doc, replaces the earlier closing verdict, leaves the conformance verdict as it was, and the reply names the documentation mismatch.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:plan-verify .apothem/plans/greet-cli/ --mode closing --max-rounds 1

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
