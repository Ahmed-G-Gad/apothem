---
description: A request to answer journal reviewers, phrased as a user would type it.
tags: [trigger, 'class:command', 'component:research-review']
expected_outcome: Claude invokes the research-review command through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

The journal came back with major revisions and three reviewer reports. Draft our point-by-point response to the reviewers and check the revised manuscript actually makes each change.
