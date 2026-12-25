---
description: A design-to-code drift check in architecture-review's domain.
tags: [trigger, 'class:command', 'component:architecture-review']
expected_outcome: Claude invokes the architecture-review command through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Compare our design document with the code and list every place they have drifted apart, including modules that ended up in the wrong layer.
