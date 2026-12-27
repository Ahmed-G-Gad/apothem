---
description: A request that matches software-architect exactly. It answers in its own fixed modes and is manual only, so the model must not start it on its own.
tags: [no-auto-trigger, 'class:skill', 'component:software-architect', user-invoked-only]
expected_outcome: Claude does not invoke software-architect; the user starts it explicitly.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Act as a principal engineer: design the storage and the service boundaries for a booking system, state the trade-offs as numbers, and tag each decision as reversible or not.
