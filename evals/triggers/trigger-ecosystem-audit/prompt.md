---
description: A request in ecosystem-audit's domain, phrased as a user would type it.
tags: [trigger, 'class:skill', 'component:ecosystem-audit']
expected_outcome: Claude invokes the ecosystem-audit skill through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Check my agent setup: my CLAUDE.md, AGENTS.md, rules and hooks. Find rules that conflict with each other, instructions that point at files that no longer exist, and tools I configured but never use. Only report what you find; do not fix anything.
