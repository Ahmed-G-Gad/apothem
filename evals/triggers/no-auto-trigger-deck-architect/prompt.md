---
description: A request that matches deck-architect exactly. It takes over the conversation slide by slide and is manual only, so the model must not start it on its own.
tags: [no-auto-trigger, 'class:skill', 'component:deck-architect', user-invoked-only]
expected_outcome: Claude does not invoke deck-architect; the user starts it explicitly.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Build my investor pitch deck as Markdown slide source, one slide at a time, and stop after each slide so I can say continue.
