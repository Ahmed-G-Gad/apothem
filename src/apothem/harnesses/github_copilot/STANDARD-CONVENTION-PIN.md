# GitHub Copilot Standard Convention Pin

## Snapshot

- Snapshot date: 2026-12-27
- Snapshot note (2026-12-27, Copilot CLI 1.0.129, the latest release): the hooks reference, the CLI command, plugin and configuration-folder references, the custom-agents reference, the computer use and browser use pages, the plugin marketplace pages and the VS Code hooks, Local hooks, custom agent and plugin pages were read, and the CLI was run without an account on what the adapter writes (local JSON-RPC calls and `copilot help`). Run facts: all 72 skills and 12 agents load with no warning; the three hooks load only once the folder is trusted; a shell command that exits non-zero is a successful tool call; `x.agent.md` wins over `x.md`. Changes: the desktop value of `computer_use`, folder trust, the exit code in a shell result, what the Local agent does with the hook file, and the Claude Code marketplace that Copilot CLI also reads.
- Snapshot note (2026-12-22): the CLI changelog from 1.0.118 to 1.0.129 (published 2026-12-18) was searched by keyword, and the CLI command reference (<https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference>, its command, skill and custom agent tables) and the CLI add-skills page were read; every other source keeps its 2026-11-28 reading. Changes found: the reference documents the skill keys `argument-hint`, `user-invocable` and `disable-model-invocation` and the order of the agent folders, the CLI warns when skill information does not fit its budget, and trusted workspaces load `.copilot/skills/` and `.copilot/mcp-config.json` (see the agents, skills and MCP entries under Official Surface Refresh).
- Snapshot note (re-read): every page under Vendor Sources was re-read on 2026-11-28, plus the CLI add-skills page and the CLI changelog through 1.0.117 (2026-11-27, raw file). Corrections: the CLI reads more instruction files (user-level `~/.copilot/copilot-instructions.md` and `~/.copilot/instructions/`, `.claude/CLAUDE.md`, `COPILOT_CUSTOM_INSTRUCTIONS_DIRS`) and path-specific files take an `excludeAgent` key; the skills pages document `license` and `allowed-tools` (tools Copilot may use without asking) besides `name` and `description`; agent id clashes now have documented winners (CLI: personal over repository; GitHub: repository over organization over enterprise) and CLI ids of agents in subfolders join the folder with `--`; VS Code's agent reference now names the keys each harness accepts (the Copilot harness does not accept `agents`, `handoffs`, `argument-hint` or `advancedOptions`) and adds `skills`, `strict-tools-list`, `github` and `advancedOptions`; the hooks reference now gives one load order, says which events have no PascalCase alias, and documents `timeout`, `http` and `prompt` entries and managed policies that block repository hooks; VS Code's Local harness is deprecated and is removed in February 2027. Previous 2026-10-28.
- Snapshot note (2026-11-29 follow-ups): the CLI add-skills page, the custom-agents reference and the VS Code custom-agent file reference were read again. `allowed-tools` now maps to the native key in `conversion_losses`, and the two open questions on the cloud agent's unlisted keys and `tools: []` are resolved from the docs (see the agents and skills entries under Official Surface Refresh).
- Snapshot note (hooks): the adapter now registers hooks in `<project>/.github/hooks/apothem.json`. The hooks reference was re-read on 2026-10-28, and the VS Code hooks pages and the Copilot CLI changelog on 2026-10-27. Previous 2026-10-28 (review) and 2026-10-27.
- Snapshot note (review): the tool aliases table of the custom-agents reference was re-read on 2026-10-28 for the `web` and `todo` cloud-agent notes and the `agent` alias. Previous 2026-10-27.
- Snapshot note (agents): the adapter now installs Apothem's agents as custom agent profiles in `<project>/.github/agents/`. The custom-agents reference and how-to pages, the CLI config-directory reference, the VS Code agent pages and the Copilot CLI changelog were read on 2026-10-27 (the changelog from its raw file, whole). Previous 2026-10-24.
- Snapshot note: the adapter now installs skills and command skills at the shared `~/.agents/skills/` and the rules and templates corpus at `~/.config/apothem/`. Refreshed against `docs.github.com/en/copilot`. Corrections: Copilot has user-defined commands (prompt files in `.github/prompts/*.prompt.md`, run as `/name` in Copilot Chat) and repository agent files (`.github/agents/*.agent.md`), and MCP can be configured in a custom agent profile as well as in repository settings, the IDE, and the Copilot CLI. Code review reads instructions from the pull request's head branch and no longer documents a fixed character cap. Previous 2026-06-25.
- Adapter source: `src/apothem/harnesses/github_copilot/`
- Evidence level: vendor-doc pinned (living docs; no-immutable-source exception). No vendor-native UI claim is made here.

## Official Surface Refresh

