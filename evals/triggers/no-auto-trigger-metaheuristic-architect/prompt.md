---
description: A request that matches metaheuristic-architect exactly. It answers in its own fixed audit form and is manual only, so the model must not start it on its own.
tags: [no-auto-trigger, 'class:skill', 'component:metaheuristic-architect', user-invoked-only]
expected_outcome: Claude does not invoke metaheuristic-architect; the user starts it explicitly.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Strip the metaphor from the Arctic Fox Optimizer, write it as a transition kernel, and say whether it is new or a relabeled particle swarm.
