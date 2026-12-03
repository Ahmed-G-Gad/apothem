<!-- SPDX-License-Identifier: MIT -->

# Hermes Standard Convention Pin

## Snapshot

- Snapshot date: 2026-11-28
- Snapshot note: every surface re-read on 2026-11-28 (latest release v0.23.5, 2026-11-27): the live skills and context-files pages, and on the vendor repo's `main` branch the configuration, MCP, hooks, plugins, delegation, slash-commands and tools-reference docs plus `agent/prompt_builder.py`, `agent/subdirectory_hints.py` and `agent/search_policy.py`. Every claim below still holds. New since the last read: a skill whose name matches a built-in slash command gets no `/<name>` of its own (the built-in `/plan` now hides the `/plan` of a skill named `plan`, which stays reachable as `/skill plan`), `quick_commands` take only the `exec` and `alias` types, and the `web` toolset (`web_search` and `web_extract`, both needing a search-provider key) and the `browser` toolset are now pinned for the web-fetch cell. Earlier on 2026-11-28 the skills page settled the two open questions on name clashes and frontmatter keys, and `hermes import-agent claude-code` was found to come from the `agent-importers` plugin. Skills and context files were re-checked against the live Hermes docs on 2026-10-24; the rest was refreshed against the Hermes docs at commit `1c56fed0480e67ffd56675d10862e607fb61a55b` of `github.com/NousResearch/hermes-agent` (configuration, MCP, skills, hooks, context files, slash commands). Corrections: MCP servers live in the top-level `mcp_servers` map of `~/.hermes/config.yaml`, not an `auxiliary.mcp` block; `skills.external_dirs` is a documented key for extra skill directories, which the adapter now points at its support skills directory; and `skills.config` stores per-skill settings rather than a package list. Previous 2026-10-03 at that commit.
- Adapter source: `src/apothem/harnesses/hermes/`
- Evidence level: the live docs site and the vendor repo's `main` branch,
  every page and source file re-read on 2026-11-28 (no commit SHA recorded);
  the earlier copies pinned at commit
  `1c56fed0480e67ffd56675d10862e607fb61a55b` are kept below as history. Hermes is a multi-platform
  messaging gateway. No vendor-native UI claim is made here.
  - Config: `~/.hermes/config.yaml`.
  - MCP: the top-level `mcp_servers` map. Each entry is a stdio server
    (`command`, `args`, `env`) or a remote server (`url`, with optional
    `auth: oauth`); `hermes import-agent claude-code` maps Claude Code's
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
    to `skills.external_dirs` and owns only that entry. The operator's own
    `external_dirs` entries stay first and survive an uninstall, and the adapter
    writes into none of the earlier locations in the precedence order, so
    install, update and uninstall never replace a skill the operator keeps in
    any of them. `apothem verify` requires the entry.
  - Skill slash commands (slash-commands reference, re-read 2026-11-28): a
    skill whose name matches a built-in command or one of its aliases gets no
    `/<name>` of its own; the built-in wins and the skill stays loadable as
    `/skill <name>`. `/plan` is now a built-in (it writes a plan to
    `.hermes/plans/`), so Apothem's `plan` skill is reached as `/skill plan` in
    Hermes. No other Apothem command or skill name matches a built-in or alias.
  - Context files: Hermes loads one kind of project context per session, the
    first kind with a non-empty file, in the order `.hermes.md` or `HERMES.md`
    (the nearest, from the working directory up to the git root), the
    `AGENTS.md` chain (from the git root down to the working directory, in each
    directory the first non-empty of `AGENTS.override.md`, `AGENTS.md` and
    `agents.md`), `CLAUDE.md` or `claude.md`, then `.cursorrules` with every
    `.cursor/rules/*.mdc` (those two kinds from the working directory only). An
    empty `.hermes.md` still ends the search for its kind, so it hides a
    `HERMES.md` beside it. The adapter writes none of these files. The Cursor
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
    both re-read on `main` 2026-11-28).
  - Resolved 2026-11-03: the context-files page lists `AGENTS.override.md` in
    its "Priority system" section but leaves it out of its "At startup" scan
    step. `agent/prompt_builder.py` settles it (re-read on `main` 2026-11-28, unchanged): in each directory of
    the `AGENTS.md` chain, from the git root down to the working directory,
    `_agents_md_candidates` takes the first non-empty `AGENTS.override.md`,
    `AGENTS.md` or `agents.md`, and `build_context_files_prompt` loads only the
    first kind of project context that has a non-empty file.
  - Name clashes (skills page, re-read 2026-11-28): when two sources hold a
    skill of the same name, the higher-precedence directory wins everywhere and
    the hidden copy is logged as shadowed, which matches the adapter's "earlier
    wins" reading; two skills of one name in the same directory make the bare
    name fail as ambiguous.
  - Frontmatter (skills page, re-read 2026-11-28): Hermes reads `name`,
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
  - Web fetch (tools reference, re-read 2026-11-28): the `web` toolset offers
    `web_search` and `web_extract` (page content as markdown or text, PDF URLs
    too, up to 5 URLs a call), both needing one of `EXA_API_KEY`,
    `PARALLEL_API_KEY`, `FIRECRAWL_API_KEY`, `TAVILY_API_KEY`,
    `PERPLEXITY_API_KEY` or `KEENABLE_API_KEY`; the `browser` toolset's
    `browser_exec` drives a launched, cloud or attached browser without such a
    key. `capabilities.yml` reads this as `web_fetch: "partial"`.

