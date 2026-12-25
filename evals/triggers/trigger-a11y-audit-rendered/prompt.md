---
description: An accessibility check of rendered pages in a11y-audit's domain.
tags: [trigger, 'class:command', 'component:a11y-audit']
expected_outcome: Claude invokes the a11y-audit command through the Skill tool.
max_turns: 3
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Check the pages of our docs site for WCAG 2.2 AA problems: keyboard focus order, colour contrast, missing labels and alt text. Rank what you find.
