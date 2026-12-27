---
description: A request in prompt-engineering's domain, phrased as a user would type it.
tags: [trigger, 'class:skill', 'component:prompt-engineering']
expected_outcome: Claude invokes the prompt-engineering skill through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

I want a small team of agents that turns each week's support tickets into a list of product fixes. Work out which agents it needs, what each one hands to the next, their prompts, and how I test that it works before I build it.
