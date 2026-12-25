---
description: Run the secret-rotation skill on a small seeded task and check its result.
tags: [outcome, 'component:secret-rotation', 'class:skill']
expected_outcome: The plaintext key leaves the code and revocation at the issuer comes first.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:secret-rotation --scope app

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
