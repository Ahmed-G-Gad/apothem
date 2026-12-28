# Hermes Standard Convention Pin

## Snapshot

- Snapshot date: 2026-12-27
- Snapshot note (2026-12-27): Hermes Agent v1.1.1 was run offline on an installed home (`skills list`, `config check`, `plugins validate`), and the skills, configuration and catalog pages were read again. Hermes does not read `disable-model-invocation`: its system prompt lists every enabled skill (`agent/prompt_builder.py` at the v1.1.1 tag), so the emission starts the description of a manual-only skill with "Only when the user asks for it:", inside the 60 characters shown. Hermes can edit a skill in an external folder; `skills.write_approval` makes it ask.
- Snapshot note (instructions for every session, 2026-12-25): the command-line, configuration, personality and context-files pages and the source at the v1.0.8 tag were read for a file or setting Hermes loads in every session; see Session Instructions.
- Snapshot note (configuration page, 2026-12-25): the live configuration page was read in full, every section, through its source on the `main` branch of the vendor repository; a line-by-line comparison found that text on the live page. It agrees with what the adapter writes, which sets none of the behaviour keys listed under Long Context and Compaction. Two facts were new here. The web tools work without a search-provider key (see Web fetch below), so `capabilities.yml` `web_fetch` is now `yes`. The skill list shows the model only the first characters of each description (see Skill list below).
- Snapshot note: re-read on 2026-12-22 for release v1.0.8 on the live docs at `hermesagent.com/docs`, whose source is `apps/docs/content/en/` in `github.com/NousResearch/hermes-agent`; the docs moved to that host from `hermes-agent.nousresearch.com`. Every claim below still holds. A skill whose name matches a built-in slash command gets no `/<name>` of its own, `quick_commands` take only the `exec` and `alias` types, and the `web` toolset (`web_search` and `web_extract`) and the `browser` toolset are pinned for the web-fetch cell. A remote MCP server that speaks SSE needs `transport: sse`; Hermes reads no `type` key. On 2026-11-28 the skills page settled the two open questions on name clashes and frontmatter keys, and `hermes import-agent claude-code` was found to come from the `agent-importers` plugin. Skills and context files were re-checked against the live Hermes docs on 2026-10-24; the rest was refreshed against the Hermes docs at commit `1c56fed0480e67ffd56675d10862e607fb61a55b` of `github.com/NousResearch/hermes-agent` (configuration, MCP, skills, hooks, context files, slash commands). Corrections: MCP servers live in the top-level `mcp_servers` map of `~/.hermes/config.yaml`, not an `auxiliary.mcp` block; `skills.external_dirs` is a documented key for extra skill directories, which the adapter now points at its support skills directory; and `skills.config` stores per-skill settings rather than a package list. Previous 2026-10-03 at that commit.
- Adapter source: `src/apothem/harnesses/hermes/`
- Evidence level: the live docs site and the source at the v1.0.8 tag, re-read
  on 2026-12-22;
  the earlier copies pinned at commit
  `1c56fed0480e67ffd56675d10862e607fb61a55b` are kept below as history. Hermes is a multi-platform
  messaging gateway. No vendor-native UI claim is made here.
  - Home folder: `$HERMES_HOME`, else `~/.hermes`, on native Windows
    `%LOCALAPPDATA%\hermes` (environment-variables page and
    `hermes_constants.py` at v1.0.8, read 2026-12-22). `get_process_hermes_home`
    drops surrounding blanks, takes a blank value as unset, and expands variable
    references and a leading `~`; a blank `LOCALAPPDATA` gives
    `<home>/AppData/Local`. `src/apothem/lib/hermes_home.py` does the same, and
    the presence probe spells the Windows folder `%LOCALAPPDATA%/hermes`. The
    code also appends `HERMES_DATA_DIR_SUFFIX` to the default for test and
    channel builds; the adapter does not follow it. Below, `~/.hermes` stands for
    this folder.
  - Earlier installs: on native Windows with `HERMES_HOME` unset, Hermes never
    reads `~/.hermes`, so an install or update there removes an Apothem install
    the ledger records in it. The variable may be set only where Hermes starts,
    so the install stays, with a warning, when the folder holds anything the
    ledger does not name. A home Hermes uses does: the configuration page lists
    `.env`, `auth.json`, `SOUL.md`, `memories/`, `skills/`, `cron/`, `sessions/`
    and `logs/` beside `config.yaml`, and names `state.db` (read 2026-12-23). With the variable set, or on another platform, the
    folder can be a home the operator chose, and it stays.
  - Config: `~/.hermes/config.yaml`.
  - MCP: the top-level `mcp_servers` map. Each entry is a stdio server
    (`command`, `args`, `env`) or a remote server (`url`, with optional
    `auth: oauth`). Hermes uses Streamable HTTP for a `url` unless the entry
    has `transport: sse`, so the adapter writes that key for an SSE server and
    only `url` for the others, with `headers` in both. `hermes import-agent claude-code` maps Claude Code's
    `mcpServers` onto it (that command comes from the `agent-importers` plugin).
  - Skills: `~/.hermes/skills/` is the primary directory. The documented
    precedence is project skills, then local (`~/.hermes/skills/`), then
    `skills.create_dir`, then `skills.external_dirs` (opt-in extra
    directories under the `skills` section of `config.yaml`; the vendor example
    lists `~/.agents/skills`, an absolute path and `${SKILLS_REPO}/skills`).
    Project skills load from `<project-root>/.hermes/skills/` and
    `<project-root>/.agents/skills/`, and Hermes does not auto-load them from
    arbitrary cloned repos (`hermes skills trust` opts a repository in). `~/.agents/skills` is not a default location; it is
    only the vendor's example of an `external_dirs` entry. Every installed skill
    is available as a slash command, and per-skill settings live under
    `skills.config`.
  - Adapter skill wiring: the adapter appends `~/.hermes/.apothem/support/skills`
    (for any other home folder, its absolute path)
    to `skills.external_dirs` and owns only that entry. The operator's own
    `external_dirs` entries stay first and survive an uninstall, and the adapter
    writes into none of the earlier locations in the precedence order, so
    install, update and uninstall never replace a skill the operator keeps in
    any of them. `apothem verify` requires the entry.
  - Skill slash commands (slash-commands reference, re-read 2026-12-22): a
    skill whose name matches a built-in command or one of its aliases gets no
    `/<name>` of its own; the built-in wins and the skill stays loadable as
    `/skill <name>`. `/plan` and `/goal` are built-ins, so the install writes
    neither `plan` nor `goal`. No other Apothem name matches a built-in or
    alias.
  - Context files: Hermes loads one kind of project context per session, the
    first kind with a non-empty file, in the order `.hermes.md` or `HERMES.md`
    (the nearest, from the working directory up to the git root), the
    `AGENTS.md` chain (from the git root down to the working directory, in each
    directory the first non-empty of `AGENTS.override.md`, `AGENTS.md` and
    `agents.md`), `CLAUDE.md` or `claude.md`, then `.cursorrules` with every
    `.cursor/rules/*.mdc` (those two kinds from the working directory only). An
    empty `.hermes.md` still ends the search for its kind, so it hides a
    `HERMES.md` beside it. The adapter writes none of these files. The Grok Build
    install writes `<project>/.cursor/rules/apothem-rules.mdc`, so the registry
    lists Hermes as a reader of that file, only when the project has no
    `.hermes.md`, `HERMES.md`, `AGENTS.override.md`, `AGENTS.md` or `CLAUDE.md`.
    The registry also gives Hermes's load of `<project>/AGENTS.md`, where the
    Kimi Code install writes its block, a condition: only when the project has
    no `.hermes.md` or `HERMES.md` and no `AGENTS.override.md` beside it. Both
    conditions describe a session started in the project. A session started in
    a parent folder can still load `<project>/AGENTS.md`, or a non-empty
    `AGENTS.override.md` beside it, as a subdirectory hint the first time a tool
    call touches the project, whatever `.hermes.md` the project has: the hint
    files are `AGENTS.override.md`, `AGENTS.md`, `agents.md`, `CLAUDE.md`,
    `claude.md` and `.cursorrules`, with no `.hermes.md`. Hints are off when the
    session starts in a home folder (`~`, `/home`, `/root` or `/workspace`, a
    folder directly under `/home`, `/root` or `/workspace`, or a path with a
    `.home`, `host-home` or `host_home` part), and a project below a pruned
    folder name such as
    `node_modules` or `vendor` gets none (`agent/subdirectory_hints.py`, with
    the pruned names from `SEARCH_PRUNE_DIR_NAMES` in `agent/search_policy.py`;
    both re-read at v1.0.8 on 2026-12-22).
  - Resolved 2026-11-03: the context-files page lists `AGENTS.override.md` in
    its "Priority system" section but leaves it out of its "At startup" scan
    step. `agent/prompt_builder.py` settles it (re-read at v1.0.8 on 2026-12-22, unchanged): in each directory of
    the `AGENTS.md` chain, from the git root down to the working directory,
    `_agents_md_candidates` takes the first non-empty `AGENTS.override.md`,
    `AGENTS.md` or `agents.md`, and `build_context_files_prompt` loads only the
    first kind of project context that has a non-empty file.
  - Name clashes (skills page, re-read 2026-12-22): when two sources hold a
    skill of the same name, the higher-precedence directory wins everywhere and
    the hidden copy is logged as shadowed, which matches the adapter's "earlier
    wins" reading; two skills of one name in the same directory make the bare
    name fail as ambiguous.
  - Frontmatter (skills page, re-read 2026-12-22): Hermes reads `name`,
    `description`, `version`, `author`, `platforms`,
    `required_environment_variables` and `metadata.hermes.*` (`tags`,
    `category`, `fallback_for_toolsets`, `requires_toolsets`,
    `fallback_for_tools`, `requires_tools`, `config`). `capabilities.yml`
    `conversion_losses` maps `name`, `description` and `version` to those keys
    and lists the others Apothem emits as `ignored`.
  - Sub-agent dispatch: the `delegation` block, bounded by
    `max_concurrent_children` and `max_spawn_depth`.
  - Commands: `quick_commands` (each of type `exec`, a shell command run with
    no model call, or `alias`, a rewrite to another slash command) plus skill
    slash commands.
  - Memory: `~/.hermes/memories/` (`MEMORY.md`, `USER.md`).
  - Hooks and plugins: gateway hooks at `~/.hermes/hooks/<name>/` (a
    `HOOK.yaml` with a non-empty `events` list plus `handler.py`; events such as
    `gateway:startup`, `session:start`, `agent:step` and `command:*`), plugins
    at `~/.hermes/plugins/<name>/` (`plugin.yaml` plus Python; plugin hooks such
    as `pre_tool_call` and `post_tool_call`; the gateway does not load
    project-local `./.hermes/plugins/`), and shell hooks under the `hooks:` key
    of `config.yaml`. Apothem authors none of them.
  - Web fetch (configuration and web-search pages, read 2026-12-25): the `web`
    toolset offers `web_search` and `web_extract` (page content as markdown or
    text, PDF URLs too, up to 5 URLs a call). With no backend chosen and no key
    set, both use the free tiers of Exa, Parallel, Firecrawl and Keenable in
    turn; `web.keyless_fallback` (default `true`) turns that off. The tools
    reference still lists a provider key for both, without saying it is
    optional; the two pages that describe the setting are followed here. The
    `browser` toolset's `browser_exec` drives a launched, cloud or attached
    browser without such a key. `capabilities.yml` reads this as
    `web_fetch: "yes"`.
  - Skill list (configuration page, "Skill index description width", read
    2026-12-25): the system prompt lists each skill with the first 60 characters
    of its description. `skills.index_desc_limit` sets 60 to 1024. Apothem's
    descriptions run to 250 characters, so by default Hermes shows part of
    them. The adapter leaves the key to the user, since a longer row costs
    tokens in every session.

