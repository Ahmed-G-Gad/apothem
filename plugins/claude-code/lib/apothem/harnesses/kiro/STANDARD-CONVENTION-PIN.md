# Kiro Standard Convention Pin

## Snapshot

- Snapshot date: 2026-11-28
- Snapshot note (2026-11-28 full re-read): every page under Vendor Sources was re-read on 2026-11-28 from the raw Markdown each page serves (`<page>.md`), plus the CLI 3.0.0 and 2.33.0 changelog entries, the agent-harness page and the web-tools and code-intelligence pages. Changed since 2026-10-28: Kiro CLI 3.0.0 (2026-11-03) made V3 the default harness, so V3 is no longer opt-in; Kiro Web now runs the Session Start, Prompt Submit, Agent Stop, Pre Tool Use and Post Tool Use hook triggers; the trigger list gained `SubagentStop`, `PreCompact`, `PostCompact`, `PermissionRequest` and `Manual`; custom agents can run as sub-agents from Mobile too; the steering page now says custom agents do not include steering automatically; the `code` tool documents AST rewrites; `cli/v3/agent-config` moved to the configuration reference; and the web-fetch surface is now pinned (`web_fetch: yes`). Every other claim below held and carries the 2026-11-28 read date. Previous 2026-10-28.
- Snapshot note (2026-11-29 follow-ups): the hook-types, hooks and hook-actions pages were read again from their raw Markdown for the compaction triggers, and the adapter now registers `PostCompact` beside `SessionStart` (see Hooks). The Devin CLI configuration import page and skills overview were read for `~/.kiro/skills/`: Windsurf (Devin) imports it by default, so the registry now records `~/.kiro/skills/` as a shared root with Windsurf as its reader (see Skills). The hook install note and the Kiro page now say that Kiro Web runs the SessionStart hook from a committed hook file and the command fails there, and that V3 is the default from CLI 3.0.0 (see Hooks).
- Snapshot note (hooks): the adapter now registers a hook in `<project>/.kiro/hooks/apothem.json`. The hooks, hook-types, hook-actions and hooks-migration pages were re-read on 2026-10-28 (the actions page from its raw Markdown); the IDE 1.0 hooks and permissions pages were read on 2026-10-27. Previous 2026-10-28 (tool categories) and 2026-10-27.
- Snapshot note (tool categories): the Built-in tools page was read on 2026-10-28 from its raw Markdown, which closes the open question about which tools the `read` tag covers. Previous 2026-10-27.
- Snapshot note (agents): the adapter now installs Apothem's agents as Kiro custom agents in `<project>/.kiro/agents/`, as Markdown files for Kiro IDE 1.0 and Kiro CLI V3. The custom-agents pages, the configuration reference, the sub-agents page, the permissions page, the V3 pages and the changelog were read on 2026-10-27 from the raw Markdown each page serves. Previous 2026-10-24.
- Snapshot note (skills): the adapter now installs skills and command skills at Kiro's own `~/.kiro/skills/` and the rules and templates corpus at `~/.config/apothem/`. The Kiro skills page was read on 2026-10-24.
- Snapshot note: refreshed against `kiro.dev/docs` (steering, MCP configuration, skills, hooks). Steering inclusion modes (`always`, `fileMatch` with `fileMatchPattern`, `manual`, `auto`), `AGENTS.md` support (workspace root and `~/.kiro/steering/`), MCP at `.kiro/settings/mcp.json` and `~/.kiro/settings/mcp.json`, and agent files in `.kiro/agents` are confirmed. Previous 2026-06-25.
- Adapter source: `src/apothem/harnesses/kiro/`
- Evidence level: vendor-doc pinned (living docs; no-immutable-source exception). No vendor-native UI claim is made here.
- Vendor doc URL: <https://kiro.dev/docs/steering/>
- Canonical filename: `.kiro/steering/apothem-rules.md`

## Official Surface Refresh

- Steering: `.kiro/steering/*.md` (workspace) and `~/.kiro/steering/`
  (global), Markdown with optional front matter controlling inclusion
  (`inclusion: always | fileMatch | manual | auto`; `fileMatchPattern` for
  `fileMatch`, description matching for `auto`). The adapter writes only
  `<project>/.kiro/steering/apothem-rules.md` and, for the user's standing
  instructions, `~/.kiro/steering/apothem-user-instructions.md`
  (`lib/harness_instruction_files.py`), both with `inclusion: always`, so it
  never clobbers the operator's foundation files (`product.md`, `tech.md`,
  `structure.md`).
  (Read 2026-11-28.) Global steering applies in the IDE and the CLI, not on Web or
  Mobile. The steering page now says that custom agents do not include steering
  files automatically and must list them in `resources`
  (`file://.kiro/steering/**/*.md`); the configuration reference still says they
  inherit default steering, skills and `AGENTS.md` (see Skills below).
