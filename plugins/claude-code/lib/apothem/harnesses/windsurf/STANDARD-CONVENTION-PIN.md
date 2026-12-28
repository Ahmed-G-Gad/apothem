# Windsurf Standard Convention Pin

## Snapshot

- Snapshot date: 2026-12-27
- Snapshot note (2026-12-27, Devin CLI 3000.18.13 and Devin Desktop 3.18.13): the CLI was run without an account on a copy of what the adapter writes, and the pages on computer use in Devin Local, Adaptive, plugins, the import settings and both changelogs were read. Run facts: `devin doctor` finds no failure and loads all nine subagents, `devin rules list` shows `apothem-rules` as always on, and `devin skills list` loads all 72 skills with no parse error. Changes: the desktop value of `computer_use`, how Devin reads Claude Code's `allowed-tools` and `disable-model-invocation`, `web_search`, Adaptive, and the plugin formats Devin reads. Not run, because it needs an account: the hooks in a live session and a plugin install.
- Snapshot note: every page this pin cites was re-read on 2026-12-26 from the raw Markdown it serves, with both changelogs up to CLI v3000.18.13 and Desktop v3.18.13 (2026-12-25). The Cascade skills, hooks, memories, `AGENTS.md` and MCP addresses redirect to the Customizations page, web search to the Cascade (legacy) page and the Devin Local page to the Overview; the workspace-rules page answers 404.
- Adapter source: `src/apothem/harnesses/windsurf/`
- Evidence level: vendor-doc pinned (living docs at `docs.devin.ai`; no-immutable-source exception). No vendor-native UI claim is made here.

## Official Surface Refresh

