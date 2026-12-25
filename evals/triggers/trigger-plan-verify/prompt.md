---
description: A request in plan-verify's domain, phrased as a user would type it.
tags: [trigger, 'class:command', 'component:plan-verify']
expected_outcome: Claude invokes the plan-verify command through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

We finished building every phase of the plan suite in .apothem/plans/search-revamp. Check that what we built matches the spec and list every place it diverges.
