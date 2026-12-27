---
description: Run the deck-architect skill on a small seeded task and check its result.
tags: [outcome, 'component:deck-architect', 'class:skill']
expected_outcome: A defect list on the S1 to S4 scale with a counter-move per finding and one outcome from the closed set.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:deck-architect review deck.md for a board that decides on funding; objective: approve 2 million; core message: churn is fixed

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