- `AGENTS.md`: Kiro reads `AGENTS.md` at the workspace root and in
  `~/.kiro/steering/`, and (new on the 2026-11-28 read) in subdirectories of the
  workspace, so the registry lists Kiro as a reader of the project
  `AGENTS.md` that the Kimi Code adapter writes. `AGENTS.md` takes no inclusion
  mode and is always included. The Kiro adapter does not write `AGENTS.md`.
- MCP: `.kiro/settings/mcp.json` (workspace) and `~/.kiro/settings/mcp.json`
  (user), plus an agent's own `mcpServers` field (re-read 2026-11-28). Agent
  configs and `mcp.json` hot-reload when saved. Operator-owned; the adapter
  names the surface and authors no entries.
- Web fetch (read 2026-11-28, <https://kiro.dev/docs/tools/> and
  <https://kiro.dev/docs/tools/web/>): the built-in `web_fetch` (fetch and
  extract text from a URL; 10 MB, 30 s, text/HTML only) and `remote_web_search`
  (shown as `web_search`) tools are available on the IDE, CLI, Web and Mobile.
  Enterprise administrators can turn web tools off. `capabilities.yml` records
  `web_fetch: yes`.
- Skills: workspace skills live in `.kiro/skills/` and global skills in
  `~/.kiro/skills/`, each a folder with a required `SKILL.md`; a workspace skill
  wins over a global one. The skills page does not mention `.agents/skills/`. The
  adapter writes Apothem's skills, plus its commands wrapped as skills, to
  `~/.kiro/skills/`, and not to the cross-tool folder (re-read 2026-11-28; global
  skills apply in the IDE and the CLI, not on Web or Mobile). Another tool reads
  this folder: the Devin CLI, and so Windsurf's Devin Local agent, imports
  `.kiro/skills/**/SKILL.md` and `~/.kiro/skills/**/SKILL.md` by default (option
  `read_config_from.kiro`, default `true`; CLI v3000.13.4, 2026-11-16;
  <https://docs.devin.ai/cli/reference/configuration/read-config-from.md#kiro>,
  read 2026-11-29). The registry records `~/.kiro/skills/` as a shared root,
  owner Kiro, reader Windsurf, so the Kiro install note names Windsurf. Whether a custom
  agent sees those skills is a conflict between vendor pages, still present on
  the 2026-11-28 read: the skills page says custom agents load skills only
  through a `skill://` resource, and the steering page now says the same of
  steering files, while the configuration reference says custom agents inherit
  the default resources (steering files, skills and `AGENTS.md`) alongside their
  own, unless the CLI setting `chat.disableInheritingDefaultResources` is true
  (default false). The adapter writes no `resources` key, so the agents it
  installs see the skills and the `apothem-rules.md` steering file only if the
  inheritance reading holds. The skills page also says `$ARGUMENTS`
  substitution into a skill body is CLI-only; in the IDE, text after the slash
  command is passed as extra context.
  TODO(clarify): which of the pages is current for custom agents.
  TODO(clarify): the vendor docs do not say how Kiro treats a `SKILL.md`
  frontmatter key it does not list. The shared emission sets `user-invocable`,
  `disable-model-invocation`, `allowed-tools`, `argument-hint`, and a
  `metadata` map; probe Kiro with the full set before a release and, if it
  rejects extras, change `SHARED_TOPLEVEL_KEYS` in `install_driver_shared.py`.
- Agents, locations (read 2026-10-27, re-read 2026-11-28): a custom agent is `.kiro/agents/<name>.md`
  or `.kiro/agents/<name>.json` in the workspace, or the same under
  `~/.kiro/agents/` for every project. Nested folders are allowed and the agent
  name is the path under the agents folder without its extension. A workspace
  agent wins over a global one of the same name. `kiro-cli agent create` saves to
  the global folder unless `--directory` is given. Global agents reach the IDE and
  the CLI only; Kiro Web and Mobile load project agents for sub-agent delegation
  but cannot select one as the primary session agent. In V3, `KIRO_HOME` moves the global
  folder, and Kiro ignores a value that is relative, a filesystem root, the home
  directory or one of its ancestors. The adapter writes the project folder only,
  one `<name>.md` per Apothem agent, and a same-named file you wrote there is
  backed up before it is replaced. It never writes `~/.kiro/agents/`.