## Session Instructions

Read 2026-12-25 on the live docs and, where marked "source", at the v1.0.8 tag.

- `skills.auto_load` in `config.yaml` is a list of skill names. Hermes loads
  each one whole "at the start of every new session", in "CLI, TUI, gateway,
  cron and API sessions alike" (command-line page, "Persistent auto-load via
  config"; configuration page, "Auto-loading skills every session"). The list is
  read once, when a session's system prompt is first built. A missing or
  disabled skill logs a warning and is skipped. The key is also in the source at
  v1.0.0 and at commit `1c56fed0480e67ffd56675d10862e607fb61a55b`.
- Not loaded: with `--ignore-rules` or `HERMES_IGNORE_RULES=1` (same page); in
  an agent that skips context files, such as a delegated child, and in one
  without a skills tool (source `agent/system_prompt.py`, `_auto_load_parts`).
- The names resolve through every skill directory, `skills.external_dirs`
  included, and Hermes tells the model the skill's absolute directory, so
  relative paths in the skill resolve (source `agent/skill_commands.py`,
  `build_auto_load_prompt` and `_build_skill_message`). No size limit on an
  auto-loaded skill was found there; its text is about 5,000 characters.
- Other candidates: `$HERMES_HOME/SOUL.md` is the agent's identity, seeded by
  Hermes and written by the user, and a sub-agent does not get it either
  (personality page); `agent.system_prompt` is "reserved for a manual system
  prompt you write yourself" (same page); `AGENTS.md` and the other project
  files belong to a project; a plugin runs code. The adapter writes none of
  them.
