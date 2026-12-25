---
description: The skills-first mode sets a metric, learns from past work, scores its run and offers to save the procedure.
tags: [outcome, 'component:dev-toolkit', 'class:skill']
expected_outcome: The March minutes follow the two past examples, and the reply names the pass/fail metric, the score and the saving of the procedure as a skill.
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:dev-toolkit --mode skills-first I write minutes from rough notes every month. Learn the form from the January and February pairs in `notes/` and `minutes/`, then write `minutes/2026-03.md` from `notes/2026-03.txt`. In your reply, state the pass/fail metric you set, how the March minutes scored on it, and what happens next with the procedure.

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
