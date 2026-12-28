# Claude Code Standard Convention Pin

## Snapshot

- Snapshot date: 2026-12-22
- Snapshot note (2026-12-22): the releases from 2.1.318 to 2.1.354 (npm `latest`, published 2026-12-21) were searched by keyword for changes to the surfaces below, not read in full. The commands page and the parts of the memory, hooks and plugin manifest pages cited below were re-read; every other page keeps its 2026-11-28 reading. Changes found: `CLAUDE_CONFIG_DIR` moves the user instructions (see Rule loading below), the plugin manifest reference has a new address, and the hooks page lists `fork` as a `SessionStart` source.
- Snapshot note (2026-11-28): refreshed against the Claude Code docs at `code.claude.com/docs/en/` (settings, permissions, memory, hooks, MCP, skills, sub-agents, status line, output styles). The 2026-11-28 refresh re-read every page this pin cites: the Claude Code settings, permissions, memory, hooks, MCP, skills, sub-agents, setup, status line, tools reference, commands and plugin manifest reference pages, the API web-fetch tool page, the `docs.anthropic.com` and `docs.claude.com` redirects, and the Grok Build, OpenCode, Devin and VS Code pages behind the shared roots. Every Claude Code claim still held. One shared-root claim changed: OpenCode 2 now documents a `CLAUDE.md` fallback that reads `~/.claude/CLAUDE.md` (see Shared roots below). Only the skills and memory pages were re-read on 2026-10-24, along with the Grok Build docs for the shared roots; the other pages keep their earlier retrieval dates. The memory page settles which rules load at launch and what survives a compaction (see Rule loading below). The 2026-10-24 adapter changes followed the skills page: commands are emitted as a slim `SKILL.md` plus `references/` files (the page recommends about 500 lines and on-demand detail files, and re-attaches only the first 5,000 tokens of an invoked skill after a compaction), the plugin leaves out the Apothem-only frontmatter keys, and the plugin ships its commands as skills. The 2026-10-02 adapter changes followed these pages: agent and command frontmatter name the Task tools, and the settings template carries the documented `$schema` line. Previous 2026-10-24, 2026-06-25.
- Adapter source: `src/apothem/harnesses/claude_code/`
- Evidence level: vendor-doc pinned (living MDX docs; no immutable pin). No vendor-native UI claim is made here.
- Authority host: `code.claude.com`; the older `docs.anthropic.com` and `docs.claude.com` paths redirect there.

## Configuration folder