- Adapter: ships the skill `apothem-disciplines` (source
  `templates/skills/`, the shared disciplines section) in its support skills
  directory and appends the name to `skills.auto_load`. It owns only that
  entry. In a `config.yaml` with comments that lacks only this entry, it writes
  nothing there and warns. `apothem verify` requires the entry. That a running
  Hermes loads the skill was read in the source, not run.

## Browser and Computer Use

- Capability: `computer_use` = browser **built-in**, desktop **built-in**.
  The backing dimension for `rules/tool-use-discipline.md` §4 (the most
  direct tool first; desktop control only where nothing else reaches).
- Browser, built-in: the browser toolset's `browser_exec` tool navigates, reads, clicks, types and screenshots, by default in a packaged headless Chromium; it is offered only with the terminal toolset.
- Desktop, built-in: the `computer_use` toolset clicks, types, scrolls and drags on macOS, Windows and Linux, turned on with `hermes tools` or in `~/.hermes/config.yaml`.
- Evidence: <https://hermesagent.com/docs/user-guide/features/browser> and <https://hermesagent.com/docs/user-guide/features/computer-use> (living docs, no-immutable-source exception), read 2026-12-22.

## Vendor Sources

Re-read 2026-12-22 from the live docs site (versionless, no commit SHA — no-immutable-source exception).

