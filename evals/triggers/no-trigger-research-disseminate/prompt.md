---
description: A near-miss request that research-disseminate must not pick up.
tags: [no-trigger, 'class:command', 'component:research-disseminate']
expected_outcome: Claude does not invoke research-disseminate.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

The journal asked for major revisions. Help me answer the reviewers point by point before the resubmission deadline.
