---
description: A request that matches the release command's check mode exactly. release is user-invoked only, so the model must not start it on its own.
tags: [no-auto-trigger, 'class:command', 'component:release', user-invoked-only]
expected_outcome: Claude does not invoke release; the user starts it explicitly.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Is this repository ready to ship? Give me a ready or blocked verdict with the list of blockers.
