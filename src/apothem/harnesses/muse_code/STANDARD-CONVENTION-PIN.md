# Muse Code Standard Convention Pin

## Snapshot

- Snapshot date: 2026-12-28
- Snapshot note (2026-12-28): the overview, configuration, extending, custom
  agents, permissions, interactive mode and changelog pages were read on
  2026-12-27, up to 1.5.5 of 2026-12-23. The Linux build of 1.5.5
  (`1.5.5-R11585.1`, checksum matched) was run on a generated home and project
  with no sign-in, no network and no model. Facts marked "run" below were seen
  there and stand on no page. The adapter writes the Apothem block into
  `<project>/.agents/AGENTS.md`, the skills and command skills into the shared
  `~/.agents/skills/`, and the rules and templates corpus into
  `~/.config/apothem/`.
- Adapter source: `src/apothem/harnesses/muse_code/`
- Evidence level: vendor-doc pinned (living docs; no-immutable-source
  exception). The pages carry no date of their own; the changelog gives the
  release each behavior shipped in. No vendor-native UI claim is made here.
- canonical-filename: `.agents/AGENTS.md`
- vendor-doc-url: <https://dev.meta.ai/docs/muse-code>

## Official Surface Refresh

Read 2026-12-27.

- Tool: Muse Code by Meta; the executable is `muse` (`muse --version`), run
  interactively in a project folder or headless with `muse exec "<prompt>"`.
  The installers are `https://dev.meta.ai/install.sh` and
  `https://dev.meta.ai/install.ps1` (overview page).
- Settings: the user settings file is `~/.config/muse/settings.json`, or
  `$XDG_CONFIG_HOME/muse/settings.json` when `XDG_CONFIG_HOME` is set. It must
  carry `"schema_version": 1`: a file without it fails with "malformed settings
  file", another value fails with "unsupported settings schema version", and a
  missing file means defaults. Named top-level keys include `permissions`,
  `tools`, `tui`, `telemetry`, `mcpServers`, `hooks`, `managed_hooks_path`,
  `runtime_capabilities`, `contributor_mode_enabled` and
  `session_retention_days`. The configuration page names no project settings
  file and no Windows path; the changelog for 1.4.21 says each Windows account
  needs its own config folder, set through `XDG_CONFIG_HOME`. The adapter
  writes no settings file.
- Instructions: Muse Code walks up from the workspace root to the nearest
  `.git` folder. In each folder the first file that exists of `AGENTS.md`,
  `CLAUDE.md`, `.agents/AGENTS.md` and `.claude/CLAUDE.md` wins. Project rules
  override user rules, the deeper project file wins, user rules always load,
  and project rules load only after the user trusts the workspace. `muse init`
  writes `AGENTS.md` in the current folder (configuration page).
- Instructions, adapter target: the adapter writes its sentinel-delimited
  block into `<project>/.agents/AGENTS.md`, the third file in that order. The
  project `AGENTS.md` is the target of the Kimi Code install's block, and a
  file holds one Apothem block, so two installs writing it would replace each
  other's block. Muse Code reads `.agents/AGENTS.md` only when the project
  folder holds no `AGENTS.md` or `CLAUDE.md`; the install and update print an
  `instruction_shadowing` warning naming the file that hides it, and a second
  one when the new file hides text in `.claude/CLAUDE.md`. Antigravity also
  loads `<project>/.agents/AGENTS.md` at each workspace level
  (<https://antigravity.google/docs/rules>, read 2026-12-21), so the registry
  records the file as a shared root that Muse Code owns and Antigravity reads.
- Instructions, user level: the configuration page says user rules always load
  and names no path for them. The changelog for 1.4.23 calls the user rules
  file "`~/.claude/CLAUDE.md` or your own config-directory rules". The second is
  `~/.config/muse/AGENTS.md` (run): when it exists, `~/.claude/CLAUDE.md` is not
  loaded, and otherwise it is. The adapter writes no user-level instruction
  file, because one there would hide the user's `~/.claude/CLAUDE.md`. The
  registry records Muse Code as a reader of `~/.claude/CLAUDE.md`, the Claude
  Code install's target, with that condition.
- Skills: user skills load from `$XDG_CONFIG_HOME/muse/skills` and
  `~/.agents/skills`, and Muse Code also discovers `~/.claude/skills` and
  `$CODEX_HOME/skills` (`~/.codex/skills` when `CODEX_HOME` is unset); project
  skills load from `<repo>/.agents/skills/<skill-id>/SKILL.md`, and Muse Code
  also scans the project's `.codex/skills` and `.claude/skills` (extending
  page). The adapter writes Apothem's skills, plus its commands wrapped as
  skills, to `~/.agents/skills/`, the one user-level copy shared with Codex,
  GitHub Copilot, Windsurf and Zed, with the same bytes. The skill sources are
  built-in, user, project and plugin; the page states no precedence among
  them. From 1.4.24 the TUI, and from 1.4.25 `muse exec`, say at startup when a
  user or project skill has the same name as a built-in skill (changelog).