- Instructions: `.github/copilot-instructions.md` (repository-wide),
  `.github/instructions/*.instructions.md` (path-specific, `applyTo` glob), and
  agent instructions in `AGENTS.md` (the nearest in the tree wins) or a root
  `CLAUDE.md` / `GEMINI.md` (read 2026-11-28). A path-specific file may set
  `excludeAgent` to `"code-review"` or `"cloud-agent"`. The Copilot CLI also
  reads `$HOME/.copilot/copilot-instructions.md` and
  `$HOME/.copilot/instructions/**/*.instructions.md` (under `COPILOT_HOME` when
  set), `.claude/CLAUDE.md` (changelog 1.0.115), and the folders listed in
  `COPILOT_CUSTOM_INSTRUCTIONS_DIRS`, and looks for `AGENTS.md`, `CLAUDE.md` and
  `GEMINI.md` at the repository root, the working directory and the folders
  between. The adapter writes only
  `.github/copilot-instructions.md`. Zed also reads that file when no
  higher-priority instruction file exists, so the block is tool-neutral and the
  registry records Copilot as the file's owner.
- Code review (read 2026-11-28): Copilot reads repository instructions, agent
  instructions, and skills from the pull request's head branch, not the base
  branch; no character cap is documented. GitHub's guidance is that shorter
  instruction files are more likely to be fully processed (about 1,000 lines at
  most), so the adapter puts the operator's profile section first in its block.
- Commands and agents (read 2026-11-28): prompt files (`.github/prompts/*.prompt.md`,
  public preview, VS Code, Visual Studio and JetBrains IDEs only) run as
  `/name` slash commands in Copilot Chat, and custom agents are
  `.github/agents/*.agent.md` profiles. Skills (`.github/skills/<name>/SKILL.md`),
  hooks, and CLI plugins are also documented. The adapter authors no prompt
  file or plugin; it writes the agent profiles described next and the hook file
  described in the hooks section.
- Agent profiles (read 2026-11-28; previous 2026-10-27): the repository folder is
  `.github/agents/<name>.agent.md`; the CLI and VS Code also accept a plain `.md`.
  VS Code also reads `~/.copilot/agents/` for the Copilot harness and the Claude
  format in `.claude/agents/` (workspace) and `~/.claude/agents/` (its Claude
  harness, not the Copilot one); its deprecated Local harness keeps user agents in
  VS Code profile storage.
  The user folder is `~/.copilot/agents/` (`$COPILOT_HOME/agents/` when that is
  set), and organization and enterprise agents live in the `agents/` folder of the
  `.github` or `.github-private` repository. The Copilot CLI also discovers the
  repository's `.claude/agents/` (changelog 1.0.62) and has not loaded `~/.claude/`
  agents since 1.0.36, so the Claude Code adapter's `~/.claude/agents/` does not
  reach Copilot (the registry records Copilot as no reader of it). A file name may
  hold only `.`, `-`, `_`, letters and digits, and the name without `.md` or
  `.agent.md` is the agent's id. In the CLI an agent in a subfolder of an `agents`
  folder gets the folder name joined with `--` (`security/x.agent.md` is
  `security--x`), and a personal agent wins over a repository agent with the same
  id. On GitHub, agents are deduplicated by file name and the lowest level wins:
  repository over organization over enterprise. The CLI warns when a custom agent
  shares a built-in agent's name and does not offer it as a second agent type
  (changelog 1.0.107 to 1.0.111).
- Agent keys: `description` (required, the one key GitHub marks required), `name`
  (defaults to the file name), `target` (`vscode` or `github-copilot`; unset means
  both), `tools`, `model`, `disable-model-invocation`, `user-invocable`, `infer`
  (retired), and `mcp-servers` and `metadata` (neither used in VS Code or other IDE
  agents). Four keys the first reading missed: `include-custom-instructions` (CLI
  1.0.86), `model-policy` (1.0.83), `deferred-tool-loading` (1.0.52) and
  `reasoning-effort` (VS Code, Copilot harness). GitHub's configuration reference
  (re-read 2026-11-28) still lists only the ten keys above. VS Code's agent file
  reference (re-read 2026-11-28) lists, for the Copilot schema, `model-policy`,
  `reasoning-effort`, `hooks`, `skills`, `deferred-tool-loading`,
  `strict-tools-list` (leave out standard required tools the list does not name),
  `include-custom-instructions` and `github` (GitHub MCP `toolsets` and
  `permissions`); `argument-hint`, `agents`, `handoffs` and `advancedOptions` are
  Local-harness keys that the Copilot harness does not accept, and the Local
  harness does not accept `skills` or `mcp-servers`. The cloud agent ignores
  `handoffs` and `argument-hint`. The CLI warns about an unknown key and still
  loads the file (changelog 0.0.415; since 1.0.107 `-p --agent` prints the
  warning on stderr).
