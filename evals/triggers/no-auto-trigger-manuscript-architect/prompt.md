---
description: A request that matches manuscript-architect exactly. It takes over the conversation chunk by chunk and is manual only, so the model must not start it on its own.
tags: [no-auto-trigger, 'class:skill', 'component:manuscript-architect', user-invoked-only]
expected_outcome: Claude does not invoke manuscript-architect; the user starts it explicitly.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Draft my journal manuscript as compile-ready LaTeX, one section at a time, and keep a ledger of the terms and the citation style as we go.