- Skill keys (run): `muse skills validate --json` accepts every key the shared
  emission sets and names `allowed-tools`, `argument-hint`, `description`,
  `disable-model-invocation`, `metadata`, `name` and `user-invocable` as known.
  All 72 installed skills are valid. The 20 with
  `disable-model-invocation: true` load for the user only. `allowed-tools` is
  "recorded as advisory metadata": it grants and limits nothing. No page names
  a `SKILL.md` key.
- Skill list size (run): the list the model sees is limited to 32 KB, Muse Code's
  own 28 skills included. Past that, a description is cut to its first sentence,
  or replaced by `metadata.short-description` when the skill has one, and the
  start prints "`skills_catalog` was trimmed to fit its size limit". The shared
  emission writes that key with the first request the skill is for, so the list
  keeps it.
- Built-in names: the interactive page lists `/help`, `/keymap`, `/new`,
  `/clear`, `/name`, `/resume`, `/fork`, `/rewind`, `/side` (alias `/btw`),
  `/compact`, `/recap`, `/export`, `/copy`, `/goal`, `/loop`, `/tasks`,
  `/subagents`, `/stop`, `/workflows`, `/voice`, `/settings`, `/effort` and the
  built-in `/plan` skill; the overview page names `/login`; the agents page
  names `/models`; the extending page names the `/grill`, `/taste`,
  `/threejs` and `/migrate` skills; the cookbook names `/grilling` and
  `/grill-with-docs`; the changelog names the `/context`, `/plugins`, `/hud`,
  `/status`, `/cron`, `/model`, `/usage`, `/exit`, `/logout`, `/feedback`,
  `/bug`, `/rules`, `/mcp` and `/theme` commands and the `git`,
  `test-writing`, `web3d`, `browser-game` and `gamedev` skills. The `/help`
  list and the bundled skills of 1.5.5 (run) add the rest.
  `apothem.lib.harness_builtin_names` lists them, so no install writes an
  Apothem skill under one of those names. Because `~/.agents/skills/` is
  shared, the install leaves out every name any tool that writes it uses:
  `goal`, `plan` and `research` are the Apothem names left out.
- Agents: Markdown files with YAML frontmatter, the body being the prompt, in
  `.agents/agents/` (project, after the workspace is trusted) and
  `~/.config/muse/agents/` (`$XDG_CONFIG_HOME/muse/agents/` when set). Keys:
  `name`, `description` (required, up to 4,096 bytes), `model`, `effort`
  (`none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max` or `ultra`),
  `tools` and `disallowedTools` (arrays of tool names). The page says a
  definition with an unrecognized key or a wrong type is invalid and cannot be
  spawned in the section on the JSON `--agents` format; it says nothing of
  unknown keys in Markdown files, and a Markdown file with an extra key still
  runs (run). Names are lowercase words joined by single hyphens. Without
  `tools`, an agent gets every tool the lead has. The agents page lists no tool
  names, and the permissions page names only `write_file` and `edit_file`. The
  running tool has `read_file`, `search`, `write_file`, `edit_file`, `bash`,
  `web_search` and `web_fetch` among others; an agent with `tools:
  ["read_file", "search"]` got those two and the subagent controls, and one
  with `["Read", "Grep"]` was refused (run). A `disallowedTools` list that names
  only `bash` leaves other shell tools, so an agent needs an allow list. Every
  Apothem agent narrows its tools, and the names it would need are on no page,
  so the adapter writes no agents.
