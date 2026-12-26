---
description: A request in media-authoring's domain, phrased as a user would type it.
tags: [trigger, 'class:skill', 'component:media-authoring']
expected_outcome: Claude invokes the media-authoring skill through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Make a 40-second animated video with a voice-over that shows how a pin tumbler lock opens, with captions, for people who have never seen the inside of one.
