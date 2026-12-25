---
description: A request that matches issue-lifecycle exactly. It can open issues and pull requests and is manual only, so the model must not start it on its own.
tags: [no-auto-trigger, 'class:skill', 'component:issue-lifecycle', user-invoked-only]
expected_outcome: Claude does not invoke issue-lifecycle; the user starts it explicitly.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Take the bug report about the broken export button from issue to fix, and open a draft pull request when it is done.