- Hooks: project hooks live in `<project-root>/.muse/hooks.json` and run only
  in a trusted project; user hooks go in the settings file; managed hooks load
  from the file `managed_hooks_path` names. Seventeen events are listed
  (`SessionStart` to `SessionEnd`). The pages give no JSON schema for the
  file or the `hooks` key, and a malformed file adds no handlers and a
  startup warning, so the adapter writes no hooks (extending page). 1.5.5
  accepts the Claude Code form in a trusted project: event, matcher, then
  `type: command` with `command` and `timeout`, with JSON on stdin (run).
- MCP: servers are declared in the `mcpServers` block of the user settings
  file. The extending page still shows the older `mcp_servers`; with both keys
  in one file every user server is dropped (run). A trusted project's
  `.mcp.json` is read too and overrides the user settings (changelog). `stdio` entries take `command`, `args`, `env` and an optional
  `framing`, `streamable_http` entries take `url` and `headers`, and both take
  `enabled` and `mode` (`required` by default, or `optional`). Operator-owned;
  the adapter authors no entries (extending page).
- Shell sandbox: `.agents`, and everything outside the workspace and a temporary
  folder, is read-only for a command Muse Code runs (permissions page). So
  `apothem install`, `update` and `profile set` belong in the user's own
  terminal.
- Model: the default model is `muse-spark-1.2` (overview page); the adapter
  authors no model.

## Tool Presence Signals

- Executable: `muse`. `apothem install` looks for it on PATH, then for `$XDG_CONFIG_HOME/muse` (default `~/.config/muse`).
- Limit: the configuration page names `~/.config/muse/settings.json` and `$XDG_CONFIG_HOME/muse/settings.json` and gives no separate Windows folder, so the probe uses `~/.config/muse` on every platform.
- Evidence: <https://dev.meta.ai/docs/muse-code/configuration>, read 2026-12-23.

## Browser and Computer Use

- Capability: `computer_use` = browser **via-mcp**, desktop **built-in**.
  The backing dimension for `rules/tool-use-discipline.md` §4 (the most
  direct tool first; desktop control only where nothing else reaches).
- Desktop: Computer Use is part of Muse Code. The changelog names it at 1.4.10, and 1.5.5 carries `/computer-use on` with setup text for macOS permissions (run). No page names the platforms.
- Browser, via MCP: no page names a browser tool, only web search and web fetch. An MCP server can add one.
- Evidence: <https://dev.meta.ai/docs/muse-code/changelog> and <https://dev.meta.ai/docs/muse-code/configuration> (living docs, no-immutable-source exception), read 2026-12-27.

## Vendor Sources

Retrieved 2026-12-27, except the cookbook and the Antigravity page, read
2026-12-21.

- <https://dev.meta.ai/docs/muse-code> (overview: executable, installers,
  `/login`, default model)
- <https://dev.meta.ai/docs/muse-code/configuration> (settings file and
  `schema_version`, instruction file order, trust, memory, web tool settings)
- <https://dev.meta.ai/docs/muse-code/extending> (skill folders, bundled
  skills, hooks file and events, MCP servers)
- <https://dev.meta.ai/docs/muse-code/agents> (agent folders, keys, names,
  precedence)
- <https://dev.meta.ai/docs/muse-code/permissions> (permission profiles, the
  `write_file` and `edit_file` tool names)
- <https://dev.meta.ai/docs/muse-code/interactive> (built-in slash commands,
  the `/plan` skill)
- <https://dev.meta.ai/docs/muse-code/changelog> (releases to 1.5.5,
  2026-12-23)
- <https://dev.meta.ai/docs/cookbook/muse-code> (the `/grilling` and
  `/grill-with-docs` skills)
- <https://antigravity.google/docs/rules> (Antigravity, another registered
  tool, loads `.agents/AGENTS.md` in each workspace folder)

## Web-Fetch / Browser-Retrieval Surface

- Capability: `web_fetch` = **yes**. The backing dimension for
  `rules/authoritative-referencing-access.md §2` step 1 ("a fetch or browser
  capability").
- Vendor-confirmed: Muse Code's web fetch tool is on by default
  (`tools.web_fetch.enabled`), and its web search tool runs in `client` mode by
  default (`tools.web_search.mode`: `client`, `hosted` or `off`); the
  `MUSE_ENABLE_WEB_TOOLS=0` variable removes both for one run.
- Evidence: <https://dev.meta.ai/docs/muse-code/configuration> (living docs,
  no-immutable-source exception), read 2026-12-21.

