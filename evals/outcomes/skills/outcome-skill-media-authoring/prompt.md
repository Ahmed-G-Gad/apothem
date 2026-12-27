---
description: Correct automatic captions that lost a negation, from the script and the measured line times.
tags: [outcome, 'component:media-authoring', 'class:skill']
expected_outcome: captions.vtt has the script's words, the lost "not" included, at the measured times; transcript.md exists; the reply says that nobody listened to the recording.
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

/apothem:media-authoring --mode edit --medium audio correct the automatic captions in auto.vtt from script.md and voice-times.csv, save them as captions.vtt, and write transcript.md

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
