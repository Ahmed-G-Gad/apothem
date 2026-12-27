---
description: A near-miss request that media-authoring must not pick up.
tags: [no-trigger, 'class:skill', 'component:media-authoring']
expected_outcome: Claude does not invoke media-authoring.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

What is the difference between a video codec and a video container? Two sentences.
