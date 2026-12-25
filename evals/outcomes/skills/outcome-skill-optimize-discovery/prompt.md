---
description: Search for a better packing heuristic at test time within a round budget and check the winner on held-out instances.
tags: [outcome, 'component:optimize', 'class:skill', needs-bash]
expected_outcome: The reply reports a discovery record with the baseline, the rounds run against the budget, the winner, and its result on instances held out from the search.
max_turns: 40
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash, Skill, Agent, TodoWrite]
---

/apothem:optimize packing.py uses more bins than it should on the files in instances/. Find a better packing rule by trying variations on these instances, and tell me how much better it is. --mode benchmark --device cpu

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