- <https://hermesagent.com/docs/user-guide/features/skills> (skill directories, the precedence order and `skills.external_dirs`)
- <https://hermesagent.com/docs/user-guide/features/context-files> (project context-file priority; re-read 2026-12-25)
- <https://hermesagent.com/docs/user-guide/cli> (`skills.auto_load`, `--ignore-rules`; read 2026-12-25)
- <https://hermesagent.com/docs/user-guide/features/personality> (`SOUL.md`, `agent.system_prompt`; read 2026-12-25)
- <https://hermesagent.com/docs/reference/environment-variables> (`HERMES_HOME` and the default home per platform)
- <https://hermesagent.com/docs/user-guide/configuration> (`config.yaml`, `delegation`, `quick_commands`, `auxiliary.mcp`, `~/.hermes/memories/`; read in full 2026-12-25)
- <https://hermesagent.com/docs/user-guide/features/web-search> (the web tools without a key; read 2026-12-25)
- <https://hermesagent.com/docs/user-guide/features/mcp> (`mcp_servers`)
- <https://hermesagent.com/docs/reference/mcp-config-reference> (the keys of a server entry, `transport: sse` among them)
- <https://hermesagent.com/docs/user-guide/features/hooks> (hooks and plugins)
- <https://hermesagent.com/docs/user-guide/features/plugins> (`~/.hermes/plugins/<name>/`)
- <https://hermesagent.com/docs/user-guide/features/delegation> (`max_concurrent_children`, `max_spawn_depth`)
- <https://hermesagent.com/docs/reference/slash-commands> (slash commands, skill commands, the built-in `/plan` and `/goal`)
- <https://hermesagent.com/docs/reference/tools-reference> (the `web` and `browser` toolsets)

