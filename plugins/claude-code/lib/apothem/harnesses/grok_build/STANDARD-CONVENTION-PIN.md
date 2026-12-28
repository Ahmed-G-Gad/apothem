# Grok Build Standard Convention Pin

## Snapshot

- Snapshot date: 2026-12-27
- Snapshot note: every page under Vendor Sources was read on 2026-12-21 from
  `docs.grok.com/build`. Grok Build has two apps that read one project: the
  desktop app (the Agents Window, downloaded from `cursor.com/downloads`, which
  the docs index links to) and the terminal app, `grok`. The pages document the
  desktop app's files under `.cursor/` and the terminal app's files under
  `.grok/` and `~/.grok/`, and say which `.cursor/` files the terminal app also
  reads. The adapter writes each file once, in the place both apps read when
  there is one.
- Snapshot note (2026-12-27): the terminal app 2.0.25 was run offline on an
  installed project (`grok inspect`, `grok plugin validate`, `grok plugin
  marketplace add`), and its installed guide, the hooks, skills and settings
  pages were read again. The desktop app was not run.
- Adapter source: `src/apothem/harnesses/grok_build/`
- Evidence level: vendor-doc pinned (living docs; no-immutable-source exception). No vendor-native UI claim is made here.

## Which app reads each file

| File the adapter writes | Desktop app | Terminal app (`grok`) |
|---|---|---|
| `<project>/.cursor/rules/apothem-rules.mdc` | yes | in a folder the user trusts (an `.mdc` file directly in `.cursor/rules/`; `alwaysApply: true` loads it in full) |
| `<project>/.cursor/agents/<name>.md` | yes | no |
| `<project>/.grok/agents/<name>.md` | yes, while the Third-Party Imports switch is on, below `.cursor/agents/` on a name clash | yes |
| `<project>/.cursor/hooks.json` (one `sessionStart` entry) | yes | no: `[features] cursor_hook_entries` is off by default |
| `<project>/.apothem/support/grok-build/hooks/` | the scripts the hook entry runs | not run |
| `~/.agents/skills/` | yes | yes ("the only directory both surfaces read") |
| `~/.config/apothem/{rules,templates}/` | Apothem-owned support corpus, referenced from the rules file | same |

The adapter writes no `.grok/rules/`, `.grok/hooks/` or `.grok/skills/` file,
because the terminal app already reads the `.cursor/` rules file and the shared
skills folder, and it does not pass a SessionStart hook's output to the model
(see Hooks). Agents are the one cohort written twice: the
terminal app reads `.grok/agents/` and `~/.grok/agents/` only, and the desktop
app reads `.grok/agents/` only while the Third-Party Imports switch is on, so
neither folder alone reaches both apps in every setup.

## Official Surface Refresh

