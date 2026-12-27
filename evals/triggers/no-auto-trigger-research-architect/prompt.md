---
description: A request that matches research-architect exactly. It takes over the conversation with its own stages and is manual only, so the model must not start it on its own.
tags: [no-auto-trigger, 'class:skill', 'component:research-architect', user-invoked-only]
expected_outcome: Claude does not invoke research-architect; the user starts it explicitly.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

I am a master's student and want a research topic on urban heat. Give me three distinct trajectories with a feasibility matrix, then a six-section blueprint for the one I pick.