## Vendor Sources

Re-read 2026-11-28 from the live docs site (versionless, no commit SHA — no-immutable-source exception).

- <https://hermes-agent.nousresearch.com/docs/user-guide/features/skills> (skill directories, the precedence order and `skills.external_dirs`)
- <https://hermes-agent.nousresearch.com/docs/user-guide/features/context-files> (project context-file priority)

Re-read 2026-11-28 from the vendor repo's `main` branch (no commit SHA recorded; these supersede the commit-pinned copies of the same pages below).

- <https://raw.githubusercontent.com/NousResearch/hermes-agent/main/website/docs/user-guide/configuration.md> (`config.yaml`, `delegation`, `quick_commands`, `auxiliary.mcp`, `~/.hermes/memories/`)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/main/website/docs/user-guide/features/mcp.md> (`mcp_servers`)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/main/website/docs/user-guide/features/hooks.md> (hooks and plugins)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/main/website/docs/user-guide/features/plugins.md> (`~/.hermes/plugins/<name>/`)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/main/website/docs/user-guide/features/delegation.md> (`max_concurrent_children`, `max_spawn_depth`)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/main/website/docs/reference/slash-commands.md> (slash commands, skill commands, the built-in `/plan`)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/main/website/docs/reference/tools-reference.md> (the `web` and `browser` toolsets)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/main/agent/prompt_builder.py> (the order of the project context kinds and the `AGENTS.md` chain)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/main/agent/subdirectory_hints.py> (the files a session loads from folders below its working directory)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/main/agent/search_policy.py> (`SEARCH_PRUNE_DIR_NAMES`)
- <https://github.com/NousResearch/hermes-agent/releases> (Hermes Agent releases, tagged `v` and the version; latest stable v0.23.5, 2026-11-27, with daily canary builds; live page)

Retrieved 2026-10-03 unless marked, at commit `1c56fed0480e67ffd56675d10862e607fb61a55b`.

- <https://raw.githubusercontent.com/NousResearch/hermes-agent/1c56fed0480e67ffd56675d10862e607fb61a55b/website/docs/user-guide/configuration.md> (`config.yaml`, `delegation`, `quick_commands`; superseded by the 2026-11-28 re-read above)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/1c56fed0480e67ffd56675d10862e607fb61a55b/website/docs/user-guide/features/mcp.md> (`mcp_servers`; superseded by the 2026-11-28 re-read above)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/1c56fed0480e67ffd56675d10862e607fb61a55b/website/docs/reference/slash-commands.md> (slash commands; superseded by the 2026-11-28 re-read above)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/1c56fed0480e67ffd56675d10862e607fb61a55b/website/docs/user-guide/features/skills.md> (skill directories, `skills.config`; retrieved 2026-10-02; superseded by the live skills page above)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/1c56fed0480e67ffd56675d10862e607fb61a55b/website/docs/user-guide/features/hooks.md> (hooks and plugins; retrieved 2026-10-02; superseded by the 2026-11-28 re-read above)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/1c56fed0480e67ffd56675d10862e607fb61a55b/website/docs/user-guide/features/context-files.md> (context-file priority; retrieved 2026-11-02; superseded by the live context-files page above)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/1c56fed0480e67ffd56675d10862e607fb61a55b/agent/prompt_builder.py> (the order of the project context kinds and the `AGENTS.md` chain; retrieved 2026-11-03; superseded by the 2026-11-28 re-read above)
- <https://raw.githubusercontent.com/NousResearch/hermes-agent/1c56fed0480e67ffd56675d10862e607fb61a55b/agent/subdirectory_hints.py> (the files a session loads from folders below its working directory; retrieved 2026-11-03; superseded by the 2026-11-28 re-read above)