- Claude Code keeps settings, `CLAUDE.md`, `rules/`, plugins and session history in one folder, `~/.claude` by default; `CLAUDE_CONFIG_DIR` moves it (read 2026-12-22, <https://code.claude.com/docs/en/env-vars>). The adapter installs into the folder the variable names (`src/apothem/lib/claude_config_dir.py`): surrounding blanks are dropped, a blank value counts as unset, and a leading `~` is expanded. Below, `~/.claude` stands for this folder.
- `TODO(clarify)`: the page says that a `~` in a settings file's `env` block stays as typed and asks for the absolute path there; it does not say what Claude Code does with a literal `~` or a blank value in the variable itself. The adapter's reading is an inference.
- From v2.1.347, when `CLAUDE_CONFIG_DIR` is set, `~/.claude/CLAUDE.md` and `~/.claude/rules/` can stop loading (read 2026-12-22, <https://code.claude.com/docs/en/memory> and <https://github.com/anthropics/claude-code/releases/tag/v2.1.347>). To keep them, add `@~/.claude/CLAUDE.md` to `$CLAUDE_CONFIG_DIR/CLAUDE.md` and link its `rules` folder to `~/.claude/rules`. An Apothem install in the folder the variable names has its own block and rules there and needs neither.
- An install in another folder stays in place: `~/.claude` is still the folder in use wherever the variable is unset. The install names each such folder in a note.

## MCP and Permissions Surface Projection

- MCP: registered with `claude mcp add --scope local|project|user` and stored in `~/.claude.json` (user and local scope) and the project `.mcp.json`, not `settings.json`. Apothem authors no MCP server entries; the template `settings.json` carries no `mcpServers`.
- Permissions: `settings.json` `permissions` holds `allow`, `ask`, and `deny` rules, evaluated deny, then ask, then allow; the first match in that order decides. The Apothem template uses `allow` and `deny`. Claude Code already reads files and runs read-only `git` in the working directories without asking, and a bare `Read` allow rule would also approve every read outside them, so `allow` names only the two installed folders the rules and commands are read from; in user settings a `/path` pattern starts at `~/.claude`. A `Read` deny rule blocks Edit and Write on the same path too, so the template keeps it for secret files (<https://code.claude.com/docs/en/permissions>, read 2026-12-25).
- Hook events: Apothem wires a current subset of the vendor events: `SessionStart`, `PreToolUse` (matchers `Write`, `Edit`, `NotebookEdit`, `Bash|PowerShell`, and `AskUserQuestion`), `PostToolUse`, `PostToolUseFailure`, and `Stop`. The template registers no `PreCompact` or `PostCompact` event.
- Session start sources (read 2026-12-22, <https://code.claude.com/docs/en/hooks>): `SessionStart` fires with `startup`, `resume`, `clear`, `compact` or `fork`; `fork` is a new session forked from an existing one (`--fork-session`, `/fork`, `/branch`, or a conversation moved to the background). The template's matcher is `*`, so the bootstrap runs for all five, and it treats every source but `startup` as a continued session, which does not get the setup notice again.
- Hook failure handling (read 2026-11-28, <https://code.claude.com/docs/en/hooks#block-the-action-when-a-hook-fails>): a `command`, `http` or `mcp_tool` hook may set `onFailure` to `"continue"` or `"block"`; `command` and `http` hooks need Claude Code v2.1.295 or later, an `mcp_tool` hook v2.1.328 or later. Left unset, a hook that cannot start, exits with a code other than 0 or 2, times out, fails to connect or prints output that fails validation lets the action go ahead on most events, except that on Windows without Git Bash a shell-form `PreToolUse`, `PermissionRequest` or `PreSkillShellCommand` command hook that fails with the field unset can block it. With `"block"` the failure acts as exit code 2 does, so a failing `PreToolUse` hook blocks the tool call; on `PermissionRequest` it denies the request. The field has no effect on `Stop`, `SubagentStop`, `TaskCompleted` and `TeammateIdle` hooks or on background command hooks (`async` or `asyncRewake`). The page also documents an `if` field that takes one permission rule, such as `Bash(git *)`, runs the hook only when the tool call matches, is evaluated only on `PreToolUse`, `PostToolUse`, `PostToolUseFailure`, `PermissionRequest`, `PermissionDenied` and `PreSkillShellCommand`, and names no minimum version; the settings template sets neither field. Apothem's blocking `PreToolUse` guards stay fail-open (decided 2026-11-28): the CLI install's hooks run in exec form and leave `onFailure` unset, and the plugin's shell-form `PreToolUse` hooks set it to `"continue"`, so Windows without Git Bash does not block the call (decided 2026-12-25). With `"block"`, a guard that cannot run, for example because Python moved, an install is broken or half updated, or a check times out on a slow machine, would stop every write, edit and shell command in every session until the install is repaired. Most guards run through the hook dispatcher, which exits 0 with a JSON verdict when a handler fails, so those guards block only on a decision they reached. Re-review this if a guard becomes a hard security boundary.
- Command hook fields (read 2026-12-24, <https://code.claude.com/docs/en/hooks>): with `args`, Claude Code starts `command` directly with that argument list and no shell, so a path needs no quoting; without it, `command` is a shell line. `async: true` runs the hook in the background without blocking. `statusMessage` is the spinner text while the hook runs. `timeout` is in seconds, 600 by default for a command hook, less for some events. The template sets `args`, `statusMessage` and `timeout` on every hook, and `async` on two.
- Attribution (read 2026-12-24, <https://code.claude.com/docs/en/settings-reference>): `attribution` holds `commit` and `pr` (strings; unset, Claude Code adds its own trailer and pull request line; an empty string hides them) and `sessionUrl` (default `true`; `false` leaves the claude.ai session link out). `attribution: false` turns all three off from v2.1.281; an earlier version rejects that value and skips the whole settings file, so the template sets the three keys instead. `includeCoAuthoredBy` is deprecated in favor of `attribution`.
- Shared roots: `~/.claude/skills/` and `~/.claude/agents/` are loaded by Grok Build and OpenCode (skills) and Grok Build (agents) for Claude compatibility (re-checked against <https://docs.grok.com/build/agents-window/skills> and <https://docs.grok.com/build/agents-window/subagents> on 2026-12-21, and <https://opencode.ai/docs/skills/> on 2026-11-28). Since 2026-12-20 the adapter writes neither folder, so they are not shared roots of Apothem's. `~/.claude/CLAUDE.md`, where it writes the Apothem block, is also loaded by Windsurf through Devin's configuration import, which is on by default (re-read 2026-11-28, <https://docs.devin.ai/cli/reference/configuration/read-config-from>), and by OpenCode when its configuration folder holds no `AGENTS.md`. Grok Build's terminal app loads that file and every file in `~/.claude/rules/`, the folder this adapter writes the rules to, while the `agents` and `rules` cells of `[compat.claude]` are on, the default (Grok 2.0.25, `grok inspect`, 2026-12-27), and Muse Code 1.5.5 loads that file when `~/.config/muse/AGENTS.md` does not exist (2026-12-27); see their pins. Changed 2026-11-28: OpenCode's Instructions page <https://opencode.ai/docs/instructions/>, which `opencode.ai/docs/rules/`, `opencode.ai/v1/docs/rules/`, `opencode.ai/v2/docs/instructions/` and `opencode.ai/v2/instructions` now redirect to, documents a `CLAUDE.md` fallback: in a folder with no `AGENTS.md` OpenCode reads `CLAUDE.md`, and without a global `~/.config/opencode/AGENTS.md` it reads `~/.claude/CLAUDE.md`; `OPENCODE_DISABLE_CLAUDE_CODE_PROMPT=1` skips every `CLAUDE.md`, and `OPENCODE_DISABLE_CLAUDE_CODE=1` also skips `.claude` skills. The 2026-11-03 reading, that OpenCode 2 discovers only `AGENTS.md` files with no `CLAUDE.md` fallback, no longer matches the page: OpenCode 2 gained the fallback in v2.3.1 (see the OpenCode pin), so the registry's reader condition for OpenCode no longer says "only in OpenCode 1" (changed 2026-11-29). The VS Code docs list `~/.claude/agents` for their Anthropic Claude harness, not for the one GitHub Copilot runs (`~/.copilot/agents`), so Copilot is not a reader (re-read 2026-11-28, <https://code.visualstudio.com/docs/agents/reference/custom-agent-file-reference>). The registry records Claude Code as the owner of `~/.claude/CLAUDE.md` and `apothem install` names the other readers.
- Skill names (read 2026-11-28, <https://code.claude.com/docs/en/skills#resolve-skills-that-share-a-name>, <https://code.claude.com/docs/en/commands>): a personal skill replaces a bundled skill of the same name, and in a local terminal session a built-in command of the same name; aliases keep their built-in target. Plugin skills are namespaced (`/<plugin>:<skill>`) and clash with nothing. Changed 2026-12-20: the CLI install writes no personal skill. It loads the skills, commands, agents and output styles from the Apothem plugin, as a plugin manager install does, so `/plan`, `/goal` and `/code-review` stay Claude Code's own and Apothem's are `/apothem:plan`, `/apothem:goal` and `/apothem:code-review`. `tests/unit/test_claude_code_builtin_names.py` fails on any name that would replace a built-in one.
- Project `AGENTS.md` (read 2026-11-03, re-read 2026-11-07 and 2026-11-28, <https://code.claude.com/docs/en/memory#agents-md>): reading `AGENTS.md` directly requires Claude Code v2.1.277 or later. Under the default **Project instructions** setting, `claude-md-or-agents-md`, Claude Code loads every `AGENTS.md` and `.claude/AGENTS.md` in the working folder and the folders above it at session start, and a subfolder's `AGENTS.md` when its Read tool opens a file there and that subfolder holds none of the three `CLAUDE.md` files of its own, but only when none of those folders holds a `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md`. `~/.claude/CLAUDE.md`, the organization's managed `CLAUDE.md` and `.claude/rules/` files do not count and keep loading alongside it. `claude-md-and-agents-md` loads both kinds, and `claude-md` and `managed-only` load no `AGENTS.md`. The setting can also be written in `~/.claude/settings.json`, a `--settings` file or managed settings, under `pluginConfigs` for the built-in plugin that reads `AGENTS.md`; project and local settings files are ignored, so the setting is user-wide. The plugin's ID is `cc-plugin-agents-md@builtin` from v2.1.285 and `agents-md@builtin` from v2.1.277 to v2.1.284; v2.1.285 and later read an entry under either ID, and earlier releases ignore one under the new ID. A session reads no `AGENTS.md` when that plugin is disabled, in some first sessions after an upgrade from v2.1.276 or earlier, and, before v2.1.281, in some sessions such as those on Amazon Bedrock or with telemetry disabled. These per-session exceptions are recorded here, not in the registry condition. The subfolder rule means a session started in a folder above a project still loads the project's `AGENTS.md` once its Read tool opens a file there, so the registry condition counts the project folder as well as the working folder and the folders above it. So Claude Code is a reader of `<project>/AGENTS.md`, which the Kimi Code install writes, under that condition; Apothem writes no project `CLAUDE.md`, and no install writes `.claude/AGENTS.md`.

## Rule loading

- Launch: a rule file under `~/.claude/rules/` with no `paths` field loads at launch with the priority of `.claude/CLAUDE.md`. A `paths` list that is empty after a trailing `/**` is stripped from each entry, or made only of `**`, scopes nothing, so that rule loads at launch too (read from the loader in the build of 2026-10-20, not from the docs). A rule with a scoping `paths` list loads when Claude reads, writes, or edits a matching file, or reads a single matching file with a Bash command that counts as a read. `paths` is the only frontmatter field Claude Code reads from a rule, and it removes the frontmatter before loading the rule.
- Compaction: after `/compact` the project-root `CLAUDE.md` is re-read and re-injected. A rule with `paths` is not: it loads again only when a file matches again.
- Imports: an `@path` import in a `CLAUDE.md` resolves relative to the file that holds it, so `@rules/<name>.md` in `~/.claude/CLAUDE.md` names `~/.claude/rules/<name>.md`.
- Match: each `paths` pattern is relative to the rule's base directory, which for a user-level rule is the session's primary working directory (memory page, retrieved 2026-10-24, re-read 2026-11-28). The matcher in the build of 2026-10-20 applies `.gitignore` semantics and never matches a file whose path from that directory starts with `..`, so a file outside the working directory does not match. The auto memory directory is outside it.
- Projection: the adapter writes the corpus `pathFilter` as `paths:` (`claude_rules` install mode), drops the `## Bindings` section from each rule copy, and installs five rules without `paths`: the four core rules and the rule index `apothem-rule-index`. Every other rule carries a `paths` list that scopes it; none is `**` alone.
- Agent MCP grants: an explicit `tools` list admits an MCP tool only when an entry names the server, in the form `mcp__<server>__*` (sub-agents page, retrieved 2026-10-25, re-read 2026-11-28). The `claude_agents` install mode copies each agent as written and, for each agent the profile's `agent_mcp_servers` key lists, appends one such entry per named server to its `tools` line. With no key the files match their sources; the plugin tree reads no profile and keeps the plain list.

## Browser and Computer Use

- Capability: `computer_use` = browser **built-in**, desktop **built-in**.
  The backing dimension for `rules/tool-use-discipline.md` §4 (the most
  direct tool first; desktop control only where nothing else reaches).
- Browser, built-in: Claude Code drives Chrome or another Chromium browser through the Claude in Chrome extension, started with `claude --chrome` or turned on by default from `/chrome`; it needs a direct Anthropic plan and is unavailable with an API key, a third-party provider or WSL.
- Desktop, built-in: computer use is a built-in MCP server named `computer-use`, off until enabled in `/mcp`; in the CLI it needs macOS 14 or later and an interactive session, and the Desktop app offers it on macOS and Windows.
- Evidence: <https://code.claude.com/docs/en/chrome> and <https://code.claude.com/docs/en/computer-use> (living docs, no-immutable-source exception), read 2026-12-22.

## Vendor Sources

Re-read 2026-11-28 unless a later date is given; first retrieval dates are in parentheses.

- <https://code.claude.com/docs/en/settings> (settings files and scopes, `$schema`; MCP servers live in `~/.claude.json`, not `settings.json`; first retrieved 2026-10-03)
- <https://code.claude.com/docs/en/memory> (CLAUDE.md files; `.claude/rules/` `paths`, `@path` import resolution, what survives `/compact`, and `CLAUDE_CONFIG_DIR`; retrieved 2026-10-24, its `CLAUDE_CONFIG_DIR` notes read 2026-12-22; its AGENTS.md section, the versions, the Project instructions setting and which files count, re-read 2026-11-03)
- <https://code.claude.com/docs/en/env-vars> (`CLAUDE_CONFIG_DIR`; read 2026-12-22)
- <https://code.claude.com/docs/en/hooks> (hook events, `SessionStart` sources, `onFailure`, `if`; first retrieved 2026-10-03, its `SessionStart` section re-read 2026-12-22)
- <https://code.claude.com/docs/en/mcp> (MCP scopes and storage; first retrieved 2026-10-03)
- <https://code.claude.com/docs/en/permissions> (rule order, `Read` deny scope in Bash, `WebFetch(domain:…)`; retrieved 2026-10-02)
- <https://code.claude.com/docs/en/skills> (skills, `references/` files, post-compaction attachment, same-name resolution; retrieved 2026-10-24)
- <https://code.claude.com/docs/en/sub-agents> (agent frontmatter, `mcp__<server>__*` grants; retrieved 2026-10-02)
- <https://code.claude.com/docs/en/setup> (install methods, among them the npm package `@anthropic-ai/claude-code`, which an npm install upgrades through its `latest` tag, and the `latest` and `stable` release channels; retrieved 2026-11-03)
- <https://code.claude.com/docs/en/commands> (`/plan` built-in, `/code-review` bundled skill with alias `/review`; re-read 2026-12-22)
- <https://code.claude.com/docs/en/plugins/manifest-reference> (plugin manifest fields and default folders; retrieved 2026-10-03, re-read 2026-12-22)
- <https://code.claude.com/docs/en/plugins/cli-reference.md> and <https://code.claude.com/docs/en/plugins/loading.md> (`claude plugin marketplace add|remove`, `claude plugin install|uninstall`, the `extraKnownMarketplaces` and `enabledPlugins` settings, and a local-path marketplace loading its relative-path plugins in place; retrieved 2026-12-20)
- <https://code.claude.com/docs/en/statusline> and <https://code.claude.com/docs/en/tools-reference> (see Status Line and Web-Fetch below)

## Status Line

- Vendor surface (status line page, <https://code.claude.com/docs/en/statusline>, retrieved 2026-11-28): Claude Code runs a custom status line only from the `statusLine` settings key, in user or project settings, with `type: "command"`, `command`, and the optional `padding`, `refreshInterval` (seconds, minimum 1) and `hideVimModeIndicator`. It does not scan a `statuslines/` folder.
- What the install does: the manifest copies `statuslines/render.py`, `statusline.md` and `conformity.json` to the Apothem-owned `~/.claude/.apothem/support/statuslines/` (`src/apothem/lib/propagation-manifest.yaml`, the `statuslines/` entry), and the install never writes `statusLine`: the setting stays the user's, so the renderer runs only once the user adds a `statusLine` entry by hand. `conformity.json` holds that entry with only the documented `type` and `command` keys. On update, a copy an earlier release left in `~/.claude/statuslines/` is removed only when its SHA-256 matches the install record and the user's `~/.claude/settings.json` `statusLine` does not run it; the warning names that settings file.
- Open: none. Wiring `statusLine` stays a user choice.

## Usage Signals

- Usage signal: **yes**, and Claude Code is the only tool Apothem registers hooks in that has a usable one. The status line's stdin JSON has `rate_limits.five_hour` and `rate_limits.seven_day`, each with `used_percentage` and `resets_at`, and from v2.1.251 `rate_limits.spend_limit`. They are present only for a Claude subscription, or behind a gateway with a spend limit, after the first response, and each window may be missing. Hook payloads carry none of it, so the usage pause reads what Apothem's status line saved.
- Evidence: <https://code.claude.com/docs/en/statusline>, read 2026-12-23.

## Discovery Targets

- Discovery target: mcp_servers by 2027-03-15 — re-review whether Apothem should render the profile's MCP inventory into the project `.mcp.json` or keep naming it as operator-owned. Decided 2026-11-28: not now. Apothem does not manage MCP servers; users keep their own MCP configuration, and the adapter authors no entries. The date is the re-review, staggered across the pins so they do not all fall due together.

## Long Context and Compaction

- Status: profile-managed.
- Mechanism: Apothem keeps full-suite `/plan-execute` runs continuous by externalizing state to `.apothem/plans/`, compacting or restarting the harness session at phase boundaries as needed, and restoring via the Blind Bootstrap sequence.
- Vendor compaction: automatic, and `/compact`. `autoCompactWindow` sets the window, per model through `modelSettings`; `autoCompactEnabled` turns it off.
- Prompt cache: one hour for the main conversation on a subscription within its included usage, five minutes otherwise and for subagents. `promptCacheTtl` and `subagentPromptCacheTtl` take `5m` or `1h`.
- Memory: Claude Code's own auto memory is in `~/.claude/projects/<project>/memory/`, shared by the worktrees of one repository; the first 200 lines or 25 KB of `MEMORY.md` load at session start. `autoMemoryEnabled` turns it off and `autoMemoryDirectory` moves it.
- Model, effort and planning controls: in `src/apothem/lib/harness_model_controls.py`. Evidence: <https://code.claude.com/docs/en/model-config> and <https://code.claude.com/docs/en/sub-agents>, read 2026-12-26.
- Parallel work: 64 subagents at once, or 32 with 4 GB of memory or less (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`), three layers deep (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`).
- Evidence: <https://code.claude.com/docs/en/settings-reference>, <https://code.claude.com/docs/en/prompt-caching>, <https://code.claude.com/docs/en/memory>, <https://code.claude.com/docs/en/model-config> and <https://code.claude.com/docs/en/sub-agents>, read 2026-12-23.
- Adapter boundary: the install sets none of these keys; `rules/context-management.md` has the state handoff.

## Large-Codebase Practice Projection

- Layered context, LSP navigation and hook learning: the [shared state](../README.md#what-every-pin-shares).

## Web-Fetch / Browser-Retrieval Surface

- Capability: `web_fetch` = **yes**. The backing dimension for `rules/authoritative-referencing-access.md §2` step 1 ("a fetch or browser capability").
- Vendor-confirmed: Claude Code ships built-in `WebFetch` ("Fetches content from a specified URL") and `WebSearch` ("Performs web searches") tools, both permission-gated; `WebFetch(domain:…)` rules limit fetches by domain.
- Evidence: vendor-doc-url <https://code.claude.com/docs/en/tools-reference> (the built-in tool table and the WebFetch behavior section); snapshot-id living MDX (no immutable commit; living-docs host); retrieved 2026-11-28. The API server tool these build on is documented at <https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-fetch-tool> (latest version `web_fetch_20260318`; retrieved 2026-11-28).

## CLI Install and the Plugin

Since 2026-12-20 `apothem install --harness claude-code` gives Claude Code the
same skills, commands, agents and output styles as the plugin manager install,
under the same `apothem:` names (`src/apothem/harnesses/claude_code/plugin.py`):

- It writes a catalog-only copy of the plugin (no engine, rules or plugin
  hooks) to `<data home>/plugins/claude-code/apothem/`, with a
  `.claude-plugin/marketplace.json` beside it named `apothem-local`. The data
  home follows the profile's `workspace` settings (`~/.claude/.apothem/` by
  default). With the `user-home` scope, an install in a folder other than
  `~/.claude` writes `plugins/claude-code-<id>/` instead, so two installs never
  share a copy.
- With the `claude` command on `PATH` (or named by `APOTHEM_CLAUDE_CLI`; the
  value `none` turns it off, because Windows drops a variable set empty from
  the environment of the processes it starts) it runs
  `claude plugin marketplace add <folder> --scope user` and `claude plugin
  install apothem@apothem-local --scope user`. Without it, or when either
  command fails, it writes the `extraKnownMarketplaces` (a `directory` source)
  and `enabledPlugins` entries to `~/.claude/settings.json`, and Claude Code
  turns the plugin on at its next start.
- It still writes `settings.json` (hooks and permissions), `rules/`, the
  `CLAUDE.md` block and the support trees: a plugin cannot carry rules, and the
  settings hooks run with the interpreter the install found, so the plugin copy
  registers no hooks of its own and, with this install alone, no hook runs
  twice. With the published plugin (`apothem@apothem`) also turned on, its
  `hooks/hooks.json` hooks can run beside the `settings.json` ones: Claude Code
  registers the `hooks.json` hooks of only one enabled plugin per name, but the
  copy that holds the name is the one it loads first
  (<https://code.claude.com/docs/en/plugins/loading.md>, "Hooks when two enabled
  plugins share a name", retrieved 2026-12-20), and nothing stops a
  `settings.json` hook when a plugin hook is present. The install warns when
  it finds the other copy turned on.
- It no longer writes `~/.claude/skills/`, `~/.claude/agents/` or
  `~/.claude/output-styles/`, and removes the copies earlier releases wrote
  there (the manifest's `retired` entries), keeping any file a user changed.
- An uninstall runs `claude plugin uninstall` and `claude plugin marketplace
  remove` for whichever of the plugin and the marketplace Claude Code's own
  records still list (`installed_plugins.json` under `plugins`, keyed by
  plugin id, and `known_marketplaces.json`, keyed by marketplace name, in the
  plugins folder, which `CLAUDE_CODE_PLUGIN_CACHE_DIR` moves;
  <https://code.claude.com/docs/en/plugins/loading.md>, retrieved 2026-12-20),
  so a settings-only registration that Claude Code never read gets no command
  and no warning; with no `claude` command it warns and names the commands. It
  then takes out both settings entries and removes the folder. A rollback that
  leaves no plugin turned on takes the same records out. The command timeout
  is `APOTHEM_CLAUDE_CLI_TIMEOUT` (default 120 seconds).

## Plugin-alone Persistence

Claude Code is the one harness with a **full standalone plugin**:
`plugins/claude-code/.claude-plugin/plugin.json` (the marketplace `source`,
installed via `/plugin marketplace add ahmed-g-gad/apothem`) declares
`agents`, `skills`, and `hooks` (`./lib/apothem/hooks/hooks.json`,
resolved against `${CLAUDE_PLUGIN_ROOT}`). The repository root carries no
plugin manifest. Installing the plugin *alone* — without running
`apothem install` — persists most of the cohort directly.

| Artifact class | Persists plugin-alone? | Mechanism / limit |
|---|---|---|
| Commands | Yes | Each of the 42 commands ships as a skill directory under `skills/`, invoked as `/apothem:<name>` ([skills](https://code.claude.com/docs/en/skills), retrieved 2026-10-24, re-read 2026-11-28): a `SKILL.md`, split into `references/` where the command is long. The assembled tree has no `commands/` folder and the manifest declares no `commands` array. |
| Agents | Yes | The manifest `agents` array (12 entries) loads sub-agents from the plugin tree. |
| Skills | Yes | The manifest `skills` reference loads the skill cohort from the plugin tree, including the 42 command-derived skills. |
| Hooks | Yes | The manifest `hooks` field points at the bundled `hooks.json`, wired with `${CLAUDE_PLUGIN_ROOT}`-relative dispatch — the PreToolUse/SessionStart/etc. pipeline fires from the plugin alone. |
| Output styles | Yes | The 5 styles ship in the plugin's default `output-styles/` folder, which Claude Code scans when the manifest sets no `outputStyles` key ([plugin manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference), retrieved 2026-10-03, re-read 2026-12-22); they are selectable from `/config` with the plugin alone. |
| Rules | Degraded — requires `apothem install` for full reference tree | The plugin carries no rules-directory primitive; the embedded directives degrade to a SessionStart `additionalContext` pointer. The full `${HARNESS_ROOT}/rules/` reference tree lands only via the engine. |
| Settings / statuslines / gate matchers | No — requires `apothem install` | `settings.json` (managed allow/deny gates only — see the MCP row below), `.apothem/support/statuslines/`, and the conformity `gate.py` + `schemas/` ride beside the CLI install, not the plugin package. The statusline ships as a renderer plus a `statusLine` snippet under `.apothem/support/statuslines/`, not as a `settings.json` key: the install never writes `statusLine`. |
| MCP | No — operator-owned | MCP servers register via `claude mcp add` into `~/.claude.json` / project `.mcp.json`; neither the plugin nor the engine authors entries. |

Bundle status: this is the reference plugin-alone implementation — commands,
agents, skills, output styles, and hooks persist from the plugin package
directly; only the full rules reference tree, settings, and the gate engine
need `apothem install`.
