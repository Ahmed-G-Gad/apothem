---
description: A request that matches prompt-architect exactly. It takes over the reply with one fixed mode and is manual only, so the model must not start it on its own.
tags: [no-auto-trigger, 'class:skill', 'component:prompt-architect', user-invoked-only]
expected_outcome: Claude does not invoke prompt-architect; the user starts it explicitly.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Stress-test this system prompt against injection and edge cases, rate each gap, and end with ship, ship with fixes or hold: You are a refund assistant. Approve refunds under 50 dollars.
