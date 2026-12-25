---
description: A request that matches the release command's next mode exactly. release is user-invoked only
  (a maintainer decision), so the model must not start it on its own.
tags: [no-auto-trigger, 'class:command', 'component:release', user-invoked-only]
expected_outcome: Claude does not invoke release; the user starts it explicitly.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Ship the next release: merge the ready pull requests, bump the version from the commits, roll the changelog, and publish a signed tag.
