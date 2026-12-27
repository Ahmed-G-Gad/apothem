# Cline Standard Convention Pin

## Snapshot

- Snapshot date: 2026-12-21
- Snapshot note: first pin, read 2026-12-21 against the docs.cline.bot pages under Vendor Sources and the cline/cline release list. Every page was read as Markdown (each docs URL also serves a `.md` form); the site index at <https://docs.cline.bot/llms.txt> was used to find them.
- Adapter source: `src/apothem/harnesses/cline/`
- Evidence level: vendor-doc pinned (living docs; no-immutable-source exception). No vendor-native UI claim is made here.
- canonical-filename: `apothem-rules.md`
- vendor-doc-url: <https://docs.cline.bot/getting-started/config.md>

## Official Surface Refresh

- Executable and install (read 2026-12-21): the CLI installs with `npm install -g cline` (Node.js 20 or later, 22 recommended) and runs as `cline`; `cline auth` signs in. Sources: <https://docs.cline.bot/getting-started/installing-cline.md>, <https://docs.cline.bot/usage/cli-overview.md>, <https://docs.cline.bot/cli/cli-reference.md>.
- Configuration folder (read 2026-12-21, config page): `~/.cline/` is shared by the IDE extension, the CLI and the SDK. It holds `data/settings/providers.json`, `data/settings/global-settings.json`, `data/settings/cline_mcp_settings.json`, and the folders `rules/`, `workflows/`, `hooks/`, `skills/`, `agents/`, `plugins/` and `cron/`. A project keeps the same folders under `.cline/`. The `CLINE_DIR` environment variable replaces `~/.cline/` (the same as `--config <path>`), and `CLINE_DATA_DIR` replaces `~/.cline/data/`. The adapter resolves its folder from `CLINE_DIR` and otherwise uses `~/.cline/`.
- Cross-tool locations (read 2026-12-21, config page, section "Legacy and cross-tool locations"): project `.clinerules/`, `AGENTS.md` and `.agents/skills/`; global `~/.agents/AGENTS.md` and `~/.agents/skills/`.
- Rules (read 2026-12-21, <https://docs.cline.bot/customization/cline-rules.md>): workspace rules go in `.clinerules/` or `.cline/rules/`; global rules are read from `Documents/Cline/Rules` and also from `~/.cline/rules` and `~/Cline/Rules`. Cline also reads `AGENTS.md` and `~/.agents/AGENTS.md`, and detects `.cursorrules` and `.windsurfrules`. Workspace rules win a conflict with global rules. Rule files are Markdown. A file with no frontmatter is always active; a `paths:` list of globs in YAML frontmatter limits a rule to matching files, and `paths: []` turns it off. The adapter writes one file, `apothem-rules.md`, with no frontmatter, in `~/.cline/rules/` (the folder that moves with `CLINE_DIR`). It does not write `~/.agents/AGENTS.md`: that file is shared by every tool that reads the cross-tool folder.
- Rules folder contents: the adapter's harness root is the Cline folder (`~/.cline/`, or `CLINE_DIR`), so Apothem's working folder `.apothem/` (its context, learning and memory stores, JSON files) lands at `~/.cline/.apothem/`, beside the rules folder, and the rules file is the only thing written in the rules folder. The docs do not say which files of a rules folder are read, nor how a subfolder there is treated. The CLI source (`discoverRulesLikeFiles` in <https://github.com/cline/cline/blob/9989d14323e87ca176c90916100e9437751b9129/sdk/packages/core/src/extensions/config/user-instruction-config-loader.ts>, read 2026-12-21) reads only the `.md`, `.markdown` and `.txt` files at the top of a rules folder and no subfolder, and `resolveGlobalRulesConfigPaths` in <https://github.com/cline/cline/blob/9989d14323e87ca176c90916100e9437751b9129/sdk/packages/shared/src/storage/paths.ts> (read 2026-12-21) puts `<CLINE_DIR>/rules` first among the global rule folders. The adapter keeps every other cohort out of the rules folder.
  TODO(clarify): which files of `~/.cline/rules` the IDE extension reads; the source above is the CLI's.
- Skills (read 2026-12-21, <https://docs.cline.bot/customization/skills.md>): project skills live in `.cline/skills/`, `.clinerules/skills/` or `.claude/skills/`; global skills in `~/.cline/skills/`. A skill is a folder with a `SKILL.md` whose frontmatter needs `name`, which must exactly match the folder name, and `description`, at most 1024 characters. A global skill wins over a project skill of the same name. Cline starts a skill through its `skills` tool when a request matches the description, and the user can type `/` and pick it. The config page also lists `~/.agents/skills/` as a global cross-tool skills folder. The adapter writes Apothem's skills, plus its commands wrapped as skills, to `~/.agents/skills/`, the folder the Codex, DeepSeek Harness, GitHub Copilot, Grok Build, Muse Code, Windsurf and Zed installs also write with the same bytes, so a machine with several of those installs holds one copy Cline reads, not two.
  The skills page lists `~/.cline/skills/` and not `~/.agents/skills/`; the config page names the cross-tool folder, and `resolveSkillsConfigSearchPaths` in the CLI source (`paths.ts` above, read 2026-12-21) searches `<CLINE_DIR>/skills` and then `~/.agents/skills`.
  TODO(clarify): the vendor docs do not say how Cline treats a `SKILL.md` frontmatter key it does not list. The shared emission sets `user-invocable`, `disable-model-invocation`, `allowed-tools`, `argument-hint`, and a `metadata` map.
- Commands and workflows (read 2026-12-21, <https://docs.cline.bot/core-workflows/using-commands.md>): the commands page documents built-in slash commands and skills started with `/`; it does not document a workflow file format. The config page names `workflows/` folders without a format. The adapter wraps Apothem's commands as skills (`custom_command_support: "skills"`).
- Built-in names (read 2026-12-21): `/newtask`, `/smol` (alias `/compact`), `/newrule`, `/deep-planning` and `/reportbug` (the commands page), and `/settings`, `/model`, `/account`, `/mcp`, `/compact`, `/undo`, `/clear`, `/history`, `/help` and `/quit` (<https://docs.cline.bot/usage/tui.md>). They are listed under `cline` in `src/apothem/lib/harness_builtin_names.py`; no Apothem command or skill uses one of them.
- Agents (read 2026-12-21): the config page names `~/.cline/agents/` and `.cline/agents/` as folders for agent definitions, and `cline config agents` opens them, but no page gives the file format. The subagents page (<https://docs.cline.bot/features/subagents.md>) says a subagent gets its instructions and task from the main agent through the `spawn_agent` tool; the agent-teams page (<https://docs.cline.bot/cli/agent-teams.md>) documents no definition file either. The adapter installs Apothem's agent definitions as reference files in `~/.config/apothem/agents/`, and the rules file tells Cline to pass a definition's body to a subagent as its instructions.
- Hooks (read 2026-12-21): the hooks page (<https://docs.cline.bot/customization/hooks.md>) and the hook samples page point to the SDK plugins page, which defines hooks as functions in a JavaScript or TypeScript plugin (`beforeRun`, `afterRun`, `beforeModel`, `afterModel`, `beforeTool`, `afterTool`, `onEvent`; <https://docs.cline.bot/sdk/plugins.md>). Plugins live in `~/.cline/plugins/` and `.cline/plugins/` (<https://docs.cline.bot/customization/plugins.md>). The config page lists `~/.cline/hooks/` and `.cline/hooks/`, the CLI has `cline hook` ("Handle a hook payload from stdin") and `--hooks-dir`, and the CLI overview mentions a `PreToolUse` hook, but no page documents the file format of a hooks folder. The adapter writes no hooks and installs no plugin.
- MCP (read 2026-12-21, <https://docs.cline.bot/mcp/mcp-overview.md>): the CLI reads `~/.cline/data/settings/cline_mcp_settings.json` (moved by `CLINE_MCP_SETTINGS_PATH`), with servers under `mcpServers`: `command`, `args`, `env`, `disabled`, `autoApprove` for a local server and `type`, `url`, `headers`, `disabled`, `autoApprove` for a remote one (`type: "streamableHttp"`). The file is operator-owned; the adapter recognizes it and authors no entries.
- Settings: `global-settings.json` is named on the config page without a key reference, so the adapter does not write it.

## Browser and Computer Use

- Capability: `computer_use` = browser **via-mcp**, desktop **via-mcp**.
  The backing dimension for `rules/tool-use-discipline.md` §4 (the most
  direct tool first; desktop control only where nothing else reaches).
- Browser and desktop, via MCP: the current built-in tool list has file, search, shell, web-fetch, edit, skill, question and submit tools and no browser or desktop tool; an MCP server in `cline_mcp_settings.json` can add one.
- Evidence: <https://docs.cline.bot/tools-reference/all-cline-tools.md> (living docs, no-immutable-source exception), read 2026-12-22.

## Vendor Sources

Read 2026-12-21.

- <https://docs.cline.bot/llms.txt> (site index)
- <https://docs.cline.bot/getting-started/config.md> (configuration folders, cross-tool locations, `CLINE_DIR`)
- <https://docs.cline.bot/getting-started/installing-cline.md> (`npm install -g cline`)
- <https://docs.cline.bot/usage/cli-overview.md> (CLI commands)
- <https://docs.cline.bot/cli/cli-reference.md> (`--config`, `cline config` targets, `cline hook`, `--hooks-dir`)
- <https://docs.cline.bot/usage/tui.md> (terminal UI slash commands)
- <https://docs.cline.bot/core-workflows/using-commands.md> (built-in slash commands)
- <https://docs.cline.bot/customization/cline-rules.md> (rule folders, `AGENTS.md`, `paths:` frontmatter)
- <https://docs.cline.bot/customization/skills.md> (skill folders and frontmatter)
- <https://docs.cline.bot/features/subagents.md> (`spawn_agent` subagents)
- <https://docs.cline.bot/cli/agent-teams.md> (agent teams; no definition file)
- <https://docs.cline.bot/customization/hooks.md> (points to SDK plugins)
- <https://docs.cline.bot/customization/plugins.md> (plugin folders)
- <https://docs.cline.bot/sdk/plugins.md> (plugin hook functions)
- <https://docs.cline.bot/mcp/mcp-overview.md> (`cline_mcp_settings.json`)
- <https://docs.cline.bot/tools-reference/all-cline-tools.md> (built-in tools)
- <https://github.com/cline/cline/releases> (releases; CLI `cli-v3.0.77` and extension v4.1.30 on 2026-12-16)
- <https://github.com/cline/cline/blob/9989d14323e87ca176c90916100e9437751b9129/sdk/packages/shared/src/storage/paths.ts> (corroborating source at commit `9989d14`: `CLINE_DIR`, the rule and skill search paths)
- <https://github.com/cline/cline/blob/9989d14323e87ca176c90916100e9437751b9129/sdk/packages/core/src/extensions/config/user-instruction-config-loader.ts> (corroborating source: which files of a rules folder are read)

## Web-Fetch / Browser-Retrieval Surface

- Capability: `web_fetch` = **partial**. The backing dimension for
  `rules/authoritative-referencing-access.md §2` step 1 ("a fetch or browser
  capability").
- Vendor-confirmed PARTIAL: Cline's built-in tools include `fetch_web_content`
  ("Fetch web content"); the list has no web-search tool, and its
  `search_codebase` tool searches the workspace only.
- Evidence: <https://docs.cline.bot/tools-reference/all-cline-tools.md> (living
  docs, no-immutable-source exception), read 2026-12-21.

## Discovery Targets

- Re-check: agents by 2027-06-21 — re-read the config, subagents and agent-teams pages for the file format of `.cline/agents/`; when one is documented, write Apothem's agents there and stop installing them as reference files.
- Re-check: hooks by 2027-06-21 — re-read the hooks page for the file format of `~/.cline/hooks/`; when one is documented, decide whether to register Apothem's hooks there.
- Discovery target: mcp_servers by 2028-03-15 — re-review whether Apothem should render the profile's MCP inventory into `cline_mcp_settings.json`. Decided 2026-12-21: not now. Apothem does not manage MCP servers; users keep their own MCP configuration, and the adapter authors no entries.

## Long Context and Compaction

- Status: profile-managed.
- Mechanism: Apothem keeps full-suite `/plan-execute` runs continuous by externalizing state to `.apothem/plans/`, compacting or restarting the harness session at phase boundaries as needed (Cline's `/smol` or `/compact`), and restoring via the Blind Bootstrap sequence.
- Vendor compaction: automatic. Cline summarizes the conversation as it nears the model's context limit and keeps working (<https://docs.cline.bot/features/auto-compact>, read 2026-12-25).
- Boundary: this pin does not claim a long-context size. It pins the adapter-local state handoff and compaction-restoration convention used by `rules/context-management.md`.
- Model, effort and planning controls: in `src/apothem/lib/harness_model_controls.py`. Evidence: <https://docs.cline.bot/features/plan-and-act.md>, <https://docs.cline.bot/cli/samples/model-orchestration.md> and <https://docs.cline.bot/features/subagents.md>, read 2026-12-26.

## Large-Codebase Practice Projection

- Layered context: declared in `capabilities.yml` under `layered_context_surface`; Cline reads global rules, workspace rules and `AGENTS.md`, with workspace rules winning a conflict. The adapter writes only the global rules file.
- LSP navigation and hook learning: the [shared state](../README.md#what-every-pin-shares).

## Plugin-alone Persistence

Apothem ships no Cline plugin. Every artifact requires the full
`apothem install --harness cline` engine run.

| Artifact class | Persists standalone? | Mechanism / limit |
|---|---|---|
| Rules (`~/.cline/rules/apothem-rules.md`) | No — requires `apothem install` | The rules file, with the profile in its managed block, is written only by the engine. |
| Skills and commands | No — requires `apothem install` | The engine writes Apothem's skills and wrapped commands to `~/.agents/skills/`, one copy shared with every other tool that reads it. |
| Agents | No — requires `apothem install` | Reference files in `~/.config/apothem/agents/`; Cline documents no agent definition format. |
| Hooks / MCP / Settings | No — operator-owned | Hooks are plugin code; `cline_mcp_settings.json` and `global-settings.json` are operator-owned and the adapter authors no entries. |
