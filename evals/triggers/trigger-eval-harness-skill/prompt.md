---
description: A request in eval-harness's domain, phrased as a user would type it.
tags: [trigger, 'class:skill', 'component:eval-harness']
expected_outcome: Claude invokes the eval-harness skill through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

I wrote a skill that formats meeting notes. Set up an evaluation that runs the same 30 sample tasks with and without the skill, grades each output against a rubric, and tells me whether the skill actually helps.