- Agents, format: the Markdown file carries the configuration in YAML frontmatter
  and the agent's system prompt as the body, and the JSON file "supports
  identical fields". The Markdown format and the `permissions`, `excludedTools`,
  `includeMcpJson`, `includePowers` and `welcomeMessage` keys are new in IDE 1.0
  and Kiro CLI V3. Changed on the 2026-11-28 read: V3 is no longer opt-in. Kiro
  CLI 3.0.0 (changelog 2026-11-03, "V3 by Default, Classic and Desktop App
  Retired") makes V3 the default harness for interactive sessions on hosts that
  can run it; existing V2 users answer a first-launch prompt, `kiro-cli --v3`
  starts V3 for one run without saving a default, `kiro-cli --v2` or
  `kiro-cli settings chat.agentEngine v2` returns to V2, and a Linux host whose
  glibc is too old falls back to V2. When V3 starts it upgrades V2-format agent
  configs automatically unless `chat.enableAutoAgentUpgrade` is `false`. The
  adapter targets that surface and writes Markdown only. A
  CLI 2.x JSON profile (`allowedTools`, `toolsSettings`) is skipped by V3 until
  `/upgrade-agent` converts it, so no JSON profile and no 2.x key is written.
- Agent keys: `name` (optional, taken from the file name when absent),
  `description`, `prompt`, `model`, `mcpServers`, `tools`, `excludedTools`,
  `permissions` (`rules` of a capability, `match` patterns and an `effect` of
  `allow`, `ask` or `deny`), `resources` (`file://` and `skill://`), `hooks`,
  `includeMcpJson`, `includePowers` and `welcomeMessage`. In a Markdown agent the
  body is the prompt (re-read 2026-11-28; `includePowers` appears in the
  version table and the examples but not in the field list). The adapter writes
  `name`, `description` and `tools` only.
  It writes no `model` (the value must match a model Kiro's model service
  returns, and an unknown id can fail the first prompt instead of falling back to
  the default), no `permissions` (tool authorization stays at Kiro's defaults),
  no `excludedTools`, `resources`, `mcpServers`, `hooks` or `welcomeMessage`, and
  none of Apothem's `maxTurns`, `version`, `updated` or `portability`.
- Agent tools: `tools` selects which tools the agent sees, with the category tags
  `read`, `write`, `shell`, `web` and `subagent`, `@builtin`, `@mcp`,
  `@<server>`, `@<server>/<tool>` and `*`; `excludedTools` removes tools `tools`
  allows. The adapter turns the source `tools` and `disallowedTools` into one
  `tools` allowlist of tags, written as a flow list the way the vendor example
  writes it (`tools: ["read", "shell"]`): `Read`, `Glob` and `Grep` are `read`;
  `Write`, `Edit`, `MultiEdit` and `NotebookEdit` are `write`; `Bash` and
  `PowerShell` are `shell`; `WebSearch` and `WebFetch` are `web`; `Agent` and
  `Task` are `subagent`. A source tool with no tag (`TodoWrite`, `Monitor`,
  `Artifact`, `TaskCreate`, `TaskUpdate`, an `mcp__` entry) is left out. A tag is
  left out when the source denies any tool it covers, so a restriction is never
  relaxed; a source tool pattern such as `Bash(git status)` has no tag form and is
  left out of a grant (a patterned denial denies the whole tool); a grant that
  loses every tag is written as `tools: []`; a source with denials and no grant
  gets every tag it does not deny; a source with neither writes no `tools` key.
  Of the twelve agents, two carry the `write` tag (mcp-builder and
  refactor-surgeon), seven carry `shell` and three carry `web`.
- Agents, sub-agents (re-read 2026-11-28): the sub-agents page says any custom
  agent can be invoked as a sub-agent on the IDE, the CLI, Web and (changed since
  2026-10-27) Mobile, that the main agent picks
  one by its `description`, and that an agent which spawns sub-agents needs
  `subagent` in `tools` (or `@builtin`). The Built-in tools page adds that the
  `subagent` tag selects per-agent dispatch tools (`subagent/<agent>`), while the
  untagged `invoke_sub_agent` tool, reached through `@builtin` or `*`, can start
  any agent. In CLI V3 and the IDE a sub-agent's tool calls are also checked
  against the parent session's policy. The registry therefore records
  `sub_agent_dispatch` as native. No Apothem agent grants `Agent`, so none is
  given the `subagent` tag.
- Agents, workspace trust: in Kiro CLI 2.33 and later (changelog 2026-10-20), an
  interactive V3 session asks "Trust this workspace?" before it loads the folder's
  hooks, agents, MCP servers, steering and workflows. `--no-interactive` and V1/V2
  sessions are not gated, and 2.34 adds `--trust-workspace` for one launch. The
  permissions page states the same for workspace agents in general: until the
  workspace is trusted, Kiro does not load its custom agents, steering files, MCP
  configuration or skills (re-read 2026-11-28). A freshly installed
  project agent is therefore inactive until the operator trusts the folder. A
  saved agent file reloads without a restart (MCP configuration page, re-read
  2026-11-28).
- Agents, other roots (re-read 2026-11-28): the configuration page lists `~/.kiro/agents/` and
  `.kiro/agents/` as Kiro's agent folders and documents no read of
  `~/.claude/agents/`, `.agents/agents/` or another vendor's agent folder. That
  absence is inferred from the file-path table, not stated, so the registry does
  not list Kiro as a reader of any shared agents root.
- No release shipped an agents entry for this harness (checked v1.0.1 to
  v1.4.0), so there is nothing to retire and the manifest's `stale-sweep` list
  stays empty.
- Agent tool categories (read 2026-10-28, re-read 2026-11-28 with the same
  table): the Built-in tools page, which the
  configuration reference names as the authority on category membership, lists
  under "Configuring tool access" what each tag commonly includes. `read` is
  `read_file`, `list_directory`, `file_search`, `grep_search`, `code`,
  `tool_search` (V2) and `introspect`; `write` is `fs_write`, `fs_append`,
  `str_replace`, `delete_file` and `code`; `shell` is `execute_bash` or
  `execute_pwsh` and, on IDE clients, the process-control tools; `web` is
  `web_fetch` and `remote_web_search`; `subagent` is the per-agent dispatch
  tools. The same page names `file_search` as the CLI 2.x `glob` and
  `grep_search` as the CLI 2.x `grep`, so mapping `Glob` and `Grep` to `read` is
  the vendor's own grouping. The page words the table as mappings that
  "include" those tools, not as a closed list. The adapter's mapping is
  unchanged. A `read` tag also selects `code` (AST-based code analysis) and
  `introspect` (answers questions about Kiro's own features from its docs), and
  `code` appears under `write` as well.
  The 2026-11-28 read adds that `code` is a CLI-only tool (the IDE has the
  editor-native `read_code` instead).
- `code` tool edits (read 2026-11-28, <https://kiro.dev/docs/tools/code-intelligence/>):
  the code-intelligence page documents a "Pattern rewrite (AST)" operation and
  LSP rename and format, and says a rename or format asks before each file it
  changes. So on the CLI the `code` tool can change files, and the `read` tag
  selects it.
- TODO(clarify): whether a `code` pattern rewrite asks before it writes, as a
  rename or format does; the page states the per-file prompt for rename and
  format only. Until that is known, a Kiro agent the adapter gives `read` but not
  `write` may reach an AST rewrite on the CLI.
- TODO(clarify): what an omitted `tools` key selects, and how Kiro reads
  `tools: []`. The adapter writes `[]` only for a source grant that loses every
  tag (no agent in the corpus does), so that the agent is not given every tool.
- TODO(clarify): whether CLI 2.x loads a V3 Markdown agent. The 2.x reference says
  only that the Markdown format was added in V3 (re-read 2026-11-28). Since CLI
  3.0.0 this matters only to an operator who stays on the V2 harness.
- TODO(clarify): whether the global folder `~/.kiro/agents/` is gated by
  workspace trust; the docs describe only workspace configuration as gated.
- TODO(clarify): the frontmatter keys the docs mark required beyond the optional
  `name`, and how Kiro treats a key it does not list.
- The vendor also documents specs (`.kiro/specs/`) and Kiro powers. The adapter
  authors neither. It does author a hook (next section).

## Hooks

Re-read 2026-11-28 (<https://kiro.dev/docs/hooks/>, <https://kiro.dev/docs/hooks/types/>,
<https://kiro.dev/docs/hooks/actions/>, <https://kiro.dev/docs/cli/v3/hooks-migration/>,
the IDE 1.0 hooks page and the permissions page), each from its raw Markdown.
Previous reads 2026-10-28 and 2026-10-27.

- Files: a project hook file is `<project>/.kiro/hooks/<id>.json`; "any `.json`
  filename works" and one file may hold several hooks. Hooks "activate
  automatically when a session starts", with no registration step. Kiro CLI V3
  also loads global hooks from `~/.kiro/hooks/`, and global and workspace hooks
  run alongside each other; the hooks page names only CLI V3 for that folder,
  while the configuration-scopes page lists `~/.kiro/hooks/` as the global hooks
  path with no surface qualifier. An agent profile may also carry an inline
  `hooks` array (CLI V3). Changed on the 2026-11-28 read: Kiro Web now runs
  hooks, on the Prompt Submit, Agent Stop, Session Start, Pre Tool Use and Post
  Tool Use triggers, and Web and Mobile read the project's `.kiro/hooks/`;
  Mobile does not run or manage hooks. A Web session runs in a cloud sandbox
  that has neither this machine's interpreter path nor the gitignored
  `.apothem/support/` tree, so there the Apothem SessionStart command fails (Web does
  not run the compaction triggers). The adapter writes one file, `apothem.json`,
  and never `~/.kiro/hooks/`.
- Schema (version `v1`): `{"version": "v1", "hooks": [{"name": ...,
  "description": ..., "trigger": ..., "matcher": ..., "action": {"type":
  "command", "command": ...}, "timeout": ..., "enabled": ...}]}`. `version`,
  `hooks`, `name`, `trigger` and `action.type` are required; `matcher` defaults to
  always-match; `action.type` is `command` or `agent` (an agent action injects a
  prompt and cannot block); `timeout` is in seconds (default 60, `0` disables it)
  and applies to command actions; `enabled` defaults to true; `confirm` is for
  Stop command hooks (now with an optional `confirmCommand`). The schema table
  is unchanged on the 2026-11-28 read. The adapter writes `name`, `description`,
  `trigger`, `action` and `timeout`.
- Triggers: `SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PostToolUse`,
  `PostFileCreate`, `PostFileSave`, `PostFileDelete`, `PreTaskExec`,
  `PostTaskExec` and `Stop`, plus `SessionEnd` in CLI V3 only. Added since
  2026-10-28 (hook-types page and changelog, read 2026-11-28): `SubagentStop`
  (CLI V3), `PreCompact` and `PostCompact` (IDE, and CLI V3 from 3.1.0),
  `PermissionRequest` (IDE 1.4.236 and CLI 3.4.0 and later, command actions
  only) and `Manual` (listed by CLI V3, creatable on Web). `SessionStart` runs in
  the IDE, CLI V3 and Web. The vendor says to
  use the PascalCase names in a standalone file; CLI 2.x spellings such as
  `agentSpawn` are accepted as compatibility input (V3 treats `AgentSpawn` and
  `agentSpawn` as `SessionStart`). The `matcher` of a `SessionStart` hook is not
  evaluated: on the 2026-11-28 read that statement survives only in the CLI 2.x
  reference's `agentSpawn` row (the migration page dropped its trigger table and
  the hook-types page says nothing about a SessionStart matcher). The adapter
  writes no `matcher`, so the point does not affect it.
- New hook outputs (read 2026-11-28): a `PreCompact` command's stdout is added to
  the context in CLI V3 (up to 3,000 characters; the IDE hands it to the
  summarizer), a `PostCompact` hook's output is added to the conversation after
  compaction, a CLI 3.4.0 `PreToolUse` hook can print a structured
  `permissionDecision` and `updatedInput`, and in CLI 3.6 and later hook output
  over 3,000 characters is saved to a file and truncated in the context.
- Command contract: a command action "runs a shell command in your project
  root" and receives the event as JSON on stdin (`hook_event_name`, `cwd`,
  `session_id`; tool events add `tool_name` and `tool_input`, PostToolUse adds
  `tool_response`, UserPromptSubmit adds `prompt`). Exit 0 succeeds and stdout
  joins the agent's context for SessionStart and UserPromptSubmit (and, see
  above, the compaction triggers); exit 2 blocks PreToolUse and PreTaskExec
  (stderr goes back to the model); any other code shows a warning and the run
  goes on. Re-read 2026-11-28: the actions page now splits by surface. Its CLI
  text keeps that rule and adds that a CLI V3 UserPromptSubmit hook cannot block
  the prompt; its IDE text says exit 0 adds stdout to the context with no trigger
  restriction, and any non-zero exit sends stderr to the agent and blocks a
  PreToolUse or Prompt Submit hook.
- Why SessionStart and PostCompact: a PreToolUse or PostToolUse hook's stdout is
  ignored, so the write, edit and shell guards would run on every tool call and
  deliver nothing. UserPromptSubmit does deliver stdout, but Apothem has no
  handler for it that is worth a process start on every prompt. Since
  2026-11-29 the adapter also registers `PostCompact`, with the
  `postcompact` message (the read sequence that restores the working state from
  files, about 1,200 characters, under the CLI's 3,000-character cap): the
  hook-types page (<https://kiro.dev/docs/hooks/types.md>, read 2026-11-29)
  says "The Hook's output is added to the conversation, so the agent keeps
  details the summary left out", in the IDE from 1.4.121 and in CLI V3 from
  3.1.0, and the trigger takes no matcher. The trigger name in the hook file is
  `PostCompact`, the PascalCase name the same page gives for CLI 3.1.0; the
  hooks page says a hook file's `trigger` takes the PascalCase names that page
  lists. `PreCompact` is not registered: at exit 0 "In the IDE, Kiro gives the
  command's standard output to the summarizer as guidance. In CLI V3, STDOUT is
  added to the agent's context", and compaction then goes on, so the model gets
  no turn to act on Apothem's pre-compaction protocol (externalize state to
  files first). The `kiro` contract delivers `PostCompact` as plain text: the
  dispatcher's PostCompact envelope carries the message as `systemMessage`,
  which the contract hands to Kiro as stdout. Kiro Web does not fire the
  trigger. Kiro releases before IDE 1.4.121 and CLI 3.1.0 are expected not to
  fire it either, but no source read says how an older loader treats a
  `trigger` value it does not know. TODO(clarify): whether Kiro releases before
  IDE 1.4.121 / CLI 3.1.0 skip an unknown trigger entry or reject the hook
  file; if they reject the file, the `PostCompact` entry also stops
  `SessionStart` from loading there, so check on an older CLI. TODO(clarify): the IDE
  hook editor shows the trigger as "Post Compaction"; the page does not spell
  the IDE's file name for it, so a probe in the IDE confirms that `PostCompact`
  in a hook file fires there too. The dispatcher never blocks and never uses
  exit 2 or a Stop decision.
- Timeout: the schema table, the migration examples, the IDE 1.0 reference and
  the IDE text of the actions page give seconds with a 60-second default (`0`
  disables it). As re-read on 2026-11-28, the CLI text of the same actions page
  names `timeout_ms` (default 30,000) and `cache_ttl_seconds` again, which no
  schema table defines. The adapter writes `timeout` only, set to 30, which is
  also the `timeout_ms` default, so either reading gives 30 seconds.
- Workspace trust (re-read 2026-11-28): in Kiro CLI 2.33 and later, an
  interactive V3 session shows
  "Trust this workspace?" before it loads the folder's hooks, agents, MCP servers,
  steering, workflows and language server configuration. `--no-interactive` and
  V1/V2 sessions are not gated, and
  2.34 adds `--trust-workspace` for one launch. The install prints that step as an
  advisory. A session of the agent itself cannot write the hooks or agents folder
  without a prompt, in a trusted workspace too (the permissions page), which does
  not apply to the installer.
- Files the adapter writes: the dispatcher tree at
  `<project>/.apothem/support/kiro/hooks/` (Apothem-owned; the project's
  `.gitignore` snippet ignores `.apothem/support/`) and the hook file
  `<project>/.kiro/hooks/apothem.json` (the `native_hooks` mode, Apothem-owned).
  An uninstall removes only the hooks whose command runs the Apothem dispatcher (the `.apothem/support/<harness>/hooks/dispatch.py` path with a `--contract` argument, read from the command text alone, so the project path it was written under does not matter and an operator's own `hooks/dispatch.py` or `python -m apothem.conformity.gate` is never taken for Apothem's), with or without an install record, deletes the file when
  nothing else is in it, and leaves the operator's own hook files untouched. An
  update keeps an `enabled` flag the operator set on Apothem's hook (Kiro's field
  table: "Set `false` to skip the hook without deleting it (default: `true`)",
  read 2026-10-28), matched by `name`; every other field, `timeout` included, is
  refreshed because an edited value cannot be told from an earlier release's. An uninstall that finds the file unreadable (comments, trailing commas) while it still names the dispatcher leaves it as it is and reports the entry as skipped, with the reason, instead of a success. `verify` requires the file to hold at least one such entry. A project or interpreter path holding `$`, a backtick, a double quote, a backslash or a control character is refused at install (the plan validation reports it before anything is written): one escape rule cannot serve `sh`, Git Bash and PowerShell, and inside the quoted command such a path runs a different file. The
  tree is nested under `kiro/` so that another project-scope hook adapter's
  uninstall cannot remove this dispatcher.
- Committed file: the command names an absolute interpreter and project path,
  which are machine-specific, in a folder a project can share through version
  control, and the dispatcher sits
  under the gitignored `.apothem/support/`. On a machine without that path the hook
  fails; Kiro shows a warning for a non-zero exit and the session goes on.
- TODO(clarify): the shell Kiro runs a command action in on Windows is not
  documented (re-read 2026-11-28; the built-in shell tool is `execute_pwsh` on
  Windows, which says nothing about hook commands). The command is written for
  sh and cmd.exe, with a quoted program path; PowerShell would need a call
  operator in front of it.
- TODO(clarify): the Session Start section of the hook-types page gives no
  payload or output rule; the rule that stdout joins the context is from the
  actions page and the page's Agent Spawn section, which V3 maps to SessionStart.
- TODO(clarify): whether the global `~/.kiro/hooks/` is gated by workspace trust,
  and whether the IDE reads it (the hooks page and the configuration-scopes page
  still differ on the 2026-11-28 read).
- TODO(clarify): what a Web session shows when a SessionStart command fails; the
  exit-code rules on the actions page are given for the IDE and the CLI only.
- TODO(clarify): the stdin fields of the file-change triggers are not documented
  (not used).
- TODO(clarify): the IDE 1.0 hooks page lists a shorter schema table (no
  `description`, `timeout` or `enabled`), while the IDE reference lists those as
  v1 fields; the adapter writes the keys the main hooks page lists (unchanged on
  the 2026-11-28 read).

## Tool Presence Signals

- Executable: `kiro-cli`. `apothem install` looks for it on PATH, then for the IDE's folder, then for `~/.kiro`.
- IDE folder: on Windows `%LOCALAPPDATA%\Programs\Kiro` (user installer) or `C:\Program Files\Kiro` (system installer). The probe checks the user installer's folder.
- Limit: the page says "Applications" for macOS without a bundle name and gives no path for the Linux packages, and the system installer's folder is not checked, so an IDE-only install there that has never run is not detected.
- Evidence: <https://kiro.dev/docs/getting-started/installation/>, read 2026-12-23.

## Browser and Computer Use

- Capability: `computer_use` = browser **via-mcp**, desktop **via-mcp**.
  The backing dimension for `rules/tool-use-discipline.md` §4 (the most
  direct tool first; desktop control only where nothing else reaches).
- Browser and desktop, via MCP: the built-in tool catalog lists web search and fetch but no browser or desktop tool for the IDE or the CLI; an MCP server in `.kiro/settings/mcp.json` can add one.
- Evidence: <https://kiro.dev/docs/tools/> (living docs, no-immutable-source exception), read 2026-12-22.

## Vendor Sources

Every page below was re-read on 2026-11-28 from the raw Markdown it serves (the
page URL with `.md` appended). The date in brackets is the earlier read.

- <https://kiro.dev/docs/steering/> (steering, inclusion modes, `AGENTS.md` at the root, in `~/.kiro/steering/` and in subdirectories; custom agents need `resources` for steering; earlier 2026-10-03)
- <https://kiro.dev/docs/mcp/> (MCP overview; earlier 2026-10-03)
- <https://kiro.dev/docs/mcp/configuration/> (`mcp.json` locations, hot-reload of `.kiro/agents` and `mcp.json`; earlier 2026-10-27)
- <https://kiro.dev/docs/skills/> (skills, `skill://` for custom agents, `$ARGUMENTS` CLI-only; earlier 2026-10-24)
- <https://kiro.dev/docs/hooks/> (hook files, the v1 schema, activation, global hooks, Web runs five triggers; earlier 2026-10-28)
- <https://kiro.dev/docs/hooks/types/> (triggers by surface, including `SubagentStop`, `PreCompact`, `PostCompact`, `PermissionRequest`, `Manual`; exit codes; matchers; earlier 2026-10-28)
- <https://kiro.dev/docs/hooks/actions/> (command actions; the IDE text: exit 0 adds stdout, 60-second default; the CLI text: "STDOUT is added to context (SessionStart, UserPromptSubmit) or ignored (others)", `timeout_ms` 30,000; earlier 2026-10-28)
- <https://kiro.dev/docs/cli/v3/hooks-migration/> (PascalCase names, the trigger-name table, V3-only triggers; the `SessionStart` "Not evaluated" row is gone; earlier 2026-10-28)
- <https://kiro.dev/docs/ide/whats-new-v1/hooks/> (IDE 1.0 hooks, the shorter schema table and the exit-code rule; earlier 2026-10-27)
- <https://kiro.dev/docs/custom-agents/> (agent folders, the two formats, nesting, precedence, Web and Mobile behavior; earlier 2026-10-27)
- <https://kiro.dev/docs/custom-agents/configuration-reference/> (agent keys, `tools` selectors, `permissions`, the V3 additions, default resources, `model`; earlier 2026-10-27)
- <https://kiro.dev/docs/custom-agents/creating/> (`kiro-cli agent create` and the global default; earlier 2026-10-27)
- <https://kiro.dev/docs/custom-agents/subagents/> (any custom agent as a sub-agent on every surface including Mobile, the `subagent` tool tag; earlier 2026-10-27)
- <https://kiro.dev/docs/tools/> (Built-in tools: category tags, `invoke_sub_agent` untagged, `code` CLI-only, `web_fetch` and `remote_web_search`; earlier 2026-10-28)
- <https://kiro.dev/docs/tools/web/> (web tools on every surface, limits, administrator switch; first read 2026-11-28)
- <https://kiro.dev/docs/tools/code-intelligence/> (the `code` tool's pattern rewrite, rename and format; first read 2026-11-28)
- <https://kiro.dev/docs/cli/v3/> (now "Upgrade from CLI 2.x": V3 is the normal CLI from 3.0.0, automatic agent upgrade; earlier 2026-10-27, when it said V3 was opt-in)
- <https://kiro.dev/docs/cli/agent-harness/> (choosing V3 or V2, `--v3` for one run, the glibc fallback; first read 2026-11-28)
- <https://kiro.dev/docs/cli/v3/agent-config/> (now a "Moved" stub pointing to the configuration reference above; earlier 2026-10-27)
- <https://kiro.dev/docs/cli/2x-reference/> (the Markdown format added in V3, the 2.x `agentSpawn` matcher "Not evaluated"; earlier 2026-10-27)
- <https://kiro.dev/docs/configuration/> (`~/.kiro/agents/`, `.kiro/agents/`, `~/.kiro/hooks/`, `KIRO_HOME`, Web and Mobile project configuration; earlier 2026-10-27)
- <https://kiro.dev/docs/permissions/> (workspace trust before agents, steering, MCP and skills load; always-ask writes to `agents` and `hooks`; earlier 2026-10-27)
- <https://kiro.dev/changelog/> (CLI 2.33.0, 2026-10-20: workspace trust; CLI 3.0.0, 2026-11-03: V3 by default; CLI 3.4 and IDE 1.4.236: Permission Request hooks; CLI 3.6: Subagent Stop hooks; earlier 2026-10-27)

## Usage Signals

- Usage signal: **none usable**, so Apothem registers no [usage pause](https://apothem.ahmedgad.com/docs/reference/hooks/#usage-pause) here; the save-state guidance in `rules/context-management.md` is the fallback.
- What exists: no hook input has a credits, quota or usage field.
- Evidence: <https://kiro.dev/docs/hooks/types/>, read 2026-12-23.

## Discovery Targets

- Discovery target: mcp_servers by 2027-09-15 — re-review whether Apothem should render the profile's MCP inventory into `.kiro/settings/mcp.json` or keep naming it as operator-owned. Decided 2026-11-28: not now. Apothem does not manage MCP servers; users keep their own MCP configuration, and the adapter authors no entries. The date is the re-review, staggered across the pins so they do not all fall due together.

## Long Context and Compaction

- Status: profile-managed, as [the harness contract](../README.md#what-every-pin-shares) describes.
- Vendor compaction: automatic near the model's limit, at 80% by default in the CLI, which also has `/compact`; the IDE has no manual command. Evidence: <https://kiro.dev/docs/compaction.md>, read 2026-12-25.
- Vendor memory: kept on the machine per user account, not per project; off by default in the IDE. Steering is a separate surface. Evidence: <https://kiro.dev/docs/memory.md>, read 2026-12-25.
- Model, effort and planning controls: in `src/apothem/lib/harness_model_controls.py`. Evidence: <https://kiro.dev/docs/models.md>, <https://kiro.dev/docs/models/effort.md>, <https://kiro.dev/docs/custom-agents/configuration-reference.md> and <https://kiro.dev/docs/custom-agents/subagents.md>, read 2026-12-26.

## Large-Codebase Practice Projection

- Layered context: declared in `capabilities.yml` under `layered_context_surface`; no vendor-native hierarchy is claimed beyond the adapter's documented file/template surface. Kiro steering inclusion modes (`always`, `fileMatch`, `manual`) are the vendor-native context-scoping mechanism; the adapter ships the `always` mode for its governance surface.
- LSP symbol navigation: `tracked-gap` until a vendor-ratified plugin or tool surface is pinned. Read 2026-11-28: Kiro documents its own LSP-backed code intelligence (the CLI `code` tool, custom servers in `.kiro/settings/lsp.json`; `read_code` in the IDE), which is a vendor surface, not an adapter-owned one; the adapter configures none of it.
- Hook learning capture: routed through the `persistent-conventions-vigilance` artifact-evolution cycle; pass-class hooks stay silent and recurring findings become rule, skill, hook, or documentation updates.

## Plugin-alone Persistence

Kiro exposes **no vendor plugin or extension install surface** that Apothem
ships. The adapter writes a merged steering file at
`<project>/.kiro/steering/apothem-rules.md` (`inclusion: always`), the agents at
`<project>/.kiro/agents/`, the hook file at `<project>/.kiro/hooks/apothem.json`
with its scripts under `<project>/.apothem/support/kiro/hooks/`, the skills at
`~/.kiro/skills/`, and the rules and templates corpus at `~/.config/apothem/`, and
authors no other cohort. There is no standalone-installable bundle; every
artifact requires the full `apothem install --harness kiro --project <path>`
engine run.

| Artifact class | Persists standalone? | Mechanism / limit |
|---|---|---|
| Rules (steering-as-text) | No — requires `apothem install` | The merged `apothem-rules.md` steering file (carrying the embedded behavioral mandates) is written only by the engine into the vendor-native `.kiro/steering/` directory. Nothing persists before that run. |
| Skills and commands | No — requires `apothem install` | The engine writes them as skills to the user-level `~/.kiro/skills/`. Nothing persists before that run. |
| Agents | No — requires `apothem install` | The engine writes them as Markdown custom agents to the project's `.kiro/agents/`. Nothing persists before that run. |
| Hooks | No — requires `apothem install` | The engine writes the dispatcher to `<project>/.apothem/support/kiro/hooks/` and registers SessionStart and PostCompact in `<project>/.kiro/hooks/apothem.json`. Nothing persists before that run, and Kiro CLI V3 loads the hook only after the operator trusts the workspace. |
| Specs / MCP / Settings | No — operator-owned | Kiro documents specs (`.kiro/specs/`); the adapter authors none. `.kiro/settings/mcp.json` (MCP) and the foundation steering files are operator-owned; the adapter authors no entries. |

Kiro documents installable powers, but Apothem ships no Kiro power, so the
files `apothem install` writes are the sole persistence surface.