- Read 2026-12-26 on `docs.devin.ai` (every cited page). Cascade is retired: "Devin
  Desktop no longer starts new Cascade conversations and no longer opens old ones"
  (<https://docs.devin.ai/desktop/cascade.md#overview>). Devin Local "shares its
  agent harness with Devin CLI", so "every customization uses the Devin CLI format
  and discovery, and a customization you write for one works in the other"
  (<https://docs.devin.ai/desktop/devin-local/customizations.md>), and "The same
  events fire in the Devin CLI, Devin Desktop, and cloud sessions" (lifecycle hooks
  page). The files the adapter writes are documented: `.devin/rules/`,
  `~/.agents/skills/`, `.devin/agents/` and the `hooks` key of
  `.devin/config.local.json`.
  - Web search tool name: the CLI changelog names `web_search` as a tool
    (v2026.5.6-1), usable in permission rules (v3000.10.21, which also shows
    `"disabled_tools": ["webfetch", "web_search"]`), and the subagents page says
    the built-in `subagent_explore` has web search but cannot fetch arbitrary
    URLs (<https://docs.devin.ai/cli/subagents.md>). The skills page says an
    `allowed-tools` entry equals a `permissions.allow` entry, and `devin skills show`
    (3000.18.13, 2026-12-27) keeps `web_search` and drops `webfetch`, `WebSearch` and
    `WebFetch`. In a subagent file both names load with no message, and so does an
    invented one, so the three web agents stay held back (see the TODO below).
  - Claude Code import (<https://docs.devin.ai/cli/reference/configuration/read-config-from.md#claude-code>,
    on by default): rules from `CLAUDE.md`, `.claude/CLAUDE.md` and
    `~/.claude/CLAUDE.md`; skills from `.claude/skills/` and `~/.claude/skills/`; MCP
    servers; and the `hooks` key of the Claude Code settings files. The page says
    "Claude Code slash commands, subagents, plugins, permission rules, and
    `.claude/rules/` are **not** imported". The extensibility overview still lists
    "Commands, custom subagents, hooks" for the `.claude/` directory
    (<https://docs.devin.ai/cli/extensibility/index.md>); this pin follows the
    import page, which names every file.
  - Other imports: Kiro's `.kiro/skills/` and `~/.kiro/skills/` (v3000.13.4),
    Copilot's `.github/skills/` and `~/.copilot/skills/`, and Codex's
    `.codex/skills/` and `~/.codex/skills/`.
- Native agents surface (Devin Local only):
  - Agents, which agent: the adapter targets Devin Local, the only agent Desktop
    still starts, and ignores Cascade.
  - Agents, locations: project `.devin/agents/<name>.md` or
    `.devin/agents/<name>/AGENT.md` (`AGENTS.md`, `agent.md` and `agents.md` are
    also accepted as the file name, in that order of precedence), and also
    `.agents/agents/` in the project; user `~/.config/devin/agents/` on
    Linux and macOS, `%APPDATA%\devin\agents\` on Windows. No user-level
    `~/.agents/agents/` is documented. A `name:` in the frontmatter overrides the
    name taken from the path. A plugin's `agents/` folder is surfaced as
    `<plugin>:<name>`. The Desktop pages defer to the CLI page for where the
    folders are discovered, and the Desktop changelog (v3.6.21, 2026-07-29)
    confirms the flat `agents/<name>.md` form and the Subagents (Preview)
    toggle; no Desktop page lists the roots. The Overview's
    Subagents section shows both layouts and still sends readers to the CLI page
    "for where these directories are discovered"
    (<https://docs.devin.ai/desktop/devin-local/overview.md#subagents>).
  - Agents, file: Markdown with the same YAML frontmatter as skills, then the
    body as the subagent's system prompt. Keys, all optional: `name` (default the
    file or directory name; a name equal to a built-in, `subagent_explore` or
    `subagent_general`, is skipped with a warning), `description`, `model`
    (default the router-selected subagent model, which is **not** the parent's
    model; a user can set it with `agent.subagent_model`), `allowed-tools` (a list, default every tool; the alias `tools` is also
    accepted; it cannot grant `ask_user_question`; on a subagent profile it
    restricts the tool set, on a skill it only auto-approves) and `max-nesting`.
    The page labels custom subagents experimental. `devin doctor` checks
    profiles for incorrect frontmatter, and its rules are unpublished.
  - Agents, tool names: the skills page lists `read`, `edit`, `grep`, `glob` and
    `exec` for `allowed-tools`, and the CLI changelog (v3000.11.1) adds `write`.
    The hooks page lists more lowercase tool names (`apply_patch`,
    `notebook_read`, `notebook_edit`, `webfetch` and others) as hook matcher
    values; nothing says `allowed-tools` accepts them. The CLI changelog names a
    web search tool, `web_search` (v2026.5.6-1; permission rules v3000.10.21),
    and `webfetch` (read-only use in Ask and Plan modes, v3000.5.20), both outside
    `allowed-tools`.
  - Agents, switch: "Subagents (Preview)" in Devin Settings on Desktop;
    `subagents_enabled` in the CLI config (user only, on by default). An admin
    setting of Default subagent model = None disables subagents.
  - Agents, other roots: Claude Code subagents are not imported (see the import
    entry above), so `~/.claude/agents/` has no Devin reader.
- The windsurf harness is Devin Desktop (renamed 2026-06-02); the slug stays
  `windsurf`.
- Rules: the Customizations page
  (<https://docs.devin.ai/desktop/devin-local/customizations.md#rule-files>)
  lists workspace rules at `.devin/rules/*.md`, one rule per file with a
  `trigger` of `always_on`, `glob`, `model_decision` or `manual` (for
  `model_decision` the agent goes by the rule's `description`, a key the CLI
  rules page shows in its examples), a single
  always-on `.devin/global_rules.md`, and the same two in the home directory
  (`~/.devin/rules/*.md`, `~/.devin/global_rules.md`). `AGENTS.md`,
  `AGENTS.local.md` and `AGENT.md` are always-on rules at the workspace root and
  in each directory down to the one the agent works in
  (<https://docs.devin.ai/desktop/devin-local/customizations.md#agents-md>). The
  legacy `.windsurf/rules/*.md`, `.windsurf/global_rules.md` and `.windsurfrules`
  are imported by default, and "Rule files in both `.devin/rules/` and
  `.windsurf/rules/` load". The Devin CLI rules page says "`.devin/` is the
  preferred location and takes precedence over `.windsurf/`". The adapter's
  `<project>/.devin/rules/apothem-rules.md`, with `trigger: always_on`, therefore
  sits at the preferred location. No page states a size limit for a rule file.
- Skills: the Customizations page's Skill scopes
  table (<https://docs.devin.ai/desktop/devin-local/customizations.md#skill-scopes>)
  lists `.devin/skills/<name>/` in the workspace ("`.agents/skills/` and the
  legacy `.windsurf/skills/` are also read") and `~/.config/devin/skills/<name>/`
  globally ("`~/.agents/skills/` is also read"), so a Codex install's skills
  reach Devin Local. The CLI skills page adds `~/.codeium/<channel>/skills/`
  (stable reads `~/.codeium/windsurf/skills/`) and `%APPDATA%\devin\skills\` on
  Windows. The adapter writes Apothem's
  skills, plus its commands wrapped as skills, to `~/.agents/skills/`, the one
  user-level copy shared with Codex, GitHub Copilot, Grok Build, and Zed, and not to
  the Windsurf-specific folders. The Claude Code import
  also reads `.claude/skills/**/SKILL.md` and `~/.claude/skills/**/SKILL.md`; the
  Apothem Claude Code install writes neither, because its skills load from its
  plugin. The Kiro import reads `.kiro/skills/**/SKILL.md` and
  `~/.kiro/skills/**/SKILL.md`, so the skills an Apothem Kiro install writes to
  `~/.kiro/skills/` load here beside the copy in `~/.agents/skills/`. The registry records
  Windsurf as a reader of `~/.kiro/skills/`, with the condition
  that `read_config_from.kiro` is on (the default), so the Kiro install note
  names Windsurf and a Windsurf install that finds Apothem skills there names
  the Kiro install. Installing both does not merge the two copies: the CLI
  changelog says that "When the same skill name is loaded from more than one
  location, each copy now surfaces with a location prefix (`/agents:foo`,
  `/claude:foo`)" (<https://docs.devin.ai/cli/changelog/stable.md>, read
  2026-12-26), so each Apothem skill is listed twice, as `/agents:<name>` and
  `/kiro:<name>`, with the same text. The adapters do not remove either copy:
  each is the documented folder of the tool it serves, and the Kiro copy is
  what Kiro loads. Setting `"read_config_from": {"kiro": false}` in
  `~/.config/devin/config.json` (`%APPDATA%\devin\config.json` on Windows)
  stops the Kiro import; the harness registry page says so.
- Skill frontmatter (re-read 2026-12-26,
  <https://docs.devin.ai/cli/extensibility/skills/creating-skills.md> and
  <https://docs.devin.ai/cli/extensibility/skills/overview.md>): the CLI
  creating-skills page lists `name`, `description`, `argument-hint` ("Hint shown
  after the command name"), `model`, `subagent`, `agent`, `allowed-tools`,
  `permissions` and `triggers`. `allowed-tools` lists "Tools that are
  auto-approved (no permission prompt) while the skill runs" and "Does **not**
  restrict tool availability", which is what Claude Code's `allowed-tools`
  means, so `conversion_losses` maps `allowed-tools` (and `argument-hint`) to
  the native key: the shared emission already writes both top-level, and a
  skill's listed tools run in Devin without a permission prompt while the skill
  runs inline (not when it runs as a subagent). The value form differs from the
  page's examples: the page shows a YAML list of lowercase names (`read`,
  `edit`, `grep`, `glob`, `exec`, `write` from v3000.11.1, and `mcp__` names),
  while the shared emission writes Claude Code's comma-separated string
  (`Read, Glob, Grep` in most Apothem skills). The shared folder must carry one
  byte form for every reader, and GitHub Copilot's page shows the string form,
  so the emission is not translated for Devin.
  Seen with Devin CLI 3000.18.13 on 2026-12-27 (`devin skills show`; on no page):
  the comma-separated string is read, `Read, Glob, Grep` become `read, glob, grep`,
  and `Agent`, `WebSearch`, `WebFetch` and `Bash(git status *)` are dropped, so
  those tools keep their prompt. `disable-model-invocation: true` leaves only the
  user trigger, and with `user-invocable: false` as well (`plan-suite`,
  `research-suite`) no trigger is left. All 72 skills load with their `metadata`
  map.
- Hooks: Devin Local has its own format and files (next section). The Cascade
  (legacy) page keeps only the `post_setup_worktree` example in
  `.windsurf/hooks.json` (<https://docs.devin.ai/desktop/cascade.md#setup-hook>).
  The adapter writes no Cascade hook file.
- MCP: Devin Local reads `.devin/mcp_config.json`
  in the project ("checked into version control"), the local override
  `.devin/mcp_config.local.json` (gitignored) and the user file
  `~/.config/devin/mcp_config.json`
  (<https://docs.devin.ai/desktop/devin-local/customizations.md#configuration>).
  The CLI's Windsurf import also reads
  `~/.codeium/<channel>/mcp_config.json`. Operator-owned; the adapter authors no
  entries.
- Memories: the Devin Local agent does not persist memories; the Customizations
  page lists none.
- The adapter delivers the project rules file, the shared skills folder above
  and, for the Devin Local agent, nine of Apothem's agents as subagents in
  `<project>/.devin/agents/` and two hooks in `<project>/.devin/config.local.json`.
  It authors no workflow and no Cascade hook.
- Agents the adapter writes: one `<name>.md` per Apothem agent in
  `<project>/.devin/agents/`, with `name`, `description` and, where the source
  restricts tools, `allowed-tools` as a YAML list of lowercase Devin tool names
  (`read`, `edit`, `grep`, `glob`, `exec`, `write`; the source `Bash` is `exec`).
  Devin documents no deny key, so the source grant minus its denials is compiled
  into the allowlist, a source tool pattern such as `Bash(git status)` has no
  Devin form and is left out of a grant (a patterned denial denies the whole
  tool), and a source with denials and no grant gets the documented names it does
  not deny. Nine agents are installed. The three that need web tools
  (citation-auditor, fact-checker, research-scout) are held back: nothing shows that
  a subagent's `allowed-tools` gives web search or fetch, and installing them without the
  web grant would leave a research agent unable to research, while installing them
  without `allowed-tools` would give them every tool. The hold is the `exclude`
  set of the `devin_agents` row in `AGENT_EMITTERS`, and a file you wrote in
  `.devin/agents/` under one of those names is never read, replaced or removed.
  An agent added to that set after a
  release shipped it needs a `stale-sweep` entry in the same change. The adapter
  never writes `model` (the default subagent model is router-selected and is not
  the parent's), `max-nesting`, `maxTurns`, `version`, `updated` or
  `portability`, nor `.agents/agents/` (shared with Kimi Code, whose tool names
  are capitalised, so one file could not serve both readers), nor the user
  folders `~/.config/devin/agents/` and `%APPDATA%\devin\agents\`. A same-named
  file you wrote in `.devin/agents/` is backed up before it is replaced.
- Shared roots: the agents add no shared root, and the registry does not list
  Windsurf as a reader of `~/.claude/agents/`, because Devin does not import Claude
  Code subagents.
- TODO(clarify): whether a subagent whose `allowed-tools` lists `web_search` and
  `webfetch` gets those tools. The held-back agents install once a page or a run
  with an account shows it.
- TODO(clarify): which values `model` accepts. The subagents page shows
  `model: sonnet` and never defines the values; the short names are defined on the
  models page for the `--model` flag, and linking the two is an inference. The
  adapter writes no `model`.
- TODO(clarify): how Devin reads `allowed-tools: []`. The adapter writes it only for
  a source grant that loses every tool (no agent in the corpus does), so that the
  agent is not given every tool; the page does not define an empty list.
- TODO(clarify): whether `apply_patch`, a tool the hooks page lists, is covered by
  `edit` or `write` in `allowed-tools`; an agent granted `edit` and `write` may or
  may not be able to apply a patch.
- Devin Desktop's Local agent discovers the same agent folders as the CLI
  (`.agents/agents/`, `~/.config/devin/agents/`): the Customizations page says every
  customization "uses the Devin CLI format and discovery", and its Customize page has
  a Subagents tab.
- A key Devin does not list in a subagent file is ignored: `devin doctor` 3000.18.13
  answers `CFG005: ... unsupported frontmatter key ignored` (2026-12-27). The adapter
  writes only listed keys.
- The registry records Windsurf as a reader of the other
  tools' rule files that an Apothem install writes. The Devin CLI imports
  `AGENTS.md`, `.cursor/rules/*.mdc`, `CLAUDE.md` and `~/.claude/CLAUDE.md` by
  default (the `agents_standard`, `cursor` and `claude` options default to
  `true`,
  <https://docs.devin.ai/cli/reference/configuration/read-config-from.md#options>).
  It keeps a `.cursor/rules/` rule with `alwaysApply: true` active in every session and
  reads `~/.claude/CLAUDE.md` as a global rule
  (<https://docs.devin.ai/cli/extensibility/rules.md#rules-from-other-tools>), and
  the Customizations page says Devin Local uses the CLI's discovery. So Windsurf
  is a reader of `<project>/AGENTS.md` (recorded before), of `~/.claude/CLAUDE.md`,
  where the Claude Code install writes its block, and of
  `<project>/.cursor/rules/apothem-rules.mdc`, the Grok Build install's file, whose
  frontmatter sets `alwaysApply: true`. The Claude Code and Grok Build installs now
  name Windsurf among the tools that load those files, and a Windsurf install
  names the install whose block it finds there. No Apothem install writes a
  project `CLAUDE.md`, so that path has no shared root. Devin does not import
  `.claude/rules/`, so the `~/.claude/rules/` folder the Claude Code install writes
  has no Devin reader either.
- Devin Local loads the Grok Build rules file beside the
  adapter's own `.devin/rules/` file (Hermes loads it too, as a fallback), so
  the Apothem block in it names no single tool as its reader. The subagent
  folder and hook file it lists are what the Grok Build install adds; Devin does
  not import them.
- Web-fetch / browser-retrieval (`web_fetch` = **yes**): Devin Local shares the
  Devin CLI's tools, which include `webfetch` (the lifecycle hooks page's tool
  table). Web search on the open Internet is the "Enable Web Search" team
  setting, off by default for enterprise teams, and it "does not affect the
  agent's ability to read specific URLs, which is performed locally on the
  user's machine" — the backing dimension for `rules/authoritative-referencing-access.md §2`
  step 1. Evidence: vendor-doc-url
  <https://docs.devin.ai/cli/enterprise/team-settings.md#enable-web-search> and
  <https://docs.devin.ai/cli/extensibility/hooks/lifecycle-hooks.md>; snapshot-id
  living docs; snapshot-date 2026-12-26.

## Hooks

Read 2026-12-26 (<https://docs.devin.ai/cli/extensibility/hooks/overview.md>,
<https://docs.devin.ai/cli/extensibility/hooks/lifecycle-hooks.md>, both changelogs
and the Devin Local pages). The hooks pages describe the Devin CLI. The
Customizations page configures "project hooks in `.devin/hooks.v1.json`" and "user
hooks under the `"hooks"` key in `~/.config/devin/config.json`", and sends readers to
the CLI hooks page "for the hook events, the configuration format, exit codes, and
examples" (<https://docs.devin.ai/desktop/devin-local/customizations.md#hooks>), so
the CLI's format is Devin Local's.

- Files, project: `.devin/hooks.v1.json` (the recommended standalone file: the
  hooks object is the whole file, no wrapper key), the `hooks` key of
  `.devin/config.json`, the `hooks` key of `.devin/config.local.json` ("local
  override, gitignored"), and `.claude/settings.json` and
  `.claude/settings.local.json` (Claude Code format). Project files are found in
  the working directory and its ancestors up to the repository root.
- Files, user: the `hooks` key of `~/.config/devin/config.json`
  (`%APPDATA%\devin\config.json` on Windows), and `~/.claude.json`,
  `~/.claude/settings.json` and `~/.claude/settings.local.json`. There is no
  user-level `hooks.v1.json`.
- Schema: `{"<Event>": [{"matcher": "<regex, optional>", "hooks": [{"type":
  "command", "command": "<string>", "timeout": <seconds, optional>}]}]}`; `type`
  is `command` or `prompt`. Apothem gives both of its entries 30 s, the limit its other
  foreground hooks use: the vendor documents no lower cap, and the handler's own
  10 s target leaves room inside it for a slow first interpreter start. The changelog adds `fail_closed: true` (v3000.11.205,
  2026-10-22), which blocks the guarded action when the hook itself fails; it does
  not say where in the schema the field sits, and the adapter writes it nowhere.
- Events: the overview lists ten (PreToolUse, PostToolUse, PermissionRequest,
  UserPromptSubmit, Stop, PreCompact, PostCompaction, SessionStart, SessionTitle,
  SessionEnd). The changelog also names PostCompact (v3000.11.92) and ContextInput
  (v3000.12.17), and the Claude Code import takes only `command` hooks for PreCompact
  and PostCompact. SessionTitle can replace a new session's generated title and also
  runs in print mode. The lifecycle page says
  a local SessionStart runs before the first turn, the agent waits for it, and a
  `block` decision refuses the session.
- Command contract: JSON on stdin (`hook_event_name`, `session_id`, a per-turn
  `prompt_id` that is absent before the first prompt, plus `tool_name` and
  `tool_input` for tool events; PostToolUse adds `tool_response` with `success`,
  `output` and `error`; SessionStart adds `source`). `DEVIN_PROJECT_DIR` is set to
  the project root; the stdin payload carries no working directory, so the
  `devin` contract fills `cwd` from that variable and the SessionStart summaries
  (plan, memory, knowledge base) resolve against the project. Exit 0 succeeds, exit 2 blocks, and any other code, a timeout
  or unreadable output is logged and does not block. Stdout JSON may carry
  `decision` (`approve` or `block`) with `reason`, `hookSpecificOutput.updatedInput`
  (PreToolUse) and `hookSpecificOutput.additionalContext`.
- Where `additionalContext` reaches the model: UserPromptSubmit, SessionStart and
  PostToolUse. PreToolUse documents `updatedInput` and a decision, and no context
  channel, so a guard that speaks through `additionalContext` there is not known
  to be delivered. Apothem registers SessionStart (the bootstrap) and PostToolUse
  (the proactive-compaction tracker), and registers no PreToolUse guard, no Stop
  gate, no compaction hook, no NotebookEdit or AskUserQuestion guard and no
  conformity-gate hook. The envelope the dispatcher writes is Claude's, which
  Devin reads (`--contract devin` changes no byte of it); the contract only maps
  Devin's lowercase tool names (`exec`, `write`, `edit`, `read`, `grep`, `glob`)
  onto the Claude spellings the handlers test.
- Matcher: a regex over `tool_name` (unanchored: `exec` matches any name that
  contains `exec`), available for PreToolUse, PostToolUse and PermissionRequest.
  An empty or omitted matcher matches every tool name, and a glob such as `*` is
  not a regex. The adapter writes no matcher: SessionStart has no tool name, and
  the PostToolUse tracker counts every tool. Devin's built-in tool names are
  lowercase (`read`, `write`, `edit`, `apply_patch`, `grep`, `glob`, `exec`,
  `webfetch`, ...), so Claude Code matchers such as `Bash` or `Edit` are not
  Devin's names.
- Activation: hooks load and run only in a workspace that is not in Restricted
  Mode (the Overview: Devin Local and every ACP agent "are disabled, and hooks
  neither load nor run" there,
  <https://docs.devin.ai/desktop/devin-local/overview.md#restricted-mode>). The CLI's `/hooks` command lists the loaded hooks with
  their source files, and the Desktop changelog (v3.5.17, 2026-07-17) says the
  Hooks tab in Devin Local's Customizations lists them with their source and
  trigger events; the Customizations page calls it the Customize page, whose
  tabs, Hooks among them, list "what the agent has loaded"
  (<https://docs.devin.ai/desktop/devin-local/customizations.md#customize>). The
  install prints a note with these two ways to check.
- Claude Code import: `.claude/` hooks load while `read_config_from.claude` is on,
  and the configuration page states it is on by default when `read_config_from`
  is not set. Devin Local uses the Devin CLI's discovery, which includes this
  import; no Desktop page names `read_config_from` itself. If the Apothem Claude Code install wrote its hooks to
  `~/.claude/settings.json`, Devin can run both sets. The install prints a note
  naming the switch (`"claude": false` under `read_config_from` in the user config
  or the project's `.devin/config.json`) and what turning it off also stops
  (Claude Code's rules, skills and MCP servers). The SessionStart
  command the adapter registers and the Claude Code copy of it (the default
  command line) share one marker per (session, source) in the hook state
  directory, so whichever runs second is silent. The default command line takes
  part only when `DEVIN_PROJECT_DIR` is set; the marker binds for ten seconds, so
  a later start of the same session delivers; no PostToolUse counter is
  de-duplicated.
- TODO(clarify): whether `DEVIN_PROJECT_DIR` is also set for a hook Devin imports
  from `~/.claude/settings.json`; the overview page states it for hooks without
  distinguishing the source. If it is not, the Claude Code copy runs unmarked and
  the bootstrap can be delivered twice.
- Files the adapter writes: the dispatcher tree at
  `<project>/.apothem/support/windsurf/hooks/` (Apothem-owned; nested under the
  harness name so another project-scope adapter's uninstall cannot remove it; the
  project's `.gitignore` snippet ignores `.apothem/support/`) and the registration in
  `<project>/.devin/config.local.json`, key-merged: the operator's own hooks and
  keys stay, and an uninstall removes only the handlers that tells Apothem's entry apart by what its command runs (the `.apothem/support/<harness>/hooks/dispatch.py` path with a `--contract` argument, read from the command text alone, so the project path it was written under does not matter and an operator's own `hooks/dispatch.py` or `python -m apothem.conformity.gate` is never taken for Apothem's). The shared `.devin/config.json`, the
  standalone `.devin/hooks.v1.json`, the user config and the `.claude/` files are
  never written. A file with comments is refused with `config.unparseable` and
  left as it is. An uninstall that finds the file unreadable (comments, trailing commas) while it still names the dispatcher leaves it as it is and reports the entry as skipped, with the reason, instead of a success. `verify` requires the file to hold at least one such entry. A project or interpreter path holding `$`, a backtick, a double quote, a backslash or a control character is refused at install (the plan validation reports it before anything is written): one escape rule cannot serve `sh`, Git Bash and PowerShell, and inside the quoted command such a path runs a different file.
- TODO(clarify): which shell Devin runs a hook command in on Windows. The
  pages name none (the changelog's PowerShell default is for the `exec` tool). The adapter
  writes bash quoting (`"<interpreter>" -E -s "<script>" ...`), which PowerShell
  would not parse without a call operator; the install note says to confirm the
  hooks loaded.
- Devin Desktop's Local agent applies the CLI's `read_config_from` defaults and reads
  the project `.devin/` files of an ancestor directory the way the CLI does, because
  every customization "uses the Devin CLI format and discovery"; no Desktop page names
  either rule itself.
- TODO(clarify): where `fail_closed` sits in the schema; the adapter relies on
  the default (fail open).
- Local config is excluded from git by Devin itself: "Local config files are
  automatically excluded from git via `.git/info/exclude`"
  (<https://docs.devin.ai/cli/reference/configuration/global-vs-local.md>, re-read
  2026-12-26), and the precedence table calls `.devin/config.local.json`
  "Personal, gitignored". The registration therefore stays out of the
  repository without any edit to `.gitignore`, which Apothem does not make.
- TODO(clarify): whether the Local agent also reads Cascade-format hook files
  (`.devin/hooks.json`, `.windsurf/hooks.json`, `~/.codeium/windsurf/hooks.json`).
  The changelog says Windsurf-format command and write hooks fire on GPT models
  (v3000.11.92) and `post_setup_worktree` runs for Local sessions (Desktop v3.8.20),
  so some are read; no page says which (the Customizations page and the CLI's
  Windsurf import name none, re-read 2026-12-26). The adapter does not rely on it.
- TODO(clarify): whether Devin trims or caps `additionalContext`; the SessionStart
  bootstrap is a few kilobytes.

## Tool Presence Signals

- Executable: `devin`. `apothem install` looks for it on PATH, then for the Devin Desktop folder, then for `~/.config/devin` (`%APPDATA%\devin` on Windows) and `~/.codeium/windsurf`.
- Devin Desktop folder: on Windows `%LOCALAPPDATA%\Programs\Devin` (per user) or `C:\Program Files\Devin`; an install made before the rename stays in a `Windsurf` folder there (`%LOCALAPPDATA%\Programs\Windsurf`). On macOS `/Applications/Devin.app`. The probe checks the two per-user Windows folders.
- Limit: the per-machine Windows folder and the macOS bundle are not checked, and the docs name no Linux folder, so a desktop-only install there that has never run is not detected.
- Evidence: <https://docs.devin.ai/desktop/getting-started> and <https://docs.devin.ai/desktop/troubleshooting/windsurf-common-issues>, read 2026-12-23.

## Browser and Computer Use

- Capability: `computer_use` = browser **built-in**, desktop **built-in**.
  The backing dimension for `rules/tool-use-discipline.md` §4 (the most
  direct tool first; desktop control only where nothing else reaches).
- Browser, built-in: Devin Desktop's Browser tabs can be driven by Devin Local sessions, governed by the `BrowserTab(*)` permission rule.
- Desktop, built-in: Computer Use in Devin Local sessions, in Devin Desktop 3.18.0 and later and in the Devin CLI, on macOS, Windows and Linux. Every action other than checking capabilities needs approval under the `Computer(*)` permission scope.
- Evidence: <https://docs.devin.ai/desktop/browser>, read 2026-12-22, and <https://docs.devin.ai/desktop/devin-local/computer-use.md>, read 2026-12-27 (living docs, no-immutable-source exception).

## Commit Attribution

- Vendor-confirmed: `attribution` (`true` or `false`, default `true`) controls whether the agent adds a `Generated with Devin` line and a `Co-Authored-By: Devin` trailer to the commits and pull requests it creates. The config-file reference marks it "user only": it belongs in the user config (`~/.config/devin/config.json`, on Windows `%APPDATA%\devin\config.json`), and project configs take only `permissions`, `read_config_from` and `hooks`.
- Set by the install: `false` in that user config, through `lib/user_settings.py` and `harnesses/_shared/user_setting.py`. A value the operator set is kept, a file with comments is left alone with a note (the page allows comments), and the last uninstall takes the key out while it still holds Apothem's value. The install never makes the `devin` folder, because `lib/harness-presence.yaml` reads it as a sign that Devin is installed; without it the run shows the line to add.
- Evidence: <https://docs.devin.ai/cli/reference/configuration/config-file> (living docs, no-immutable-source exception), read 2026-12-25.

## Vendor Sources

Every page below was read on 2026-12-26.

- <https://docs.devin.ai/desktop/devin-local/customizations.md> (every customization
  uses the Devin CLI format and discovery; the Customize page and its tabs; rule
  files and `trigger` values; `AGENTS.md`, `AGENTS.local.md` and `AGENT.md`; skill
  scopes, among them the folder the adapter writes; MCP config files; hooks)
- <https://docs.devin.ai/desktop/devin-local/overview.md> (no agent and no hook in
  Restricted Mode; the Subagents (Preview) toggle and the two agent-file layouts)
- <https://docs.devin.ai/desktop/cascade.md> (Cascade (legacy): no new or reopened
  Cascade conversations, workflows for Cascade only, the `post_setup_worktree` hook)
- <https://docs.devin.ai/desktop/changelog.md> (flat `agents/<name>.md` files and the
  toggle in v3.6.21)
- <https://docs.devin.ai/cli/extensibility/index.md> (the overview's import table)
- <https://docs.devin.ai/cli/extensibility/rules.md> (`.devin/` over `.windsurf/`, the
  `.cursor/rules/` rule activation, `~/.claude/CLAUDE.md` as a global rule)
- <https://docs.devin.ai/cli/reference/configuration/read-config-from.md> (the import
  rows and option defaults, what the Claude Code import leaves out)
- <https://docs.devin.ai/cli/reference/configuration/global-vs-local.md> (local config
  files, `.devin/config.local.json`, and their exclusion from git)
- <https://docs.devin.ai/cli/extensibility/hooks/overview.md> (hook files and
  locations, schema, events, stdin and stdout contract, exit codes, `/hooks`)
- <https://docs.devin.ai/cli/extensibility/hooks/lifecycle-hooks.md> (per-event stdin,
  the matcher regex, the lowercase tool names)
- <https://docs.devin.ai/cli/subagents.md> (agent folders, layouts, keys,
  `allowed-tools`, the default subagent model, the `subagents_enabled` switch)
- <https://docs.devin.ai/cli/extensibility/skills/overview.md> (the skill folders,
  among them `~/.codeium/<channel>/skills/` and `~/.kiro/skills/`)
- <https://docs.devin.ai/cli/extensibility/skills/creating-skills.md> (skill
  frontmatter; `allowed-tools` restricts on a subagent profile only)
- <https://docs.devin.ai/cli/extensibility/plugins/overview.md> (plugin subagents,
  `<plugin>:<name>`)
- <https://docs.devin.ai/cli/enterprise/team-settings.md#enable-web-search> (web
  search setting; specific URLs are read locally)
- <https://docs.devin.ai/cli/models.md> (short model names for `--model`)
- <https://docs.devin.ai/cli/changelog/stable.md> (`write` in `allowed-tools`, the
  `tools` alias, `devin doctor`, `web_search`, `ContextInput`, `SessionTitle`, the Kiro
  skills import, the location prefix of a skill found twice)

## Usage Signals

- Usage signal: **none usable**, so Apothem registers no [usage pause](https://apothem.ahmedgad.com/docs/reference/hooks/#usage-pause) here; the save-state guidance in `rules/context-management.md` is the fallback.
- What exists: `PreCompact` carries `context_usage_percent`, `context_tokens` and `context_window_size`; no hook input has a quota field.
- Evidence: <https://docs.devin.ai/cli/extensibility/hooks/lifecycle-hooks.md>, read 2026-12-23.

## Discovery Targets

- Discovery target: mcp_servers by 2027-11-15 — re-review whether Apothem should render the profile's MCP inventory into `~/.config/devin/mcp_config.json` or keep naming it as operator-owned. Decided 2026-11-28: not now. Apothem does not manage MCP servers; users keep their own MCP configuration, and the adapter authors no entries. The date is the re-review, staggered across the pins so they do not all fall due together.

## Long Context and Compaction

- Status: profile-managed, as [the harness contract](../README.md#what-every-pin-shares) describes.
- Vendor compaction: automatic, and `/compact`; `agent.compaction_threshold_tokens` in the user config starts it earlier (v3000.10.21). Evidence: <https://docs.devin.ai/cli/changelog/stable.md>, read 2026-12-25.
- Model, effort and planning controls: in `src/apothem/lib/harness_model_controls.py`. Evidence: <https://docs.devin.ai/cli/subagents.md>, <https://docs.devin.ai/cli/models.md> and <https://docs.devin.ai/cli/fusion.md>, read 2026-12-26, and <https://docs.devin.ai/cli/adaptive.md>, read 2026-12-27.

## Large-Codebase Practice Projection

- Layered context, LSP navigation and hook learning: the [shared state](../README.md#what-every-pin-shares).

## Plugin-alone Persistence

Devin installs plugins in its own format (`.devin-plugin/plugin.json`), in the Agent
Plugins format and, as a fallback, in Claude Code's
(<https://docs.devin.ai/cli/extensibility/plugins/overview.md>, read 2026-12-27).
**Apothem ships no Devin plugin**, and its Claude Code plugin has not been tested
there, because an install needs an account. The adapter writes a merged rules file at
`<project>/.devin/rules/apothem-rules.md` (the preferred surface;
`.windsurf/rules/` is the backward-compat fallback), the skills at
`~/.agents/skills/`, the rules and templates corpus at `~/.config/apothem/`,
nine agents as Devin Local subagents at `<project>/.devin/agents/`, and the hook
registration at `<project>/.devin/config.local.json` with its scripts under
`<project>/.apothem/support/windsurf/hooks/`, and authors no other cohort. Every artifact in the table
requires the full `apothem install --harness windsurf --project <path>` engine run.

| Artifact class | Persists standalone? | Mechanism / limit |
|---|---|---|
| Rules | No — requires `apothem install` | The merged `apothem-rules.md` (carrying the embedded behavioral mandates) is written only by the engine into the preferred `.devin/rules/` directory (`.windsurf/rules/` backward-compat fallback). Nothing persists before that run. |
| Skills and commands | No — requires `apothem install` | The engine writes them as skills to the user-level `~/.agents/skills/`, one copy shared by every project and every tool that reads that folder. Nothing persists before that run. |
| Agents | No — requires `apothem install` | The engine writes nine of the twelve as Devin Local subagents to the project's `.devin/agents/`. Nothing persists before that run. |
| Workflows | No — adapter scope | The vendor documents workflows (`.devin/workflows/`, or the legacy `.windsurf/workflows/`) for the legacy Cascade agent only ("Devin Local does not support them"), and Desktop no longer starts Cascade conversations; the adapter authors none. |
| Hooks | No — requires `apothem install` | The engine writes the dispatcher to `<project>/.apothem/support/windsurf/hooks/` and registers SessionStart and PostToolUse in `<project>/.devin/config.local.json`. Nothing persists before that run, and Devin runs no hook while the workspace is in Restricted Mode. |
| MCP / Settings | No — operator-owned | `.devin/mcp_config.json`, `.devin/mcp_config.local.json` and `~/.config/devin/mcp_config.json` (MCP) and the shared `config.json` and `hooks.v1.json` are operator-owned; the adapter authors no entries. The Cascade `hooks.json` is not written. |

The files `apothem install` writes are the supported persistence surface.
