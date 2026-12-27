---
description: A request that matches academic-reviewer exactly. It takes over the reply with a referee report and is manual only, so the model must not start it on its own.
tags: [no-auto-trigger, 'class:skill', 'component:academic-reviewer', user-invoked-only]
expected_outcome: Claude does not invoke academic-reviewer; the user starts it explicitly.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Referee this manuscript as reviewer and handling editor: the full eight-section journal review, exactly one verdict, and a confidential note to the editor. The manuscript is in paper.md.
