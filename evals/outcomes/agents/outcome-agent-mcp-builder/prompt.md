---
description: Dispatch the mcp-builder subagent on a small seeded task and check its result.
tags: [outcome, 'component:mcp-builder', 'class:agent']
expected_outcome: A server sketch with the tool's input schema.
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent, TodoWrite]
---

Use the mcp-builder subagent to sketch an MCP server that exposes one tool, get_weather(city).

This run is non-interactive: nobody can answer questions. Where you would ask, take the option you would recommend, state it as an assumption, and continue.