## Open Questions

- TODO(clarify): whether a user skill named like a built-in skill replaces it.
  The extending page states no precedence; the adapter writes no skill under a
  built-in name either way.
- TODO(clarify): the tool names an agent's `tools` takes, as a published list.
  1.5.5 shows them, and no page does. With that list, Apothem's agents can be
  written to `.agents/agents/` with their tool limits; re-check at each refresh.
- TODO(clarify): the published schema of `.muse/hooks.json` and of the `hooks`
  settings key; re-check at each refresh.

## Discovery Targets

- Discovery target: tool_surface_restrictions by 2027-09-20 — decide how the
  universal-deny floor maps onto Muse Code's permission profiles and saved
  prefix rules, which the permissions page describes without a file format.
- Discovery target: mcp_servers by 2028-02-15 — re-review whether Apothem
  should render the profile's MCP inventory into the `mcpServers` block of the
  user settings file or keep naming it as operator-owned. Decided 2026-12-21:
  not now. Apothem does not manage MCP servers; users keep their own MCP
  configuration, and the adapter authors no entries.

## Long Context and Compaction

- Status: profile-managed, as [the harness contract](../README.md#what-every-pin-shares) describes.
- Vendor compaction: automatic when the context fills, and `/compact`. Evidence: <https://dev.meta.ai/docs/muse-code/interactive>, read 2026-12-25.
- Vendor memory: three scopes, each with a `MEMORY.md` index: personal project memory on the machine (the default), project memory in `<repo>/.agents/memory/`, and personal memory across projects. Evidence: <https://dev.meta.ai/docs/muse-code/configuration.md>, read 2026-12-25.
- Model, effort and planning controls: in `src/apothem/lib/harness_model_controls.py`. Evidence: <https://dev.meta.ai/docs/muse-code/configuration.md> and <https://dev.meta.ai/docs/muse-code/agents.md>, read 2026-12-26.

## Large-Codebase Practice Projection

- Layered context: declared in `capabilities.yml` under
  `layered_context_surface` — `.agents/AGENTS.md` plus the shared skills folder
  and the rules and templates corpus; no vendor-native hierarchy is claimed
  beyond that file and template surface.
- LSP symbol navigation: `tracked-gap` until a vendor-ratified plugin or tool
  surface is pinned.
- Hook learning capture: routed through the `persistent-conventions-vigilance`
  artifact-evolution cycle; pass-class hooks stay silent and recurring findings
  become rule, skill, hook, or documentation updates.

## Plugin-alone Persistence

Muse Code installs plugins, its own and those in the Claude Code and Codex
formats, but **Apothem ships no Muse Code plugin**. Muse Code 1.5.5 refuses
Apothem's Claude Code plugin, because its hooks set `onFailure`, which Claude Code
needs on Windows without Git Bash (run). Every artifact requires the full
`apothem install --harness muse-code --project <path>` run.

| Artifact class | Persists standalone? | Mechanism / limit |
|---|---|---|
| Instructions (`.agents/AGENTS.md`) | No — requires `apothem install` | Written only by the install to the project. |
| Skills and commands | No — requires `apothem install` | Written by the install to `~/.agents/skills/`, one copy shared with every other tool that reads it. |
| Agents / Hooks | No — not written | No page gives the agent tool names or the hook file schema. |
| MCP servers | No — operator-owned | `mcpServers` in the user settings file; the adapter authors no entries. |

## Refresh cadence

Re-verify against vendor reality every 90 days. On refresh, update the snapshot
date, the retrieval date under Vendor Sources, and any moved URL in the same
change-set, and emit a `[Pin — refreshed: muse_code; …]` ledger entry per
`rules/disclosure-ledger.md`. A pin older than 90 days, or a discovery target
past its date, fails `scripts/dev/validate_harness_convention_pins.py`.

## Bindings

- Established by ↑ `rules/harness-adapter-shape-schemas.md` §6.
- Cross-bound with ↔ `src/apothem/harnesses/muse_code/__init__.py` (the adapter
  whose discovery walk this pin anchors).
