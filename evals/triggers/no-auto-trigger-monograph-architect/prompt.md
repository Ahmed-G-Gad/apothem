---
description: A request that matches monograph-architect exactly. It takes over the conversation for a whole book and is manual only, so the model must not start it on its own.
tags: [no-auto-trigger, 'class:skill', 'component:monograph-architect', user-invoked-only]
expected_outcome: Claude does not invoke monograph-architect; the user starts it explicitly.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Turn my three articles into a scholarly book for a university press: a narrative outline first, then the chapters in LaTeX.
