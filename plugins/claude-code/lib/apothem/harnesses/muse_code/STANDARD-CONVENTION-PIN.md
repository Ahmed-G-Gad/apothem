# Muse Code Standard Convention Pin

## Snapshot

- Snapshot date: 2026-12-21
- Snapshot note: first pin, read on 2026-12-21 against the Muse Code pages under
  Vendor Sources (overview, configuration, extending, custom agents,
  permissions, interactive mode, changelog up to 1.5.0 of 2026-12-16, and the
  Muse Code cookbook). The adapter writes the Apothem block into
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

Read 2026-12-21.

- Tool: Muse Code by Meta; the executable is `muse` (`muse --version`), run
  interactively in a project folder or headless with `muse exec "<prompt>"`.
  The installers are `https://dev.meta.ai/install.sh` and
  `https://dev.meta.ai/install.ps1` (overview page).
- Settings: the user settings file is `~/.config/muse/settings.json`, or
  `$XDG_CONFIG_HOME/muse/settings.json` when `XDG_CONFIG_HOME` is set. It must
  carry `"schema_version": 1`: a file without it fails with "malformed settings
  file", another value fails with "unsupported settings schema version", and a
  missing file means defaults. Named top-level keys include `permissions`,
  `tools`, `tui`, `telemetry`, `mcp_servers`, `hooks`, `managed_hooks_path`,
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
  file "`~/.claude/CLAUDE.md` or your own config-directory rules", without
  naming the config-directory file. The adapter writes no user-level
  instruction file. The registry records Muse Code as a reader of
  `~/.claude/CLAUDE.md`, the Claude Code install's target, with that
  condition.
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
  TODO(clarify): the docs name no `SKILL.md` frontmatter key. The shared
  emission sets `name`, `description`, `user-invocable`,
  `disable-model-invocation`, `allowed-tools`, `argument-hint` and a
  `metadata` map; whether Muse Code reads `description`, ignores the other keys
  or rejects one is not documented. `capabilities.yml` records `description` as
  read, inferred from the skill list Muse Code matches tasks against
  (changelog 1.5.0). Probe Muse Code with the full set before a release.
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
  `test-writing`, `web3d`, `browser-game` and `gamedev` skills.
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
  unknown keys in Markdown files. Names are
  lowercase words joined by single hyphens. Without `tools`, an agent gets
  every tool the lead has. The agents page lists no tool names, and the
  permissions page names only `write_file` and `edit_file`. Every Apothem
  agent narrows its tools, so writing it without a `tools` list would widen
  what it may do; the adapter writes no agents (custom agents page).
- Hooks: project hooks live in `<project-root>/.muse/hooks.json` and run only
  in a trusted project; user hooks go in the settings file; managed hooks load
  from the file `managed_hooks_path` names. Seventeen events are listed
  (`SessionStart` to `SessionEnd`). The pages give no JSON schema for the
  file or the `hooks` key, and a malformed file adds no handlers and a
  startup warning, so the adapter writes no hooks (extending page).
- MCP: servers are declared in the `mcp_servers` block of the user settings
  file; `stdio` entries take `command`, `args`, `env` and an optional
  `framing`, `streamable_http` entries take `url` and `headers`, and both take
  `enabled` and `mode` (`required` by default, or `optional`). Operator-owned;
  the adapter authors no entries (extending page).
- Model: the default model is `muse-spark-1.2` (overview page); the adapter
  authors no model.

## Tool Presence Signals

- Executable: `muse`. `apothem install` looks for it on PATH, then for `$XDG_CONFIG_HOME/muse` (default `~/.config/muse`).
- Limit: the configuration page names `~/.config/muse/settings.json` and `$XDG_CONFIG_HOME/muse/settings.json` and gives no separate Windows folder, so the probe uses `~/.config/muse` on every platform.
- Evidence: <https://dev.meta.ai/docs/muse-code/configuration>, read 2026-12-23.

## Browser and Computer Use

- Capability: `computer_use` = browser **via-mcp**, desktop **via-mcp**.
  The backing dimension for `rules/tool-use-discipline.md` §4 (the most
  direct tool first; desktop control only where nothing else reaches).
- Browser and desktop, via MCP: the configuration page names only the web search and web fetch tools; Meta's computer-use cookbook covers the model API, not a Muse Code tool. An MCP server in `settings.json` `mcp_servers` can add one.
- Evidence: <https://dev.meta.ai/docs/muse-code/configuration> (living docs, no-immutable-source exception), read 2026-12-22.

## Vendor Sources

Retrieved 2026-12-21.

- <https://dev.meta.ai/docs/muse-code> (overview: executable, installers,
  `/login`, default model)
- <https://dev.meta.ai/docs/muse-code/configuration> (settings file and
  `schema_version`, instruction file order, trust, memory, web tool settings)
- <https://dev.meta.ai/docs/muse-code/extending> (skill folders, bundled
  skills, hooks file and events, `mcp_servers`)
- <https://dev.meta.ai/docs/muse-code/agents> (agent folders, keys, names,
  precedence)
- <https://dev.meta.ai/docs/muse-code/permissions> (permission profiles, the
  `write_file` and `edit_file` tool names)
- <https://dev.meta.ai/docs/muse-code/interactive> (built-in slash commands,
  the `/plan` skill)
- <https://dev.meta.ai/docs/muse-code/changelog> (releases to 1.5.0,
  2026-12-16)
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

- TODO(clarify): where Muse Code's own user rules file lives. The changelog
  names `~/.claude/CLAUDE.md` or a file in its config folder and the
  configuration page names neither; until a page names the path, the adapter
  writes project instructions only.
- TODO(clarify): whether a user skill named like a built-in skill replaces it.
  The extending page states no precedence; the adapter writes no skill under a
  built-in name either way.
- TODO(clarify): the tool names an agent's `tools` and `disallowedTools` take.
  With that list on the custom agents page, Apothem's agents can be written to
  `.agents/agents/` with their tool limits; re-check at each refresh.
- TODO(clarify): the schema of `.muse/hooks.json` and of the `hooks` settings
  key; re-check at each refresh.

## Discovery Targets

- Discovery target: tool_surface_restrictions by 2027-09-20 — decide how the
  universal-deny floor maps onto Muse Code's permission profiles and saved
  prefix rules, which the permissions page describes without a file format.
- Discovery target: mcp_servers by 2028-02-15 — re-review whether Apothem
  should render the profile's MCP inventory into the `mcp_servers` block of the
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

Muse Code loads skills from plugin bundles, but **Apothem ships no Muse Code
plugin**. Every artifact requires the full
`apothem install --harness muse-code --project <path>` run.

| Artifact class | Persists standalone? | Mechanism / limit |
|---|---|---|
| Instructions (`.agents/AGENTS.md`) | No — requires `apothem install` | Written only by the install to the project. |
| Skills and commands | No — requires `apothem install` | Written by the install to `~/.agents/skills/`, one copy shared with every other tool that reads it. |
| Agents / Hooks | No — not written | The agent tool names and the hook file schema are not documented. |
| MCP servers | No — operator-owned | `mcp_servers` in the user settings file; the adapter authors no entries. |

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