- Rules (read 2026-12-21, <https://docs.grok.com/build/agents-window/rules>):
  "Project rules live in `.cursor/rules` as `.mdc` files" with frontmatter
  `description` / `globs` / `alwaysApply`; a plain `.md` file there is ignored
  by the desktop app. The desktop app also reads `AGENTS.md` in the project root
  and subfolders. User Rules are set in the app's Customize page, with no
  documented file. The terminal app reads `.grok/rules/*.md`, `.md` files in
  `.cursor/rules/` and `.claude/rules/`, and `.mdc` files in `.cursor/rules/`,
  without descending into subfolders. The adapter writes only
  `apothem-rules.mdc`, directly in `.cursor/rules/`, so both apps read it.
- Terminal project rules (read 2026-12-21,
  <https://docs.grok.com/build/features/project-rules>): the terminal app reads
  `AGENTS.md`, `Agents.md`, `AGENT.md`, `CLAUDE.md`, `Claude.md` and
  `CLAUDE.local.md` in each directory from the repository root down, and global
  rules from `~/.grok/`. An `.mdc` file loads only from `.cursor/rules/`; with
  `alwaysApply: true` it loads in full, and with `globs` or `description` only a
  pointer to it loads.
- MCP (read 2026-12-21, <https://docs.grok.com/build/agents-window/mcp>):
  `.cursor/mcp.json` (project) and `~/.cursor/mcp.json` (global) for the desktop
  app; hosted Cloud Agents do not read the global file. The terminal app keeps
  servers in the `[mcp_servers]` table of its `config.toml`, adds them with
  `grok mcp add`, and also reads `.cursor/mcp.json`. Operator-owned; the adapter
  names the surface and authors no entries.
- Skills (read 2026-12-21, <https://docs.grok.com/build/agents-window/skills>):
  the desktop app loads `.agents/skills/` and `.cursor/skills/` in the project
  and `~/.agents/skills/` and `~/.cursor/skills/` in the home folder, and "For
  compatibility" also loads skills from Claude and Codex directories. The
  terminal app loads `./.grok/skills/`, `~/.grok/skills/` and
  `~/.agents/skills/`; the page says "`~/.agents/skills/` is the only directory
  both surfaces read". The adapter writes Apothem's skills, plus its commands
  wrapped as skills, to `~/.agents/skills/`, the one user-level copy shared with
  Codex, GitHub Copilot, Windsurf, and Zed. Grok Build "does not copy
  `~/.agents/skills/` or unsynced local skills to Cloud Agents or Agents Window
  remote SSH sessions", so the adapter's skills are local to the machine.
- Skill frontmatter (read 2026-12-21): the page lists `name` (must match the
  folder name), `description`, `paths`, `disable-model-invocation`, `icon`,
  `color` and `metadata`. With `disable-model-invocation: true` the agent does
  not apply the skill on its own and you invoke it with `/skill-name`, which is
  what the key means in Claude Code, so `conversion_losses` maps it to the native
  key.
- Skill frontmatter, terminal app (read 2026-12-27,
  <https://docs.grok.com/build/features/skills-plugins-marketplaces>): the page
  also lists `argument-hint` (shown while the user types), `user-invocable`
  (`false` hides the skill from the user and the model) and `allowed-tools`
  ("Does not grant or restrict tools"), and says other keys are ignored. The
  desktop page lists none of the three.
- Built-in skill and command names (read 2026-12-21): the skills page lists the
  desktop app's built-in skills and
  <https://docs.grok.com/build/modes-and-commands> lists the terminal app's
  slash commands; `src/apothem/lib/harness_builtin_names.py` records both lists
  under `grok_build` so no Apothem command shadows one.
- Subagents (read 2026-12-21, <https://docs.grok.com/build/agents-window/subagents>):
  "Each subagent is a markdown file with YAML frontmatter". The desktop app loads
  `.cursor/agents/` and `~/.cursor/agents/`, and for compatibility `.claude/agents/`,
  `~/.claude/agents/`, `.grok/agents/` and `~/.grok/agents/` (the page lists
  `.grok/agents/` as "Same as `.cursor/agents/` (Grok compatibility)"). The
  `.grok/` folders load only while "Include Third-Party Plugins, Skills, and
  Other Configs" is on. `.cursor/` takes precedence over `.claude/` and `.grok/`
  on a name clash. "The Grok Build Terminal UI (`grok`) reads `.grok/agents/` and
  `~/.grok/agents/`".
- Terminal subagents (read 2026-12-21,
  <https://docs.grok.com/build/features/subagents>): "Add or override types under
  `.grok/agents/` or `~/.grok/agents/`".
  The guide the app installs (`16-subagents.md`, Grok 2.0.25, read 2026-12-27)
  shows a Markdown file with frontmatter and an example `tools: search_tool,
  use_tool, Read`. It does not list `readonly`. `grok inspect` lists the files
  the adapter writes there.
  TODO(clarify): which names the terminal app's `tools` key takes, and what an
  unknown name does. Until a page says, the adapter writes no `tools` line, and
  no helper is limited in the terminal app.
- Agent file keys, desktop app (read 2026-12-21): `name`, `description`, `model` (`inherit` is
  the default), `readonly` and `is_background`. No `tools` key is documented: a
  subagent inherits every tool of its parent. `readonly: true` is the only
  documented restriction (no file edits and no state-changing shell commands).
- Agents the adapter writes: one `<name>.md` per Apothem agent in
  `<project>/.cursor/agents/` and the same file in `<project>/.grok/agents/`,
  with `name`, `description` and, only for an agent that is read-only by its
  source rule and holds no Bash grant, `readonly: true`. That is five of the
  twelve agents (citation-auditor, convention-auditor, fact-checker,
  memory-auditor, research-scout). `readonly` would also bar a test or lint run,
  so the five read-only agents that keep Bash (dependency-auditor,
  design-critic, prompt-evaluator, quality-gate, security-scanner) get no flag
  and their descriptions drop the read-only wording that Grok Build would not
  enforce; they run with every tool the parent has. Only the description is
  rewritten: the body is copied unchanged, so the instructions of those agents
  still call them read-only and refer to a tool restriction in frontmatter that a
  Grok Build file does not carry. The model follows that text; Grok Build does
  not enforce it. The two agents that write files are unchanged. No `model` is
  written (the agent then inherits the parent's model), nor `is_background`,
  `maxTurns`, `version`, `updated` or `portability`. A same-named file you wrote
  in either folder is backed up before it is replaced, and the adapter never
  writes `.agents/agents/`, `~/.cursor/agents/`, `~/.grok/agents/` or the Claude
  Code agents folder.
- Shared roots (rules file): the project rules file
  `<project>/.cursor/rules/apothem-rules.mdc` is a shared root that Grok Build
  owns. Devin Desktop's Local agent (Windsurf) imports `.cursor/rules/*.mdc` by
  default and keeps an `alwaysApply: true` rule active in every session, and
  Hermes loads it as its last project context fallback, only when the project
  has no `.hermes.md`, `HERMES.md`, `AGENTS.override.md`, `AGENTS.md` or
  `CLAUDE.md` (see those adapters' pins). The registry lists both as readers, and
  the install names them. The block it holds names no single tool as its reader;
  the subagents and hook it lists are the ones this install adds.
- TODO(clarify): whether the desktop app honors `tools` and `disallowedTools` in
  a Claude-format file found in `.claude/agents/` or `~/.claude/agents/`; the
  page lists no `tools` key and says nothing about Claude-style keys there. The
  adapter relies on neither behavior.
- TODO(clarify): whether the desktop app loads both the `.cursor/agents/` and the
  `.grok/agents/` copy of one agent name, or drops the lower-precedence one. The
  page gives the precedence order but not whether the lower copy still loads.
- The vendor documents plugins (<https://docs.grok.com/build/agents-window/reference/plugins>:
  "Every Grok Build Plugin requires a `.cursor-plugin/plugin.json` manifest
  file", bundling skills, MCP servers, rules, agents, commands, hooks and
  variables). `plugins/apothem/` is one, with a single skill; see Plugin-alone
  Persistence.
- Settings (app-managed) and status lines are not file surfaces the adapter
  owns.

## Hooks

Read 2026-12-21 (<https://docs.grok.com/build/agents-window/hooks>,
<https://docs.grok.com/build/features/hooks>,
<https://docs.grok.com/build/agents-window/reference/third-party-hooks>).

- Desktop files: `<project>/.cursor/hooks.json` (project hooks are checked into
  version control) and `~/.cursor/hooks.json`; enterprise (macOS
  `/Library/Application Support/Cursor/hooks.json`, Linux and WSL
  `/etc/cursor/hooks.json`, Windows `C:\ProgramData\Cursor\hooks.json`) and team
  (enterprise only; the desktop app writes their command hooks under
  `~/.cursor/managed/team_<team ID>/hooks/`) sources; plugin hooks run after all
  other sources, command hooks only. "Grok Build watches `hooks.json` files and
  reloads them on save."
- Terminal files: `~/.grok/hooks/*.json` and `<project>/.grok/hooks/*.json`, and
  Claude Code's `.claude/settings.json`. The app reads `.cursor/hooks.json` and
  runs the entries written for the desktop app only while `[features]
  cursor_hook_entries` is on, which it is not by default (guide `10-hooks.md`,
  Grok 2.0.25, and `grok inspect`, 2026-12-27). The desktop page says "a hook
  written for one surface does not run on the other as-is". The first time a repository with hooks is opened,
  the terminal app needs trust through `/hooks-trust` or the `--trust` launch
  flag; the decision is saved in `~/.grok/trusted_folders.toml`.
- Schema: `{"version": 1, "hooks": {"<event>": [{"command": "<string>", "type":
  "command" | "prompt", "timeout": <seconds>, "loop_limit": <n | null>,
  "failClosed": <bool>, "matcher": "<regex>"}]}}`. `timeout` has a "platform
  default" in the desktop app; the terminal app's default is 5 seconds for
  SessionStart. `loop_limit` defaults to 5 for Grok Build hooks and `null` for
  Claude Code hooks.
- Events: 21 camelCase desktop names, `sessionStart` among them; the terminal
  app's own files use 14 PascalCase names, SessionStart among them.
- Desktop command contract: JSON on stdin with the common fields
  `conversation_id`, `generation_id`, `model`, `model_id`, `model_params`,
  `hook_event_name`, `cursor_version`, `workspace_roots`, `user_email` and
  `transcript_path`; sessionStart adds `session_id`, `is_background_agent` and
  the optional `composer_mode`. sessionStart's stdout is `{"env": {...},
  "additional_context": "..."}` and the hook runs fire-and-forget. Exit 0 uses
  the JSON output, exit 2 blocks, and any other code fails open.
  `CURSOR_PROJECT_DIR` (alias `CLAUDE_PROJECT_DIR`) and `CURSOR_VERSION` are set
  for every hook command, with `CURSOR_USER_EMAIL`, `CURSOR_TRANSCRIPT_PATH`,
  `CURSOR_CODE_REMOTE` and `CURSOR_PLUGIN_ROOT` set in their stated cases.
  `CURSOR_VERSION` and `CURSOR_PROJECT_DIR` are how the dispatcher knows it runs
  under the desktop app; `CLAUDE_PROJECT_DIR` is no signal because Grok Build
  exports it as an alias.
- Terminal command contract: every hook process receives `GROK_HOOK_EVENT`,
  `GROK_HOOK_NAME`, `GROK_SESSION_ID` and `GROK_WORKSPACE_ROOT`. The page says the
  stdout of a passive event, SessionStart among them, is ignored, so a session
  bootstrap cannot reach the model there and the adapter registers none. The
  registered desktop command passes `--contract grok-build` itself, so the
  dispatcher does not depend on the environment to pick the output shape.
- Where the adapter's context can land: `additional_context` is documented for
  sessionStart and for postToolUse. Version 1 of the adapter registers
  sessionStart only, the session bootstrap; the postToolUse tracker stays
  unregistered until a probe shows its context reaches the model. Apothem's
  guards never deny, so no preToolUse or beforeShellExecution guard is
  registered. The output the dispatcher writes under `--contract grok-build` is
  `{"additional_context": ...}` and nothing else.
- Windows: "On Windows, the desktop app runs hook commands through PowerShell and
  pipes the JSON into the command". A line that starts with a quoted program path
  is not a call in PowerShell, so the registration starts the command with the
  call operator (`& "<interpreter>" ...`) when the install ran on a Windows host,
  and not otherwise (`sh` reads a leading `&` as a syntax error). That is a design
  inference from PowerShell syntax; the vendor page names the shell, not the
  quoting.
- Cloud agents: sessionStart is "Deferred while cloud agents can still start in a
  read-only environment", so the adapter's hook does not fire at session start
  there. On self-hosted workers sessionStart fires when a session claims the
  worker; the command then names an interpreter that may not exist there, and
  fails open.
- Claude Code import: the desktop app loads Claude Code hooks from
  `.claude/settings.local.json`, `.claude/settings.json` and
  `~/.claude/settings.json` (below its own files in priority) while "Include
  Third-Party Plugins, Skills, and Other Configs" is on in Settings, Agents,
  Third-Party Imports, which is the default, and "All matching hooks from every
  source run". If the Apothem Claude Code install wrote its hooks to
  `~/.claude/settings.json`, the desktop app can run both sets. The install
  prints a note naming the switch. The sessionStart command the adapter
  registers and the Claude Code copy of it share one marker per (session,
  source) in the hook state directory, so whichever runs second is silent. The
  default command line takes part only when `CURSOR_PROJECT_DIR` or
  `CURSOR_VERSION` is set.
- Claude Code import, terminal app (read 2026-12-27,
  <https://docs.grok.com/build/settings/reference> and
  <https://docs.grok.com/build/features/skills-plugins-marketplaces>): the
  `skills`, `rules`, `agents`, `mcps` and `hooks` cells of `[compat.claude]` in
  `~/.grok/config.toml` are `true` by default. The app then loads Claude Code's
  plugins, hooks, `~/.claude/CLAUDE.md` and every file in `~/.claude/rules/`,
  each rule whole, without its `paths` key. With the Apothem Claude Code install
  on the machine, `grok inspect` listed 95 instruction files (about 185,000
  tokens), 12 hooks and each skill twice. `rules = false`, `hooks = false` and
  `[plugins] disabled = ["apothem"]` stop that.
- Files the adapter writes: the dispatcher tree at
  `<project>/.apothem/support/grok-build/hooks/` (Apothem-owned; nested under the
  harness name; the project's `.gitignore` snippet ignores `.apothem/support/`) and one
  entry in `<project>/.cursor/hooks.json`, which is the
  operator's file: the `native_hooks` mode (operator-owned) keeps their entries
  and other keys ahead of Apothem's, tells Apothem's entry apart by what its
  command runs (the `.apothem/support/<harness>/hooks/dispatch.py` path with a
  `--contract` argument, read from the command text alone), and on an uninstall
  removes only that entry (deleting the file, after a backup, when nothing else
  remains). `verify` requires the file to hold at least one such entry. A
  project or interpreter path holding `$`, a backtick, a double quote, a
  backslash or a control character is refused at install. A file with comments,
  trailing commas, a non-object value or the other vendor's `hooks` shape is
  refused with `config.unparseable` and left as it is. The user files
  `~/.cursor/hooks.json` and `~/.grok/hooks/` are never written, nor is a
  `.grok/hooks/` file. The registration names an absolute interpreter and
  project path, which are machine-specific, in a file the vendor documents as
  committed; the install prints that hazard.
- TODO(clarify): the desktop default `timeout` is not stated; the entry sets 30
  seconds.
- TODO(clarify): whether the postToolUse `additional_context` output reaches the
  model; register the PostToolUse tracker once a probe shows it does.

## Web-Fetch / Browser-Retrieval Surface

- Capability: `web_fetch` = **yes**. The backing dimension for
  `rules/authoritative-referencing-access.md §2` step 1 ("a fetch or browser
  capability").
- Vendor-confirmed: the desktop app's agent has a Browser tool that "can navigate
  anywhere on the web by visiting URLs", run as a secure web view controlled
  through an MCP server, with an origin allowlist and approval on by default.
- Evidence: vendor-doc-url <https://docs.grok.com/build/agents-window/agent/tools/browser>;
  snapshot-id living docs; snapshot-date 2026-12-21.

## Tool Presence Signals

- Executable: `grok`, the terminal app. `apothem install` looks for it on PATH, then for the desktop app's folder, then for `~/.grok` and `~/.cursor`.
- Desktop app folder: on Windows `%LOCALAPPDATA%\Programs\cursor` (per user) or `%ProgramFiles%\cursor` (per machine); on macOS `/Applications/Grok Build.app`, or `/Applications/Cursor.app` for an updated install. The probe checks the per-user Windows folder.
- Limit: the per-machine Windows folder and the macOS bundle are not checked, and the docs name no Linux folder, so a desktop-only install there that has never run is not detected.
- Evidence: <https://docs.grok.com/build/agents-window/enterprise/endpoint-security>, read 2026-12-23.

## Browser and Computer Use

- Capability: `computer_use` = browser **built-in**, desktop **via-mcp**.
  The backing dimension for `rules/tool-use-discipline.md` §4 (the most
  direct tool first; desktop control only where nothing else reaches).
- Browser, built-in in the desktop app: the agent's Browser tool navigates the web in a secure web view controlled through an MCP server, with an origin allowlist and approval on by default. The terminal app (`grok`) has no browser tool documented.
- Desktop, via MCP: no desktop-control tool is documented; an MCP server in `.cursor/mcp.json` or `~/.grok/config.toml` can add one.
- Evidence: <https://docs.grok.com/build/agents-window/agent/tools/browser> (living docs, no-immutable-source exception), read 2026-12-22.

## Vendor Sources

All retrieved 2026-12-21.

- <https://docs.grok.com/build> (docs index; the desktop download link)
- <https://docs.grok.com/build/overview> (the `grok` executable, its install scripts and `grok update`)
- <https://docs.grok.com/build/agents-window/rules> (rules files for both apps)
- <https://docs.grok.com/build/features/project-rules> (terminal instruction files, `.mdc` loading)
- <https://docs.grok.com/build/agents-window/mcp> (`mcp.json` and the terminal `[mcp_servers]` table)
- <https://docs.grok.com/build/agents-window/skills> (skill folders for both apps, frontmatter keys, built-in skills)
- <https://docs.grok.com/build/modes-and-commands> (terminal slash commands)
- <https://docs.grok.com/build/agents-window/subagents> (subagent folders, keys, `readonly`, precedence)
- <https://docs.grok.com/build/features/subagents> (terminal subagent folders)
- <https://docs.grok.com/build/agents-window/hooks> (desktop hook files, schema, events, the sessionStart contract, exit codes, the Windows PowerShell note, cloud agents, environment variables)
- <https://docs.grok.com/build/features/hooks> (terminal hook files, trust, timeouts, environment variables; re-read 2026-12-27)
- <https://docs.grok.com/build/features/skills-plugins-marketplaces> (terminal skill keys, plugins and the Claude Code import; read 2026-12-27)
- <https://docs.grok.com/build/settings/reference> (`[compat.claude]`, `[plugins]`; read 2026-12-27)
- The user guide the terminal app installs, version 2.0.25 (`09-plugins.md`, `10-hooks.md`, `12-project-rules.md`, `16-subagents.md`; read 2026-12-27)
- <https://docs.grok.com/build/agents-window/reference/third-party-hooks> (the Third-Party Imports switch and the Claude Code hook import)
- <https://docs.grok.com/build/agents-window/reference/plugins> (the plugin manifest, a separate surface)
- <https://docs.grok.com/build/agents-window/agent/tools/browser> (Browser tool)

## Usage Signals

- Usage signal: **none usable**, so Apothem registers no [usage pause](https://apothem.ahmedgad.com/docs/reference/hooks/#usage-pause) here; the save-state guidance in `rules/context-management.md` is the fallback.
- What exists: `preCompact` carries `context_usage_percent`; no hook input of either app has a quota field.
- Evidence: <https://docs.grok.com/build/features/hooks> and <https://docs.grok.com/build/agents-window/hooks>, read 2026-12-23.

## Discovery Targets

- Discovery target: mcp_servers by 2027-06-15 — re-review whether Apothem should render the profile's MCP inventory into `.cursor/mcp.json` or keep naming it as operator-owned. Decided 2026-11-28: not now. Apothem does not manage MCP servers; users keep their own MCP configuration, and the adapter authors no entries. The date is the re-review, staggered across the pins so they do not all fall due together.

## Long Context and Compaction

- Status: profile-managed, as [the harness contract](../README.md#what-every-pin-shares) describes.
- Vendor compaction, desktop app: the pages show that it happens and give no setting, threshold or command for it. The `preCompact` hook has a `trigger` of `auto` or `manual` and can only observe, and the prompting page shows a "Summarized conversation" entry. So Apothem states no desktop limit. Evidence: <https://docs.grok.com/build/agents-window/hooks> and <https://docs.grok.com/build/agents-window/agent/prompting>, read 2026-12-25.
- Vendor compaction, terminal app: automatic, at `[session] auto_compact_threshold_percent` of the window (default 85). The settings reference also lists cross-session memory, `[memory] enabled`, on by default. The adapter sets neither. Evidence: <https://docs.grok.com/build/settings/reference>, read 2026-12-25.
- Model, effort and planning controls: in `src/apothem/lib/harness_model_controls.py`. Evidence: <https://docs.grok.com/build/settings/reference>, <https://docs.grok.com/build/agents-window/models-and-pricing>, <https://docs.grok.com/build/agents-window/subagents> and <https://docs.grok.com/build/features/plan-mode>, read 2026-12-26.

## Large-Codebase Practice Projection

- Layered context, LSP navigation and hook learning: the [shared state](../README.md#what-every-pin-shares).

## Plugin-alone Persistence

The Apothem plugin for Grok Build, `plugins/apothem/`, carries one skill that
installs and manages the rest. `.cursor-plugin/marketplace.json` offers it to the
desktop app and `.grok-plugin/marketplace.json` to the terminal app, which would
otherwise fall back to the Claude Code marketplace file. The adapter writes a
merged MDC rules file at
`<project>/.cursor/rules/apothem-rules.mdc`, the agents at
`<project>/.cursor/agents/` and `<project>/.grok/agents/`, one hook entry in
`<project>/.cursor/hooks.json` with its scripts under
`<project>/.apothem/support/grok-build/hooks/`, the skills at
`~/.agents/skills/`, and the rules and templates corpus at `~/.config/apothem/`,
and authors no other cohort. Each of these requires the full
`apothem install --harness grok-build --project <path>` engine run.

| Artifact class | Persists standalone? | Mechanism / limit |
|---|---|---|
| Rules | No — requires `apothem install` | The merged `apothem-rules.mdc` (carrying the embedded behavioral mandates) is written only by the engine into the vendor-native `.cursor/rules/` directory, which the desktop app reads, and the terminal app in a trusted folder. Nothing persists before that run. |
| Skills and commands | No — requires `apothem install` | The engine writes them as skills to the user-level `~/.agents/skills/`, one copy shared by every project and every tool that reads that folder. Nothing persists before that run. |
| Agents | No — requires `apothem install` | The engine writes them as subagents to the project's `.cursor/agents/` (desktop app) and `.grok/agents/` (terminal app). Nothing persists before that run. |
| Hooks | No — requires `apothem install` | The engine writes the dispatcher to `<project>/.apothem/support/grok-build/hooks/` and merges a `sessionStart` entry into `<project>/.cursor/hooks.json`, for the desktop app. Nothing persists before that run. A plugin manifest also accepts hooks, but the Apothem plugin carries none. |
| MCP / Settings | No — operator-owned | `~/.cursor/mcp.json`, `.cursor/mcp.json`, the terminal app's `config.toml` and app-managed settings are operator-owned; the adapter authors no entries. |

Platform note: the plugin gives Grok Build one skill, which runs the Apothem
engine. `grok plugin validate plugins/apothem` accepts it (Grok 2.0.25,
2026-12-27).