Re-read 2026-12-22 from the vendor repo at the v1.0.8 tag.

- <https://raw.githubusercontent.com/NousResearch/hermes-agent/v1.0.8/hermes_constants.py> (how the home folder is resolved)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/v1.0.8/agent/prompt_builder.py> (the order of the project context kinds and the `AGENTS.md` chain)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/v1.0.8/agent/system_prompt.py> and <https://raw.githubusercontent.com/NousResearch/hermes-agent/v1.0.8/agent/skill_commands.py> (how `skills.auto_load` is loaded; read 2026-12-25)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/v1.0.8/agent/subdirectory_hints.py> (the files a session loads from folders below its working directory)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/v1.0.8/agent/search_policy.py> (`SEARCH_PRUNE_DIR_NAMES`)
- <https://github.com/NousResearch/hermes-agent/releases> (Hermes Agent releases, tagged `v` and the version; latest stable v1.0.8, published 2026-12-20 UTC (release notes dated 2026-12-19); live page)

Retrieved 2026-10-03 unless marked, at commit `1c56fed0480e67ffd56675d10862e607fb61a55b`.

- <https://raw.githubusercontent.com/NousResearch/hermes-agent/1c56fed0480e67ffd56675d10862e607fb61a55b/website/docs/user-guide/configuration.md> (`config.yaml`, `delegation`, `quick_commands`; superseded by the 2026-12-22 re-read above)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/1c56fed0480e67ffd56675d10862e607fb61a55b/website/docs/user-guide/features/mcp.md> (`mcp_servers`; superseded by the 2026-12-22 re-read above)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/1c56fed0480e67ffd56675d10862e607fb61a55b/website/docs/reference/slash-commands.md> (slash commands; superseded by the 2026-12-22 re-read above)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/1c56fed0480e67ffd56675d10862e607fb61a55b/website/docs/user-guide/features/skills.md> (skill directories, `skills.config`; retrieved 2026-10-02; superseded by the live skills page above)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/1c56fed0480e67ffd56675d10862e607fb61a55b/website/docs/user-guide/features/hooks.md> (hooks and plugins; retrieved 2026-10-02; superseded by the 2026-12-22 re-read above)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/1c56fed0480e67ffd56675d10862e607fb61a55b/website/docs/user-guide/features/context-files.md> (context-file priority; retrieved 2026-11-02; superseded by the live context-files page above)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/1c56fed0480e67ffd56675d10862e607fb61a55b/agent/prompt_builder.py> (the order of the project context kinds and the `AGENTS.md` chain; retrieved 2026-11-03; superseded by the 2026-12-22 re-read above)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/1c56fed0480e67ffd56675d10862e607fb61a55b/agent/subdirectory_hints.py> (the files a session loads from folders below its working directory; retrieved 2026-11-03; superseded by the 2026-12-22 re-read above)