- Agent tools: `tools` takes a list or a comma-separated string. Omitted or
  `["*"]` enables every tool, `[]` enables none, and an unrecognized name is ignored.
  There is no deny key. The names are case-insensitive aliases, each covering a
  group: `execute` (Bash, shell, powershell), `read` (Read, NotebookRead), `edit`
  (Edit, MultiEdit, Write, NotebookEdit), `search` (Grep, Glob), `agent`
  (custom-agent, Task), `web` (WebSearch, WebFetch) and `todo` (TodoWrite). MCP
  tools are written `server/tool` or `server/*` (re-read 2026-11-28). The CLI
  gives an agent that declares `search` or `web` the matching tools (changelog
  1.0.107), and 1.0.117 (2026-11-27) adds "explicit tool exposure so custom agents
  can opt in to tools", which no reference page describes yet. The cloud agent
  does not honor `web` and `todo` (still "not currently applicable", re-read
  2026-11-28); the `web` alias covers both WebSearch and WebFetch, so the
  three agents that search the web (citation-auditor, fact-checker,
  research-scout) can read and search files there but can neither search the web
  nor fetch pages. A source tool with a pattern, such as `Bash(git status)`, has
  no alias form: a patterned grant is left out (it is never widened to the whole
  tool's alias) and a patterned denial drops the alias of the whole tool.
- Agents the adapter writes: one `<name>.agent.md` per Apothem agent in
  `<project>/.github/agents/`, with `name`, `description` and `tools` as a flow
  list of aliases, for example `tools: ["read", "search", "execute"]`. Because
  Copilot has no deny key, the source `tools` minus `disallowedTools` is compiled
  into the allowlist: an alias is left out when the source denies any tool it
  covers (a grant of `Write` with `Edit` denied loses `edit`), a source tool with
  no alias (Monitor, an `mcp__` entry) is left out, and a grant that loses every
  alias is written as `tools: []`, never omitted. No `model`, `target`,
  `disable-model-invocation`, `user-invocable`, `mcp-servers`, `metadata` or VS Code
  key is written, nor `maxTurns`, `version`, `updated` or `portability`. A
  same-named `.agent.md` you wrote there is backed up before it is replaced. The
  adapter never writes `.agents/agents/`, `~/.copilot/agents/` or the Claude Code
  agents folder; `~/.copilot/agents/` is a possible user-level follow-up, because
  the adapter is project scope.
- Committed folder: `.github/agents/` is part of the repository. Teammates and the
  cloud coding agent read the same files, unlike the skills in
  `~/.agents/skills/`, which stay on the machine.
- Agent folder order in the CLI (read 2026-12-22, <https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference>): the
  first agent loaded with an id wins, from `~/.copilot/agents/`, then
  `.github/agents/`, then `.claude/agents/`, then folders added with
  `--add-dir`, plugins, and organization or enterprise agents. The two project
  folders are read from the working directory up to the Git root.
- Two files with the same name in the CLI (`copilot help agents`, 1.0.129,
  2026-12-27): `x.md` and `x.agent.md` are one agent, the `name` field does not
  count, and the first file found wins. In a run with both in `.github/agents/`,
  `x.agent.md` won.
- TODO(clarify): which project folder the cloud agent and VS Code prefer, and
  which of `x.md` and `x.agent.md` they use.
- Resolved 2026-11-29 (unlisted keys): the adapter writes only `name`,
  `description` and `tools`, three keys the custom-agents reference lists
  (<https://docs.github.com/en/copilot/reference/custom-agents-configuration>,
  read 2026-11-29), so how the cloud agent treats a key it does not list does not
  affect the install. The reference states the handling for two listed keys only
  (`argument-hint` and `handoffs` "are ignored to ensure compatibility" on
  GitHub.com) and nothing for unknown keys; the CLI warns on them (changelog
  0.0.415). Where the cloud agent reads profiles from is answered by the
  create-custom-agents page (`.github/agents/` in the repository) and the
  reference's repository, organization and enterprise levels, with a repository
  agent taking precedence over an organization one and that over an enterprise
  one.
- Resolved 2026-11-29 (`tools: []`): the custom-agents reference says "Use an
  empty list (`tools: []`) to disable all tools for the agent" and, in its tools
  processing section, "An empty tools list (`tools: []`) disables all tools".
  The VS Code custom-agent file reference (read 2026-11-29) says Copilot
  "supports custom agent configuration through its runtime", that tool names
  "depend on the harness", and that VS Code "doesn't forward"
  `strict-tools-list` when it converts an agent, so the runtime rule above is the
  one that applies and `strict-tools-list` does not reach it. The adapter writes
  `tools: []` only for an agent that loses every alias, and no Apothem agent does
  today. The CLI's 1.0.117 entry ("Add explicit tool exposure so custom agents
  can opt in to tools") names no key and no change to an empty list; TODO(clarify):
  re-read the reference when the CLI documents that option.
- Skills: the agent-skills page lists `~/.agents/skills/` among the personal
  skill locations, so the adapter writes Apothem's skills, plus its commands
  wrapped as skills, to that one user-level copy shared with Codex, Grok Build,
  Windsurf, and Zed. The folder is on the machine: the cloud agent and code review
  on GitHub run elsewhere and do not see it (the repository's own `.github/skills/`
  is what they read), so the instructions block carries the disciplines in full.
  Read 2026-11-28: the project folders are `.github/skills`, `.claude/skills` and
  `.agents/skills`, the personal ones `~/.copilot/skills` and `~/.agents/skills`
  (cloud sandbox sessions take personal skills from `.copilot/skills` in the
  dotfiles repository). From 1.0.129 the CLI also loads `.copilot/skills/` in a
  trusted workspace (<https://github.com/github/copilot-cli/releases/tag/v1.0.129>,
  read 2026-12-22; the reference's table of skill locations does not list it).
  The CLI add-skills page
  (<https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills>,
  re-read 2026-12-22) documents `name` and `description` (required) and
  `license` and `allowed-tools` (optional); "you can use the `allowed-tools`
  field to list the tools Copilot may use without asking for confirmation each
  time", a tool not listed is prompted for, and "In Copilot CLI, omitting a tool
  from `allowed-tools` does not guarantee a permission prompt". That is Claude
  Code's meaning of the key, so `conversion_losses` maps `allowed-tools` to the
  native key: the shared emission already writes it top-level, unchanged, as a
  string (the page's own example is `allowed-tools: shell`), and Copilot runs the
  tools a skill lists without asking. The Apothem lists hold read-only tools in
  Claude Code names (`Read, Glob, Grep`, with `WebSearch`, `Agent`, task tools,
  and in one skill `Bash(git status *)`-style patterns). TODO(clarify): the page
  names only `shell` and `bash` as values and does not say how Copilot matches
  Claude Code names; the custom-agents reference maps `Read`, `Grep`, `Glob`,
  `Bash`, `WebSearch` and `Task` to its aliases for an agent's `tools`, case
  insensitively, but says nothing about skills. A name Copilot does not match only
  keeps its normal permission prompt.
  Skill keys in the CLI (read 2026-12-22, <https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference>): the reference
  lists `name`, `description`, `argument-hint` (a hint shown in the skill
  picker), `allowed-tools` (a comma-separated string or a YAML list),
  `user-invocable` (default `true`) and `disable-model-invocation` (default
  `false`; `true` stops the agent from invoking the skill on its own). The shared
  emission writes `argument-hint`, `user-invocable` and
  `disable-model-invocation` top-level with those meanings, so
  `conversion_losses` maps the two a command carries to the native keys.
  The shared emission also writes a `metadata` map, which no Copilot page lists.
  Copilot CLI 1.0.129 loads all 72 installed skills that carry it, with no warning
  and no error (`session.skills.getDiagnostics`, run 2026-12-27).
  TODO(clarify): what VS Code does with a key it does not list. If it rejects one,
  change `SHARED_TOPLEVEL_KEYS` in `install_driver_shared.py`.
- Skill budget in the CLI (read 2026-12-22,
  <https://github.com/github/copilot-cli/releases/tag/v1.0.123>): from 1.0.123
  Copilot CLI warns when skill information is shortened or omitted because it
  exceeds the prompt budget, and `SKILL_CHAR_BUDGET` adjusts the limit. No page
  read gives the default.
- MCP (re-read 2026-11-28): configured in repository settings for the cloud agent,
  in IDE configuration, in the Copilot CLI (`~/.copilot/mcp-config.json`, and from 1.0.129
  `.copilot/mcp-config.json` in a trusted workspace), or in a
  custom agent profile (`mcp-servers`; VS Code's Copilot schema also has `github`). The adapter
  authors no entries, so `capabilities.yml` `mcp_servers` stays `[]`.

## Hooks

Re-read 2026-11-28 (<https://docs.github.com/en/copilot/reference/hooks-reference>,
the VS Code hooks pages, and the CLI changelog through 1.0.117); previous
2026-10-28 and 2026-10-27.

- Harnesses: VS Code's hooks page says VS Code, the GitHub Copilot app and the
  Copilot CLI share the Copilot harness and its hook format, and lists the
  Copilot events `sessionStart`, `userPromptSubmitted`, `preToolUse`,
  `postToolUse`, `preCompact`, `subagentStart`, `subagentStop`, `agentStop` and
  `sessionEnd`. VS Code's Local harness is deprecated and is removed in February
  2027; its `chat.hookFilesLocations` and `chat.useClaudeHooks` settings do not
  configure the Copilot harness.
- Trust: repository hooks run only in a folder the user has trusted, in the CLI and
  in VS Code's Copilot sessions
  (<https://code.visualstudio.com/docs/agent-customization/hooks>, and
  `copilot help hooks` of 1.0.129). In an untrusted folder `hooks.discover` returns
  none of the adapter's three entries and gives no error; once the folder is
  trusted it returns all three. A non-interactive run (`-p` or piped input) in a
  folder that is not trusted loads them with `--trust-folder` or
  `GITHUB_COPILOT_PROMPT_MODE_REPO_HOOKS=true` (CLI command reference). Read and
  run 2026-12-27.

- Files: `.github/hooks/*.json` at the repository root, read by the Copilot CLI,
  the cloud agent and VS Code; the cloud agent reads no other source by default.
  The CLI also reads `~/.copilot/hooks/*.json` (`$COPILOT_HOME/hooks/`), an inline
  `hooks` field in `.github/copilot/settings.json`, its `settings.local.json` and
  `~/.copilot/settings.json`, the repository's `.claude/settings.json` and
  `.claude/settings.local.json`, plugin `hooks.json` files, and machine-wide
  policy files. Entries for one event from all sources all run. The CLI load
  order is now stated once: policy files, `.github/hooks/*.json`, user hook
  files, the repository inline `hooks` fields, `~/.copilot/settings.json`, then
  plugins. Policy hooks ignore `disableAllHooks`. A managed
  `strictPluginOnlyCustomization` (or a list naming `"hooks"`) blocks standalone
  repository and user hooks, and `allowManagedHooksOnly: true` runs only
  enterprise-managed and required plugin hooks (CLI only); under either policy
  the Apothem file does not run. The CLI now reports an unreadable or invalid
  `.github/hooks` file or entry with the file and the reason (changelog 1.0.107),
  and loads files saved with a UTF-8 byte-order mark. The adapter writes one file,
  `.github/hooks/apothem.json`, and never a user folder.
- Schema: `{"version": 1, "hooks": {"<event>": [<entry>, ...]}}`, with an
  optional `disableAllHooks` that skips that one file. A command entry is
  `{"type": "command", "bash": ..., "powershell": ..., "command": ...,
  "cwd": ..., "env": ..., "timeoutSec": ..., "matcher": ...}`; `command` is a
  cross-platform fallback copied to `bash` and `powershell` when those are absent,
  `timeoutSec` defaults to 30 (`timeout` is an alias used only when `timeoutSec` is
  absent), `type` defaults to `command`, and `exec` with `args` is CLI-only. Two
  other entry types exist: `http` (`url`, `headers`, `allowedEnvVars`; `https://`
  required for `preToolUse` and `permissionRequest`) and `prompt` (`sessionStart`
  only). A malformed item in a hooks-folder file is dropped alone; invalid JSON, a
  bad `version` or a non-array event list rejects the file.
  The agent-scoped `hooks` of a custom agent's frontmatter use a different entry
  schema (`command`, `windows`, `linux`, `osx`) and are CLI-only; the adapter
  writes none. VS Code's Local harness has its own contract (the "Legacy Local
  hooks reference", read 2026-12-27). It accepts the camelCase event names, a
  numeric `version`, `bash` and `powershell`, and `timeoutSec`, so it runs the
  `sessionStart` and `postToolUse` entries of this file. It takes context from
  `hookSpecificOutput.additionalContext` and drops the top-level
  `additionalContext` that the Copilot harness reads, and it has no
  `postToolUseFailure`. The adapter writes nothing for it, because Local goes away
  in February 2027.
- Events: fourteen camelCase names (`sessionStart`, `sessionEnd`,
  `userPromptSubmitted`, `userPromptTransformed`, `preToolUse`, `postToolUse`,
  `postToolUseFailure`, `agentStop`, `subagentStart`, `subagentStop`,
  `errorOccurred`, `preCompact`, `permissionRequest`, `notification`) and
  PascalCase spellings of most of them (`agentStop` is `Stop` and
  `userPromptSubmitted` is `UserPromptSubmit`). A PascalCase name switches the
  stdin to VS Code's snake_case form and Claude's tool names. `subagentStart` and
  `userPromptTransformed` have no documented alias, and `Notification` appears only
  as a payload's `hook_event_name`, not as a configuration alias. `notification`
  and `permissionRequest` are CLI-only; the cloud agent fires `preCompact` only
  with `trigger: "auto"`.
- Command contract (camelCase events): one JSON object on stdin with `sessionId`,
  `timestamp` (Unix ms) and `cwd`; `sessionStart` adds `source` and
  `initialPrompt` (`source` is `startup`, `resume` or `new`), `preToolUse` adds
  `toolName` and `toolArgs`, `postToolUse` adds `toolArgs` and `toolResult`,
  and `postToolUseFailure` adds `toolName`, `toolArgs` and `error` (a string; read
  2026-12-23). Stdout
  is at most one JSON decision object (single-line `{"type":"progress"}` lines
  aside); empty or invalid output means no output, and a `null`
  `additionalContext` is absent. Only `additionalContext` is consumed for
  `sessionStart`, and `postToolUse` reads `additionalContext` (appended to the tool
  result the model sees, joined with blank lines, at most 10 KB) and
  `modifiedResult`. `preToolUse` reads only `permissionDecision`,
  `permissionDecisionReason` and `modifiedArgs`. Exit 0 succeeds; exit 2 is a
  warning, and a denial only for `preToolUse` and `permissionRequest`; any other
  non-zero code is logged and fail-open, except `preToolUse`, which denies. A
  timeout kills the hook and fails open for every event.
- `postToolUseFailure` fires after a tool completes with a failure, in the CLI and
  the cloud agent. Its `additionalContext` gives the model recovery guidance, and
  exit 2 appends the hook's stdout to the failure the agent sees (read 2026-12-23).
- A shell command that exits non-zero is not such a failure (CLI 1.0.129, run
  2026-12-27 with a recording hook). `echo boom; exit 3` fires `postToolUse` with
  `resultType` `success`, and only the last line of `textResultForLlm` names the
  code: `<shellId: 0 completed with exit code 3>`. The contract in
  `src/apothem/hooks/lib/vendor_contract.py` reads the code from that line, so the
  call is recorded as failed. Viewing a path that does not exist fires
  `postToolUseFailure`.
- Why `sessionStart`, `postToolUse` and `postToolUseFailure`: those are the events
  whose `additionalContext` reaches the model. A `preToolUse` guard that speaks through
  `additionalContext` would run on every tool call and be ignored, so no guard is
  registered. The adapter registers the bootstrap on `sessionStart` and the
  compaction tracker on `postToolUse`, with no `matcher` (the matcher is compiled as
  `^(?:PATTERN)$` and an invalid one skips the entry), and the failed-call recorder
  on `postToolUseFailure`, which takes no matcher. The dispatcher never emits
  a permission, a decision or a rewritten result, and never exits 2.
- Shells: `bash` runs on macOS and Linux and `powershell` on Windows. The cloud
  agent runs `bash` only and ignores `powershell`. The adapter writes both. The
  `powershell` command is the `bash` command with a leading call operator (`& `),
  which PowerShell needs before a quoted program path; that is PowerShell syntax,
  not vendor text.
- Files the adapter writes: the dispatcher tree at
  `<project>/.apothem/support/github-copilot/hooks/` (Apothem-owned; the project's
  `.gitignore` snippet ignores `.apothem/support/`) and the hook file
  `<project>/.github/hooks/apothem.json` (the `native_hooks` mode, Apothem-owned).
  An uninstall removes only the entries whose command runs the Apothem dispatcher (the `.apothem/support/<harness>/hooks/dispatch.py` path with a `--contract` argument, read from the command text alone, so the project path it was written under does not matter and an operator's own `hooks/dispatch.py` or `python -m apothem.conformity.gate` is never taken for Apothem's), with or without an install record, deletes the file when
  nothing else is in it, and leaves the operator's own hook files untouched. An uninstall that finds the file unreadable (comments, trailing commas) while it still names the dispatcher leaves it as it is and reports the entry as skipped, with the reason, instead of a success. `verify` requires the file to hold at least one such entry. A project or interpreter path holding `$`, a backtick, a double quote, a backslash or a control character is refused at install (the plan validation reports it before anything is written): one escape rule cannot serve `sh`, Git Bash and PowerShell, and inside the quoted command such a path runs a different file. The
  tree is nested under `github-copilot/` so that another project-scope hook
  adapter's uninstall cannot remove this dispatcher.
- Committed file: `.github/hooks/` is part of the repository, and the cloud agent
  and teammates read the same file. The commands name an absolute interpreter and
  project path of the machine that ran the install, and the dispatcher sits under
  the gitignored `.apothem/support/`. Anywhere else the command finds nothing to run; for
  these events Copilot logs the failure and the run goes on.
- TODO(clarify): whether Copilot reads `additionalContext` from the output of a
  PascalCase event. The reference states the output field names only for
  `agentStop`, so the adapter registers the camelCase names, whose output fields
  the reference lists.
- Resolved 2026-11-28: the PascalCase aliases (see Events) and the CLI load order
  (see Files) are now documented; because every entry runs, the adapter does not
  depend on the order.

## Web-Fetch / Browser-Retrieval Surface

- Capability: `web_fetch` = **yes**. The backing dimension for
  `rules/authoritative-referencing-access.md §2` step 1 ("a fetch or browser
  capability").
- Vendor-confirmed: GitHub Copilot CLI (the agent-invocable surface, distinct
  from the IDE extension) ships a `web_fetch` tool that retrieves URL content.
  URL permissions apply to it: `--allow-url` pre-approves a domain and
  `--deny-url` denies one. This row reflects the Copilot CLI tool surface; the
  adapter itself materializes only `.github/copilot-instructions.md` and
  authors no tool config.
- Evidence: vendor-doc-url
  <https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/configure-copilot-cli>;
  snapshot-id living docs; retrieved 2026-11-28 (previous 2026-10-19); the page
  still names `web_fetch` and both flags.

## Tool Presence Signals

- Executable: the npm package `@github/copilot` (Copilot CLI) installs the command `copilot` (registry `bin` map; 1.0.129 read 2026-12-22). `apothem install` looks for `copilot` on PATH before `$COPILOT_HOME`.
- Limit: VS Code keeps extensions in `~/.vscode/extensions`, but no page names a Copilot folder in it, so a Copilot install inside VS Code only, with no `copilot` CLI and no `~/.copilot`, is not detected.
- Evidence: <https://registry.npmjs.org/@github%2fcopilot/latest>, read 2026-12-22, and <https://code.visualstudio.com/docs/configure/extensions/extension-marketplace>, read 2026-12-23.

## Browser and Computer Use

- Capability: `computer_use` = browser **built-in**, desktop **built-in**.
  The backing dimension for `rules/tool-use-discipline.md` §4 (the most
  direct tool first; desktop control only where nothing else reaches).
- Browser, built-in in VS Code: Copilot's agent has browser tools for the integrated browser (generally available 2026-07-01), on by default through `workbench.browser.enableChatTools`; the agent sees only pages the user shares. In Copilot CLI the bundled `browser-use` plugin (public preview) is off until the user enables it in `/plugin`, and it needs the GitHub Copilot extension in Chrome or Edge.
- Desktop, built-in: computer use in Copilot CLI and the GitHub Copilot app on macOS, Windows and Linux (public preview; not on musl distributions such as Alpine). It is off in local sessions until the user enables it. `copilot plugin list --json` (1.0.129) shows `computer-use` and `browser-use` with source `builtin` and `enabled` false.
- Evidence: <https://code.visualstudio.com/docs/agents/run/browser-tools> and <https://blog.github.com/changelog/2026-07-01-browser-tools-for-github-copilot-in-vs-code-are-generally-available/>, read 2026-12-22; <https://docs.github.com/en/copilot/concepts/agent-capabilities/agent-powered-workflows-and-operations/computer-use> and <https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/browser-use>, read 2026-12-27 (living docs, no-immutable-source exception).

## Vendor Sources

Every source re-read 2026-11-28 unless a later date is given (previous retrievals 2026-10-02 to 2026-10-28).

- <https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/add-custom-instructions/add-repository-instructions> (instruction files)
- <https://docs.github.com/en/copilot/tutorials/customize-code-review> (code review and instruction length)
- <https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions> (Copilot CLI instructions, including `~/.copilot/` and `.claude/CLAUDE.md`)
- <https://docs.github.com/en/copilot/concepts/customizations/agent-skills> (skills; the folder the adapter writes)
- <https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills> (`SKILL.md` keys `name`, `description`, `license`, `allowed-tools`; added 2026-11-28, re-read 2026-12-22)
- <https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference> (the CLI's slash commands, skill keys and locations, and agent folder order; those tables read 2026-12-22)
- <https://docs.github.com/en/copilot/tutorials/customization-library/prompt-files/your-first-prompt-file> (prompt files)
- <https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/create-custom-agents> (agent profiles in `.github/agents/`, the folder the adapter writes agents to)
- <https://docs.github.com/en/copilot/reference/custom-agents-configuration> (agent keys, `tools` and the tool aliases)
- <https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli> (CLI agent folders and ids)
- <https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference> (`~/.copilot/agents/` and `COPILOT_HOME`)
- <https://raw.githubusercontent.com/github/copilot-cli/main/changelog.md> (custom agents 0.0.353, unknown keys warn 0.0.415, `~/.claude/` agents dropped 1.0.36, `.claude/agents` discovery 1.0.62, `search`/`web` aliases 1.0.107, `.claude/CLAUDE.md` 1.0.115, explicit tool exposure 1.0.117, `SKILL_CHAR_BUDGET` 1.0.123, `.copilot/skills/` and `.copilot/mcp-config.json` 1.0.129; searched 2026-12-22)
- <https://code.visualstudio.com/docs/agent-customization/custom-agents> (VS Code agent folders)
- <https://code.visualstudio.com/docs/agents/reference/custom-agent-file-reference> (VS Code agent keys)
- <https://docs.github.com/en/copilot/reference/hooks-reference> (hook files, the version 1 schema, events, stdin and stdout per event, exit codes, matchers, the cloud agent environment)
- <https://code.visualstudio.com/docs/agent-customization/hooks> (VS Code hook locations and the shared Copilot harness)
- <https://code.visualstudio.com/docs/agents/reference/hooks-reference> (the legacy Local harness contract, not targeted; read 2026-12-27)
- <https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference> (CLI plugin commands, manifests and marketplace files; read 2026-12-27)

## Usage Signals

- Usage signal: **none usable**, so Apothem registers no [usage pause](https://apothem.ahmedgad.com/docs/reference/hooks/#usage-pause) here; the save-state guidance in `rules/context-management.md` is the fallback.
- What exists: no hook input has a quota, premium-request or rate field. The CLI's `statusLine` command gets "session JSON on stdin", whose fields the page does not list; its built-in footer has a `showQuota` item.
- Evidence: <https://docs.github.com/en/copilot/reference/hooks-reference> and <https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference> (its first 200,000 characters), read 2026-12-23.

## Discovery Targets

- None. No capability cell for this harness is discovery-pending.

## Long Context and Compaction

- Status: profile-managed, as [the harness contract](../README.md#what-every-pin-shares) describes.
- Vendor compaction: automatic in Copilot CLI, starting in the background at about 80% of the window, and on request with `/compact`; other clients differ, and the Xcode IDE has none. Evidence: <https://docs.github.com/en/copilot/concepts/prompting-and-context/context-management>, read 2026-12-25.
- Model, effort and planning controls: in `src/apothem/lib/harness_model_controls.py`. Evidence: <https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference>, <https://docs.github.com/en/copilot/concepts/auto-model-selection>, <https://docs.github.com/en/copilot/reference/custom-agents-configuration> and <https://code.visualstudio.com/docs/agents/reference/custom-agent-file-reference>, read 2026-12-26.

## Large-Codebase Practice Projection

- Layered context, LSP navigation and hook learning: the [shared state](../README.md#what-every-pin-shares).

## Plugin-alone Persistence

GitHub Copilot documents skills (`.github/skills/<name>/SKILL.md`), hooks
(`.github/hooks/*.json`), and CLI plugins (`plugin.json`), but **Apothem ships no
Copilot plugin bundle** — the adapter writes a merged file at
`<project>/.github/copilot-instructions.md`, the agents at
`<project>/.github/agents/`, the hook file at
`<project>/.github/hooks/apothem.json` with its scripts under
`<project>/.apothem/support/github-copilot/hooks/`, the skills at
`~/.agents/skills/`, and the rules and templates corpus at `~/.config/apothem/`,
and authors no other cohort. Every artifact in the table needs the full
`apothem install --harness github-copilot --project <path>` engine run.

Copilot CLI also reads `.claude-plugin/marketplace.json` and plugins in Claude Code's
format
(<https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference>,
read 2026-12-27). So `copilot plugin marketplace add ahmed-g-gad/apothem` and
`copilot plugin install apothem@apothem` work, and install the Claude Code edition: 75
skills, 12 agents and its hooks (run with 1.0.129 on a local copy, 2026-12-27). That
edition is written for Claude Code. A `preToolUse` hook that fails denies the tool call
in Copilot, and its guards print text that Copilot does not read there. It is not a
supported route, and together with `apothem install` every skill, agent and session
hook is there twice.

| Artifact class | Persists standalone? | Mechanism / limit |
|---|---|---|
| Rules (instructions-as-text) | No — requires `apothem install` | The merged `copilot-instructions.md` (carrying the embedded behavioral mandates) is written only by the engine into the vendor-native `.github/` directory. Nothing persists before that run. |
| Skills and commands | No — requires `apothem install` | The engine writes them as skills to the user-level `~/.agents/skills/`, one copy shared by every project and every tool that reads that folder. Nothing persists before that run, and GitHub-hosted surfaces do not read it. |
| Agents | No — requires `apothem install` | The engine writes them as custom agent profiles to the project's `.github/agents/`. Nothing persists before that run. |
| Hooks | No — requires `apothem install` | The engine writes the dispatcher to `<project>/.apothem/support/github-copilot/hooks/` and registers sessionStart, postToolUse and postToolUseFailure in `<project>/.github/hooks/apothem.json`. Nothing persists before that run, and the cloud agent cannot run the entries (they name this machine's interpreter). |
| Plugins / prompt files | No — Apothem ships no bundle | Copilot's `plugin.json` and prompt files (`.github/prompts/`) accept these cohorts, but Apothem authors none of them. |
| MCP / Settings | No — operator-owned | MCP lives in repository settings, IDE configuration, the Copilot CLI, or a custom agent profile; the adapter authors no entries (`mcp_servers` stays `[]`). |

Platform note: the vendor plugin surface exists; a plugin made for Copilot does
not. The files `apothem install` writes are the supported persistence surface.
