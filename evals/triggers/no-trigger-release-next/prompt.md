---
description: A near-miss request that release must not pick up.
tags: [no-trigger, 'class:command', 'component:release', user-invoked-only]
expected_outcome: Claude does not invoke release.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

In SemVer, what is the difference between a minor and a patch version?
