---
description: A request that matches dependency-upgrade exactly. It changes pinned versions and is manual only, so the model must not start it on its own.
tags: [no-auto-trigger, 'class:skill', 'component:dependency-upgrade', user-invoked-only]
expected_outcome: Claude does not invoke dependency-upgrade; the user starts it explicitly.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Bump our npm packages to their latest versions, read the changelogs, and refresh the lockfile.