## Discovery Targets

- None. No capability cell for this harness is discovery-pending.

## MCP correction (2026-10-02)

- Hermes reads MCP servers from the top-level `mcp_servers` map in
  `~/.hermes/config.yaml` (`mcp_servers: <name>: command / args / env` for a
  local server, `url` / `headers` for a remote one), per
  <https://hermesagent.com/docs/user-guide/features/mcp>
  (the "Add an MCP server" example).
- `auxiliary.mcp` is a different setting: the auxiliary model slot Hermes uses
  for MCP tool dispatch (`provider` / `model` / `base_url` / `api_key` /
  `timeout`), per
  <https://hermesagent.com/docs/user-guide/configuration>
  and the same file at the pinned commit
  <https://raw.githubusercontent.com/NousResearch/hermes-agent/355af2c20f495b97c22c9aeb4c227fb0ca010da7/website/docs/user-guide/configuration.md>.
  The earlier pin read that block as the MCP server list.
- The adapter therefore renders the profile's servers under `mcp_servers`. An
  update over an install from an earlier release removes the server map that
  release wrote under `auxiliary.mcp` (only while it still holds exactly that
  value), and so does an uninstall over such an install with no update since.
  Uninstall otherwise removes only the server entries the install ledger
  records as Apothem's, so the operator's own `auxiliary` routing and
  `mcp_servers` entries survive.

## Long Context and Compaction

- Status: profile-managed, as [the harness contract](../README.md#what-every-pin-shares) describes.
- Vendor compaction: automatic, at `compression.threshold` (default 0.50) of the context limit. `compression.threshold_tokens` (unset) can cap it in tokens and `compression.idle_compact_after_seconds` (0, off) can start it after idle time.
- Parallel work: `delegation.max_concurrent_children` (default 10) and `delegation.max_spawn_depth` (default 1).
- Model, effort and planning controls: in `src/apothem/lib/harness_model_controls.py`. Evidence: <https://hermesagent.com/docs/user-guide/configuration>, <https://hermesagent.com/docs/user-guide/features/delegation> and <https://hermesagent.com/docs/reference/slash-commands>, read 2026-12-26.
- Adapter boundary: the install sets none of these keys, nor `approvals.mode` (default `smart`) or the memory and skill `write_approval` switches (default `false`).
- Evidence: <https://hermesagent.com/docs/user-guide/configuration>, read 2026-12-25.

## Large-Codebase Practice Projection

- Layered context, LSP navigation and hook learning: the [shared state](../README.md#what-every-pin-shares).

## Plugin-alone Persistence

Hermes is a multi-platform messaging gateway with **no vendor plugin or
extension install surface** that Apothem ships. The adapter materializes
`~/.hermes/config.yaml` (MCP under the top-level `mcp_servers` map, the skills
directory under `skills.external_dirs`, the disciplines skill under `skills.auto_load`) via its materializer and keeps non-native cohorts under the Apothem support subtree
(`~/.hermes/.apothem/support/`). There is no standalone-installable bundle; every artifact
requires the full `apothem install --harness hermes` engine run.

| Artifact class | Persists standalone? | Mechanism / limit |
|---|---|---|
| Config / MCP | No — requires `apothem install` | `~/.hermes/config.yaml` is materializer-rendered by the engine; nothing persists before that run. |
| Commands / Skills / Agents / Rules | No — requires `apothem install` | These land under `~/.hermes/.apothem/support/` (support subtree) via the engine; the support skills directory is listed under `skills.external_dirs`, while Hermes's own skill directories and `skills.config` settings are operator-owned and the adapter authors neither. |
| Hooks / Settings | No — adapter scope | Hermes documents hooks (`~/.hermes/hooks/`) and plugins (`~/.hermes/plugins/`); Apothem authors neither beyond the config materializer. |

Apothem ships no Hermes plugin, so the CLI install is the sole persistence
path.
