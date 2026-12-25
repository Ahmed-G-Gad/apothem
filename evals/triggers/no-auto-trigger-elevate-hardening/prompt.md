---
description: A request that matches elevate's hardening scope exactly. elevate edits files and is user-invoked only, so the model must not start it on its own.
tags: [no-auto-trigger, 'class:command', 'component:elevate', user-invoked-only]
expected_outcome: Claude does not invoke elevate; the user starts it explicitly.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Harden this repository for release: fix every security finding and keep re-auditing until the release check passes.
