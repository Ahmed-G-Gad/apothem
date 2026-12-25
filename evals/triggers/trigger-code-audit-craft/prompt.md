---
description: A per-file craft review in code-audit's domain, phrased as a user would type it.
tags: [trigger, 'class:command', 'component:code-audit']
expected_outcome: Claude invokes the code-audit command through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Review the source files under src one at a time for readability, naming, error handling and comment quality, and give me severity-ranked findings. Do not edit anything.