## Discovery Targets

- None. No capability cell for this harness is discovery-pending.

## MCP correction (2026-10-02)

- Hermes reads MCP servers from the top-level `mcp_servers` map in
  `~/.hermes/config.yaml` (`mcp_servers: <name>: command / args / env` for a
  local server, `url` / `headers` for a remote one), per
  <https://raw.githubusercontent.com/NousResearch/hermes-agent/main/website/docs/user-guide/features/mcp.md>
  (the "Add an MCP server" example).
- `auxiliary.mcp` is a different setting: the auxiliary model slot Hermes uses
  for MCP tool dispatch (`provider` / `model` / `base_url` / `api_key` /
  `timeout`), per
  <https://raw.githubusercontent.com/NousResearch/hermes-agent/main/website/docs/user-guide/configuration.md>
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

## Recommended Postfix Rendering

- Status: supported as plain text.
- Mechanism: Apothem emits the literal ` (Recommended)` suffix in the option label. Hermes adapter output preserves that suffix when prompt text is materialized.
- Boundary: this pin does not claim a harness-native recommended-option widget. It only pins the text-rendered convention used by `rules/interactive-questions.md`.

## Long Context and Compaction

- Status: profile-managed.
- Mechanism: Apothem keeps full-suite `/plan-execute` runs continuous by externalizing state to `.apothem/plans/`, compacting or restarting the harness session at phase boundaries as needed, and restoring via the Blind Bootstrap sequence.
- Boundary: this pin does not claim vendor-native autocompaction or a long-context size. It pins the adapter-local state handoff and compaction-restoration convention used by `rules/context-management.md`.

## Large-Codebase Practice Projection

- Layered context: declared in `capabilities.yml` under `layered_context_surface`; no vendor-native hierarchy is claimed beyond the adapter's documented file/template surface.
- LSP symbol navigation: `tracked-gap` until a vendor-ratified plugin or tool surface is pinned.
- Hook learning capture: routed through the `persistent-conventions-vigilance` artifact-evolution cycle; pass-class hooks stay silent and recurring findings become rule, skill, hook, or documentation updates.

## Plugin-alone Persistence

Hermes is a multi-platform messaging gateway with **no vendor plugin or
extension install surface** that Apothem ships. The adapter materializes
`~/.hermes/config.yaml` (MCP under the top-level `mcp_servers` map, the skills
directory under `skills.external_dirs`) via its materializer and keeps non-native cohorts under the Apothem support subtree
(`~/.hermes/.apothem/support/`). There is no standalone-installable bundle; every artifact
requires the full `apothem install --harness hermes` engine run.

| Artifact class | Persists standalone? | Mechanism / limit |
|---|---|---|
| Config / MCP | No — requires `apothem install` | `~/.hermes/config.yaml` is materializer-rendered by the engine; nothing persists before that run. |
| Commands / Skills / Agents / Rules | No — requires `apothem install` | These land under `~/.hermes/.apothem/support/` (support subtree) via the engine; the support skills directory is listed under `skills.external_dirs`, while Hermes's own skill directories and `skills.config` settings are operator-owned and the adapter authors neither. |
| Hooks / Settings | No — adapter scope | Hermes documents hooks (`~/.hermes/hooks/`) and plugins (`~/.hermes/plugins/`); Apothem authors neither beyond the config materializer. |

Apothem ships no Hermes plugin, so the engine install is the sole persistence
path.
