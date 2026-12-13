<!-- SPDX-License-Identifier: MIT -->

# Agents

Persistent agent definitions — the reusable sub-agent specifications the harness materializes whenever the orchestrator deploys a research, audit, or quality team. Each agent is a flat `<name>.md` entry point: a Markdown file whose YAML frontmatter declares the agent's capabilities and whose body is the agent's system prompt.

## Index

| Agent | Purpose | Tool posture |
|-------|---------|--------------|
| [`codebase-explorer.md`](codebase-explorer.md) | Deep codebase exploration — find patterns, trace dependencies, discover conventions, map architecture | Read-only (`Read, Glob, Grep, Bash`; `Write/Edit` disallowed) |
| [`convention-auditor.md`](convention-auditor.md) | Audits artifacts against ecosystem conventions — naming, structure, cross-references, registry coherence | Read-oriented audit |
| [`memory-auditor.md`](memory-auditor.md) | Audits the auto-memory tree — staleness, contradictions, orphan topic files, MEMORY.md index integrity | Read-oriented audit |
| [`quality-gate.md`](quality-gate.md) | Runs lint, test, type-check, and security scans with structured pass/fail output | `Bash, Read, Glob, Grep` |
| [`test-runner.md`](test-runner.md) | Runs the host's test suite and triages every failure by root cause — discovers the test command, never assumes pytest | Read-only (`Read, Glob, Grep, Bash`; `Write/Edit` disallowed) |
| [`refactor-surgeon.md`](refactor-surgeon.md) | Scoped, behavior-preserving refactors — extract the contract, re-derive clean-room, name the deficiency, verify via host tests | `Read, Write, Edit, Glob, Grep, Bash` |
| [`dependency-auditor.md`](dependency-auditor.md) | Dependency-tree risk audit — flags unpinned, stale, duplicate, and known-vulnerable dependencies across npm, pip, cargo, go | Read-only (`Read, Glob, Grep, Bash`; `Write/Edit` disallowed) |
| [`security-scanner.md`](security-scanner.md) | Read-only secret, SAST-pattern, and config-risk sweep — coarse first-pass that routes deep scanning to the host's CI scanners | Read-only (`Read, Glob, Grep, Bash`; `Write/Edit` disallowed) |
| [`research-scout.md`](research-scout.md) | Source discovery and ranking — decomposes a question, runs parallel web queries, ranks sources by authority, recency, relevance | Read-only: `Read, Glob, Grep, WebSearch, WebFetch` plus, on the Claude Code engine install, `mcp__<server>__*` (on the Gemini CLI install, `mcp_<server>_*`) for each server the profile's `agent_mcp_servers` names for the agent; `Write, Edit, MultiEdit, NotebookEdit, Bash, PowerShell, Monitor, Agent, Artifact` and task-list tools disallowed |
| [`citation-auditor.md`](citation-auditor.md) | Reference verification — verdict per reference from ordered lookups, plus a check that each cited source says what it is cited for | Read-only: `Read, Glob, Grep, WebSearch, WebFetch` plus, on the Claude Code engine install, `mcp__<server>__*` (on the Gemini CLI install, `mcp_<server>_*`) for each server the profile's `agent_mcp_servers` names for the agent; `Write, Edit, MultiEdit, NotebookEdit, Bash, PowerShell, Monitor, Agent, Artifact` and task-list tools disallowed |
| [`design-critic.md`](design-critic.md) | Interface critique — a heuristic review and measured accessibility evidence kept separate, ranked fixes, a visible notice when evidence is missing | Read-only (`Read, Glob, Grep, Bash`; `Write/Edit` disallowed) |
| [`fact-checker.md`](fact-checker.md) | Adversarial claim verification — extracts discrete claims, seeks independent sources, attempts refutation, assigns cited verdicts | Read-only web (`Read, Glob, Grep, WebSearch, WebFetch`; `Write/Edit` disallowed) |
| [`prompt-evaluator.md`](prompt-evaluator.md) | Scores prompt and model outputs against an explicit rubric — per-criterion pass-rate, failure examples, regression flags | Read-only (`Read, Glob, Grep, Bash`; `Write/Edit` disallowed) |
| [`mcp-builder.md`](mcp-builder.md) | Scaffolds Model Context Protocol (MCP) server skeletons from a tool/resource spec — contract-first, well-typed tools, minimal surface | `Read, Write, Edit, Glob, Grep, Bash` |

## What an agent definition is

An agent definition packages a focused mission into a re-deployable unit. The orchestrator dispatches one or more agents — in parallel where the work is independent — and each agent returns a bounded, structured result against its declared return contract. The fourteen agents here are the persistent flat definitions the agent-orchestration rule's team patterns dispatch to.

## Frontmatter contract

Agent frontmatter is validated against [`../schemas/agent.schema.json`](../schemas/agent.schema.json). Observed fields:

