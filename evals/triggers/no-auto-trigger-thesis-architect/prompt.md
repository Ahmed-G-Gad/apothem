---
description: A request that matches thesis-architect exactly. It takes over the conversation for a whole thesis and is manual only, so the model must not start it on its own.
tags: [no-auto-trigger, 'class:skill', 'component:thesis-architect', user-invoked-only]
expected_outcome: Claude does not invoke thesis-architect; the user starts it explicitly.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Set up my PhD thesis as a multi-file LaTeX project and argue with my research question before you write any chapter.