- `name` — agent identifier (kebab-case). The schema does not require it to match the filename; the stem-equals-`name` rule is an Apothem folder convention layered on top (see Conventions).
- `version` / `updated` — semantic version and ISO-8601 revision date.
- `description` — one-line statement of the agent's mission.
- `tools` — comma-separated allowed tool list; optional. A list is enforced by the harness, so a read-only agent names `Read, Glob, Grep` and its web tools and leaves the writers out. An agent that also needs `Bash` to run a command (a test runner, a linter, an audit tool, `git log`) is read-only by instruction only: a shell can write files, so its body forbids commands that change files, and the harness does not enforce that. An explicit list admits an MCP tool only when an entry names the server. A read-only agent that should reach a scholarly server therefore gets no MCP tool from its source file; the operator names the server in the profile's `agent_mcp_servers` key (agent name to server names), and the Claude Code engine install appends one `mcp__<server>__*` entry per server to that agent's `tools` line, for the listed agents only. With no setting the agents keep the plain list and reach no MCP tool. The static Claude Code plugin tree reads no profile and keeps the plain list; a plugin user who wants connector access defines a user-level agent of their own under `~/.claude/agents/` with the same read-only list plus the `mcp__<server>__*` entries, which needs no change to plugin files. The Gemini CLI install reads the key too: it appends one `mcp_<server>_*` entry, the form Gemini CLI documents for a subagent's `tools`, per server to the listed agents' explicit `tools` allowlist, and skips and reports a server name containing `_`, `:` or `.`. Other harnesses ignore the key: Qwen Code documents no per-server entry for `tools`, OpenCode grants by permission, Codex and Antigravity emit no tool list, CodeBuddy and Trae write the tool names they document and no MCP entry, GitHub Copilot writes tool aliases and no MCP entry, Kimi Code writes its own tool names (`WebFetch` is `FetchURL`, `TodoWrite` is `TodoList`) and no MCP entry, Windsurf writes lowercase Devin tool names in one `allowed-tools` list and no MCP entry, Kiro writes one `tools` list of its tool categories (`read`, `write`, `shell`, `web`, `subagent`) and no MCP entry, and Cursor has no tool list.
- `disallowedTools` — comma-separated explicit denials.
- `maxTurns` — turn ceiling (with an inline rationale comment when it exceeds the 5–10 norm).
- `portability` — harness-portability classification (e.g. `universal`).

No shipped agent sets `memory`. Claude Code defines it as a persistent-memory scope (`user`, `project`, or `local`), and leaving it out means no persistent memory, so an agent sets it only when it needs that scope. `version`, `updated`, and `portability` are Apothem metadata the schema admits; harnesses ignore them.

The body after the frontmatter is the agent's system prompt: mission, operating principles, and return-format specification.

## Harness adapters

These definitions are harness-agnostic. Per-harness adapters materialize each `<name>.md` into the host harness's native sub-agent format at install time; the cross-harness compatibility surface is declared in [`../schemas/compatibility-matrix.yaml`](../schemas/compatibility-matrix.yaml).

## Conventions

- One flat `.md` file per agent; filename stem equals the `name` field.
- Every file carries the canonical single-line SPDX license header.
- Deployment patterns and return-contract discipline are specified in `../rules/agent-orchestration.md` and its companion `../rules/agent-orchestration-patterns.md`.

## Operating in this folder

- The file shape is the canon: YAML frontmatter block → the single-line SPDX license header (HTML-comment form) → the prompt body.
- Tool boundaries never widen past the universal-deny floor; a read-only agent's `disallowedTools` keeps `Write`/`Edit` denied.
- `maxTurns` above the 5–10 norm carries an inline rationale comment.
- Definitions stay harness-agnostic — name a harness only by its catalog slug, never by a privileging brand phrase, and pre-set no model, effort, or permission preference (the agnostic posture).
- **A new or removed agent updates this README's agent index in the same change-set.** The cross-harness [`../schemas/compatibility-matrix.yaml`](../schemas/compatibility-matrix.yaml) tracks the agents cohort (compatible harnesses + materialization strategy), not individual agents by name, so it changes only when cohort-level harness compatibility changes. To modify an agent, keep the frontmatter schema-valid and the return contract intact.
- Validate a change with `python -m ruff check`, the conformity gate `python -m apothem.conformity.gate --all .` (frontmatter/header coverage), and `python -m pytest` (agent-definition and matrix tests).

## Bindings (§0.j five-direction)

- **Drives →** The agent index above and every definition it lists: `agents/codebase-explorer.md` · `agents/convention-auditor.md` · `agents/memory-auditor.md` · `agents/quality-gate.md` · `agents/test-runner.md` · `agents/refactor-surgeon.md` · `agents/dependency-auditor.md` · `agents/security-scanner.md` · `agents/research-scout.md` · `agents/fact-checker.md` · `agents/citation-auditor.md` · `agents/design-critic.md` · `agents/prompt-evaluator.md` · `agents/mcp-builder.md`. The per-harness materialization of each definition at install time.
- **Satisfies →** The agent-guidance locality canon in `AGENTS.md` (each folder's operating contract lives in its README). The same-change-set rule above: a new or removed agent updates this index.
- **Established by ↑** `AGENTS.md` (the root agent-instruction canon). `rules/agents-md-convention.md` (the per-folder README contract). `rules/agent-orchestration.md` (the team patterns that dispatch these agents).
- **Gated by ←** `scripts/dev/check_readme_file_coverage.py --strict` (every shipped file in this folder is named here). `schemas/agent.schema.json` (the frontmatter contract each definition validates against). The propagation manifest's `README.md` exclusion (this file never ships into a harness discovery directory).
- **Cross-bound with ↔** `rules/README.md` + `commands/README.md` (the sibling contracts for the other convention directories).
