# Windsurf Standard Convention Pin

## Snapshot

- Snapshot date: 2026-11-28
- Snapshot note (2026-11-29 follow-ups): the CLI creating-skills page, the skills overview, the configuration import page and the CLI changelog were read again from their raw Markdown. `allowed-tools` and `argument-hint` now map to native keys in `conversion_losses` (see Skill frontmatter), and the registry records Windsurf as a reader of Kiro's `~/.kiro/skills/` (see the skills entry).
- Snapshot note (re-read): every page this pin cites was re-read on 2026-11-28 from the raw Markdown each page serves, and the old Cascade URLs were re-checked for their redirects (skills, hooks, memories, `AGENTS.md` and MCP still land on the Customizations page, web search on the Cascade (legacy) page, the Devin Local page on the Overview; the workspace-rules page still answers 404). The claims below hold, with four corrections: the CLI changelog does name a web search tool, `web_search`; the configuration import page's Claude Code rows are rules, skills and MCP servers (no commands row); the CLI changelog names a `ContextInput` hook event; and Devin now imports Kiro's skill folders (`.kiro/skills/`, `~/.kiro/skills/`). Previous 2026-11-02.
- Snapshot note (moved pages): the Devin docs moved the Desktop pages this pin cites. The Cascade skills, hooks, memories, `AGENTS.md` and MCP pages now redirect to the Devin Local Customizations page, the Devin Local page to the Devin Local Overview page, and the Cascade web search page to the one Cascade (legacy) page. Those three pages, the CLI pages they defer to and the CLI team settings page were read on 2026-11-02 from the raw Markdown each page serves, and the claims below are re-checked against them. Previous 2026-10-28.
- Snapshot note (hooks): the adapter now registers Devin Local hooks. The CLI hooks overview, the lifecycle hooks page, the configuration import page and the Devin Local page were re-read on 2026-10-28 from the raw Markdown each page serves, and the Cascade hooks page the day before. Previous 2026-10-27.
- Snapshot note (agents): the adapter now installs nine of Apothem's twelve agents as Devin Local subagents in `<project>/.devin/agents/`. The subagents page, the Devin Local page, the extensibility overview, the configuration import page, the plugins page, the skills page, the models page and both changelogs were read on 2026-10-27 from the raw Markdown each page serves. Previous 2026-10-24.
- Snapshot note: the adapter now installs skills and command skills at the shared `~/.agents/skills/` and the rules and templates corpus at `~/.config/apothem/`.
- Adapter source: `src/apothem/harnesses/windsurf/`
- Evidence level: vendor-doc pinned (living docs at `docs.devin.ai`; no-immutable-source exception). No vendor-native UI claim is made here.

## Official Surface Refresh

- Re-read 2026-11-28 on `docs.devin.ai` (every cited page). Confirmed: Cascade is
  retired and the agent selector no longer offers it; Devin Local "shares its agent
  harness with Devin CLI" and uses the CLI's format and discovery; the rule files,
  `AGENTS.md` names, skill scopes, MCP files, subagent folders, keys and switches,
  the hook files, schema, stdin and stdout contract, exit codes, matcher and
  Restricted Mode, the local-config git exclusion, and the "Enable Web Search" team
  setting all read as below. The lifecycle hooks page now says "The same events
  fire in the Devin CLI, Devin Desktop, and cloud sessions", which states for
  Desktop what this pin had taken from the Customizations page. Changed:
  - Web search tool name: the CLI changelog names `web_search` as a tool
    (v2026.5.6-1), usable in permission rules (v3000.10.21, which also shows
    `"disabled_tools": ["webfetch", "web_search"]`), and the subagents page says
    the built-in `subagent_explore` has web search but cannot fetch arbitrary
    URLs (<https://docs.devin.ai/cli/subagents.md>). The earlier "no page names a
    web search tool" is corrected. No page says `allowed-tools` accepts
    `web_search` or `webfetch`, so the hold on the three web agents stands (see
    the TODO below).
  - Claude Code import rows: the configuration import page now lists rules,
    skills and MCP servers for Claude Code, and the `claude` option imports
    "rules, skills, and MCP servers"; the commands row is gone
    (<https://docs.devin.ai/cli/reference/configuration/read-config-from.md>). The
    extensibility overview still lists "Commands, custom subagents, hooks" for the
    `.claude/` directory, with no subpath
    (<https://docs.devin.ai/cli/extensibility/index.md>).
  - Hook events: the CLI changelog names a `ContextInput` hook event
    (v3000.12.17, 2026-11-06, a Changed entry: it "can observe relayed text
    such as subagent reports"; no entry records when it was added); the hooks
    pages do not list it. The same release gives PostToolUse hooks the path to the
    full output of a truncated tool result. The adapter registers neither.
  - Kiro skills: the CLI reads `.kiro/skills/<name>/SKILL.md` in a project and
    `~/.kiro/skills/` (v3000.13.4, 2026-11-16; the configuration import page's
    Kiro rows, `read_config_from.kiro`, default `true`). It also reads Copilot's
    `.github/skills/` and `~/.copilot/skills/` and Codex's `.codex/skills/` and
    `~/.codex/skills/`.
- Re-pinned 2026-11-02 after the Devin docs moved the Desktop pages. Read that day
  on `docs.devin.ai`:
  - Cascade is retired: "Devin Desktop no longer starts new Cascade conversations
    and no longer opens old ones", and "The agent selector no longer offers
    Cascade" (<https://docs.devin.ai/desktop/cascade.md#overview>). The one
    Cascade (legacy) page keeps the workflows and worktrees sections and has no
    hooks, skills, memories, rules, `AGENTS.md`, MCP or web search section.
  - Devin Local uses the CLI's files: "Because Devin Local shares its agent
    harness with Devin CLI, every customization uses the Devin CLI format and
    discovery, and a customization you write for one works in the other"
    (<https://docs.devin.ai/desktop/devin-local/customizations.md>). The entries
    below that said the Desktop pages leave this open are corrected in place.
  - The files the adapter writes stay documented: `.devin/rules/` (the Rule files
    section), `~/.agents/skills/` (the Skill scopes table: "`~/.agents/skills/`
    is also read"), `.devin/agents/` (the CLI subagents page, which the Overview's
    Subagents section defers to) and the `hooks` key of `.devin/config.local.json`
    (the CLI hooks page, which the Hooks section defers to). No adapter path
    changes.
- Re-pinned 2026-10-27 for the native agents surface (Devin Local only). Read that
  day on `docs.devin.ai`:
  - Agents, which agent: custom subagents exist for the Devin Local agent only.
    The Devin Local page read that day said Cascade has "no Cascade equivalent at
    all"; that page now redirects to the Overview, which drops the sentence, and
    the Cascade (legacy) page says Desktop no longer starts or opens Cascade
    conversations (re-read 2026-11-28). The adapter therefore targets Devin Local
    and ignores Cascade for agents.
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
    toggle; no Desktop page lists the roots. Re-read 2026-11-28: the Overview's
    Subagents section shows both layouts and still sends readers to the CLI page
    "for where these directories are discovered"
    (<https://docs.devin.ai/desktop/devin-local/overview.md#subagents>).
  - Agents, file: Markdown with the same YAML frontmatter as skills, then the
    body as the subagent's system prompt. Keys, all optional: `name` (default the
    file or directory name; a name equal to a built-in, `subagent_explore` or
    `subagent_general`, is skipped with a warning), `description`, `model`
    (default the router-selected subagent model, which is **not** the parent's
    model), `allowed-tools` (a list, default every tool; the alias `tools` is also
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
    `allowed-tools` (re-read 2026-11-28; this entry said before that no page
    names a web search tool).
  - Agents, switch: "Subagents (Preview)" in Devin Settings on Desktop;
    `subagents_enabled` in the CLI config (user only, on by default). An admin
    setting of Default subagent model = None disables subagents.
  - Agents, other roots: the Configuration Import page lists the Claude Code
    imports as rules, skills and MCP servers (re-read 2026-11-28; the commands
    row it had on 2026-10-27 is gone), with no agents row, but
    the Extensibility overview says the Devin CLI imports custom subagents from
    the `.claude/` directory, without naming a subpath. The two pages describe
    the CLI, not Desktop's Local agent.
- Refreshed 2026-10-03 against `docs.devin.ai`. The windsurf harness is Devin
  Desktop (rebranded 2026-06-02); the slug stays `windsurf`. Devin Desktop then
  had two agents: the Devin Local agent, the default for new tabs, which
  configures MCP in the Devin CLI config files, and the legacy Cascade agent,
  which Desktop no longer starts (re-read 2026-11-28).
- Rules (resolved; re-read 2026-11-28): the Customizations page
  (<https://docs.devin.ai/desktop/devin-local/customizations.md#rule-files>)
  lists workspace rules at `.devin/rules/*.md`, one rule per file with a
  `trigger` of `always_on`, `glob`, `model_decision` or `manual` (for
  `model_decision` the agent goes by the rule's `description`, a key the CLI
  rules page shows in its examples; read 2026-12-24), a single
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
  sits at the preferred location. The Memories & Rules page this entry cited
  before (read 2026-10-03: a 12,000-character limit per file, and
  `~/.codeium/windsurf/memories/global_rules.md` as the global file) described
  Cascade and now redirects to the Customizations page, which states neither.
  The earlier `docs.devin.ai/desktop/cascade/workspace-rules` page now answers
  404.
- Skills (resolved; re-read 2026-11-28): the Customizations page's Skill scopes
  table (<https://docs.devin.ai/desktop/devin-local/customizations.md#skill-scopes>)
  lists `.devin/skills/<name>/` in the workspace ("`.agents/skills/` and the
  legacy `.windsurf/skills/` are also read") and `~/.config/devin/skills/<name>/`
  globally ("`~/.agents/skills/` is also read"), so a Codex install's skills
  reach Devin Local. The CLI skills page adds `~/.codeium/<channel>/skills/`
  (stable reads `~/.codeium/windsurf/skills/`) and `%APPDATA%\devin\skills\` on
  Windows. The Cascade skills page this entry cited before now redirects to the
  Customizations page. This settles the earlier open question: skills sit in
  `.devin/skills/`, and the legacy `.windsurf/` folder is also read, as with
  rules. The adapter writes Apothem's
  skills, plus its commands wrapped as skills, to `~/.agents/skills/`, the one
  user-level copy shared with Codex, GitHub Copilot, Grok Build, and Zed, and not to
  the Windsurf-specific folders. The Claude Code import (`read_config_from.claude`,
  on by default) reads the project's `.claude/skills/**/SKILL.md` and names no
  user-level `~/.claude/skills/`
  (<https://docs.devin.ai/cli/reference/configuration/read-config-from.md>, read
  2026-11-28), so the skills an Apothem Claude Code install writes to
  `~/.claude/skills/` are not documented to load here as well. (This entry said
  before that they could, when that import is on.) The same page now lists Kiro
  skills, `.kiro/skills/**/SKILL.md` in the project and `~/.kiro/skills/**/SKILL.md`
  (option `kiro`, default `true`; CLI v3000.13.4, 2026-11-16), so the skills an
  Apothem Kiro install writes to `~/.kiro/skills/` load here beside the copy in
  `~/.agents/skills/` (re-read 2026-11-28 and 2026-11-29). The registry records
  Windsurf as a reader of `~/.kiro/skills/` since 2026-11-29, with the condition
  that `read_config_from.kiro` is on (the default), so the Kiro install note
  names Windsurf and a Windsurf install that finds Apothem skills there names
  the Kiro install. Installing both does not merge the two copies: the CLI
  changelog says that "When the same skill name is loaded from more than one
  location, each copy now surfaces with a location prefix (`/agents:foo`,
  `/claude:foo`)" (<https://docs.devin.ai/cli/changelog/stable.md>, read
  2026-11-29), so each Apothem skill is listed twice, as `/agents:<name>` and
  `/kiro:<name>`, with the same text. The adapters do not remove either copy:
  each is the documented folder of the tool it serves, and the Kiro copy is
  what Kiro loads. Setting `"read_config_from": {"kiro": false}` in
  `~/.config/devin/config.json` (`%APPDATA%\devin\config.json` on Windows)
  stops the Kiro import; the harness registry page says so.
- Skill frontmatter (re-read 2026-11-29,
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
  so the emission is not translated for Devin. TODO(clarify): whether Devin
  reads the comma-separated string and matches `Read`, `Glob` and `Grep` to its
  lowercase tools (its permission rules spell tools `Read(...)` and `Exec(...)`,
  and it reads Claude Code's `.claude/skills/` in place); if it does not, the
  listed tools only keep their normal permission prompt, which is the
  behavior before this mapping. Devin documents no `disable-model-invocation`
  (its `triggers: [user]` does that job) and no `user-invocable`.
  TODO(clarify): the vendor docs do not say how Windsurf treats a `SKILL.md`
  frontmatter key it does not list. The shared emission sets `user-invocable`,
  `disable-model-invocation` and a `metadata` map that Devin does not list;
  probe Windsurf with the full set before a release and, if it rejects extras,
  change `SHARED_TOPLEVEL_KEYS` in `install_driver_shared.py`.
- Hooks (resolved, two agents, two formats): the Cascade hooks page (read
  2026-10-27) said the legacy Cascade agent reads `hooks.json` at
  `.devin/hooks.json` in the workspace (the legacy `.windsurf/hooks.json` only
  when the `.devin` file is absent or defines no hooks),
  `~/.codeium/windsurf/hooks.json` for the user, and OS-level system paths, all
  levels merged. That page now redirects to the Customizations page, and the
  Cascade (legacy) page keeps only the `post_setup_worktree` example in
  `.windsurf/hooks.json` (<https://docs.devin.ai/desktop/cascade.md#setup-hook>,
  re-read 2026-11-28). The Devin Local agent, the only one Desktop still starts,
  has its own format and files (next section). The adapter targets Devin Local
  and writes no Cascade hook file. The earlier "unverified" flag is cleared.
- MCP (corrected; re-read 2026-11-28): Devin Local reads `.devin/mcp_config.json`
  in the project ("checked into version control"), the local override
  `.devin/mcp_config.local.json` (gitignored) and the user file
  `~/.config/devin/mcp_config.json`
  (<https://docs.devin.ai/desktop/devin-local/customizations.md#configuration>).
  The Cascade MCP page cited before, which gave `~/.config/devin/mcp_config.json`
  (`%APPDATA%\devin\mcp_config.json` on Windows) for Cascade, now redirects
  there. The earlier `~/.codeium/windsurf/mcp_config.json` path is gone from the
  Desktop pages; the CLI's Windsurf import still reads
  `~/.codeium/<channel>/mcp_config.json`. Operator-owned; the adapter authors no
  entries.
- Memories: auto-generated memories applied to the legacy Cascade agent only and
  stayed on the machine; the Devin Local agent does not persist memories (the
  Memories & Rules page, read 2026-10-03). That page now redirects to the
  Customizations page, which lists no memories (re-read 2026-11-28).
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
  (citation-auditor, fact-checker, research-scout) are held back: Devin documents
  no `allowed-tools` name for web search or fetch, and installing them without the
  web grant would leave a research agent unable to research, while installing them
  without `allowed-tools` would give them every tool. The hold is the `exclude`
  set of the `devin_agents` row in `AGENT_EMITTERS`, and a file you wrote in
  `.devin/agents/` under one of those names is never read, replaced or removed.
  No release shipped an agents entry for this harness (checked v1.0.1 to
  v1.4.0), so there is nothing to retire; an agent added to that set after a
  release shipped it needs a `stale-sweep` entry in the same change. The adapter
  never writes `model` (the default subagent model is router-selected and is not
  the parent's), `max-nesting`, `maxTurns`, `version`, `updated` or
  `portability`, nor `.agents/agents/` (shared with Kimi Code, whose tool names
  are capitalised, so one file could not serve both readers), nor the user
  folders `~/.config/devin/agents/` and `%APPDATA%\devin\agents\`. A same-named
  file you wrote in `.devin/agents/` is backed up before it is replaced.
- Shared roots: the agents add no shared root, and the registry does not list
  Windsurf as a reader of `~/.claude/agents/`, because the `.claude/` subagent
  import the extensibility overview describes has no named subpath.
- TODO(clarify): the `allowed-tools` names for Devin's web search and fetch tools.
  The held-back agents install once the docs name them.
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
- TODO(clarify): the `.claude/` subagent import. The extensibility overview says
  the CLI imports custom subagents from the `.claude/` directory, the
  configuration import page has no agents row, and neither names a subpath
  (re-read 2026-11-28). The Customizations page now says Devin Local uses the
  CLI's discovery, so the import is expected to apply there too. Until a probe
  names the path, Windsurf is not recorded as a reader of `~/.claude/agents/`.
- Resolved 2026-11-02: Devin Desktop's Local agent discovers the same folders as
  the CLI (`.agents/agents/`, `~/.config/devin/agents/`). The Customizations page
  says every customization "uses the Devin CLI format and discovery", and the
  Customize page it describes has a Subagents tab; the Overview still lists no
  folder and defers to the CLI page.
- TODO(clarify): how Devin treats a frontmatter key it does not list; the rules
  `devin doctor` applies are unpublished. The adapter writes only listed keys.
- Resolved 2026-11-02: the registry records Windsurf as a reader of the other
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
  project `CLAUDE.md`, so that path has no shared root. The rules page's Claude
  Code entry says only that the CLI reads from the `.claude/` directory, with no
  subpath, so the `~/.claude/rules/` folder the Claude Code install writes is not
  recorded either.
- Resolved 2026-11-03: Devin Local loads the Grok Build rules file beside the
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
  living docs; snapshot-date 2026-11-28. The Cascade web search page cited
  before (read 2026-10-03: `@web` and `@docs` mentions and URL parsing) now
  redirects to the Cascade (legacy) page, which has no web search section.

## Hooks

Re-read 2026-11-28; first read 2026-10-28
(<https://docs.devin.ai/cli/extensibility/hooks/overview.md>,
<https://docs.devin.ai/cli/extensibility/hooks/lifecycle-hooks.md>), with the CLI
changelog and the Desktop changelog read 2026-10-27 and the Devin Local pages
re-read 2026-11-28. The hooks pages describe the Devin CLI. The Customizations
page says "every customization uses the Devin CLI format and discovery", that
"Hooks are configured in `.devin/hooks.v1.json` in your project or at the user
level", and sends readers to the CLI hooks page "for the hook events, the
configuration format, exit codes, and examples"
(<https://docs.devin.ai/desktop/devin-local/customizations.md#hooks>), so the
CLI's format is Devin Local's. Before 2026-11-02 the adapter inferred this from
the Cascade hooks page and the Devin Local page, which both now redirect. The
CLI hooks page still lists the eight events and the project and user files
below (re-read 2026-11-28). The legacy Cascade agent had a different format that
the adapter does not write.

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
- Events: the overview lists eight (PreToolUse, PostToolUse, PermissionRequest,
  UserPromptSubmit, Stop, PostCompaction, SessionStart, SessionEnd; re-read
  2026-11-28); the changelog adds PreCompact and PostCompact (v3000.11.92,
  2026-10-14) and names ContextInput in a Changed entry (v3000.12.17,
  2026-11-06). The lifecycle page says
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
  <https://docs.devin.ai/desktop/devin-local/overview.md#restricted-mode>,
  re-read 2026-11-28). The CLI's `/hooks` command lists the loaded hooks with
  their source files, and the Desktop changelog (v3.5.17, 2026-07-17) says the
  Hooks tab in Devin Local's Customizations lists them with their source and
  trigger events; the Customizations page now calls it the Customize page, whose
  tabs, Hooks among them, list "what the agent has loaded"
  (<https://docs.devin.ai/desktop/devin-local/customizations.md#customize>). The
  install prints a note with these two ways to check.
- Claude Code import: `.claude/` hooks load while `read_config_from.claude` is on,
  and the configuration page states it is on by default when `read_config_from`
  is not set. Since 2026-11-02 the Customizations page says Devin Local uses the
  Devin CLI's discovery, which includes this import; no Desktop page names
  `read_config_from` itself. If the Apothem Claude Code install wrote its hooks to
  `~/.claude/settings.json`, Devin can run both sets. The install prints a note
  naming the switch (`"claude": false` under `read_config_from` in the user config
  or the project's `.devin/config.json`) and what turning it off also stops
  (Claude Code's rules, skills, commands and MCP servers). The SessionStart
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
  Cascade hooks page named `bash -c` and `powershell -Command` (read 2026-10-27;
  it now redirects to the Customizations page), and the Local pages name none
  (the changelog's PowerShell default is for the `exec` tool). The adapter
  writes bash quoting (`"<interpreter>" -E -s "<script>" ...`), which PowerShell
  would not parse without a call operator; the install note says to confirm the
  hooks loaded.
- Resolved 2026-11-02: Devin Desktop's Local agent applies the CLI's
  `read_config_from` defaults and reads the project `.devin/` files of an
  ancestor directory the way the CLI does. The Customizations page says every
  customization "uses the Devin CLI format and discovery"; no Desktop page names
  either rule itself.
- TODO(clarify): where `fail_closed` sits in the schema; the adapter relies on
  the default (fail open).
- Local config is excluded from git by Devin itself: "Local config files are
  automatically excluded from git via `.git/info/exclude`"
  (<https://docs.devin.ai/cli/reference/configuration/global-vs-local.md>, re-read
  2026-11-28), and the precedence table calls `.devin/config.local.json`
  "Personal, gitignored". The registration therefore stays out of the
  repository without any edit to `.gitignore`, which Apothem does not make.
- TODO(clarify): whether the Local agent also reads Cascade-format hook files
  (`.devin/hooks.json`, `.windsurf/hooks.json`, `~/.codeium/windsurf/hooks.json`).
  The changelog says Windsurf-format command and write hooks fire on GPT models
  (v3000.11.92) and `post_setup_worktree` runs for Local sessions (Desktop v3.8.20),
  so some are read; no page says which (the Customizations page and the CLI's
  Windsurf import name none, re-read 2026-11-28). The adapter does not rely on it.
- TODO(clarify): whether Devin trims or caps `additionalContext`; the SessionStart
  bootstrap is a few kilobytes.

## Tool Presence Signals

- Executable: `devin`. `apothem install` looks for it on PATH, then for the Devin Desktop folder, then for `~/.config/devin` (`%APPDATA%\devin` on Windows) and `~/.codeium/windsurf`.
- Devin Desktop folder: on Windows `%LOCALAPPDATA%\Programs\Devin` (per user) or `C:\Program Files\Devin`; an install made before the rename stays in a `Windsurf` folder there (`%LOCALAPPDATA%\Programs\Windsurf`). On macOS `/Applications/Devin.app`. The probe checks the two per-user Windows folders.
- Limit: the per-machine Windows folder and the macOS bundle are not checked, and the docs name no Linux folder, so a desktop-only install there that has never run is not detected.
- Evidence: <https://docs.devin.ai/desktop/getting-started> and <https://docs.devin.ai/desktop/troubleshooting/windsurf-common-issues>, read 2026-12-23.

## Browser and Computer Use

- Capability: `computer_use` = browser **built-in**, desktop **via-mcp**.
  The backing dimension for `rules/tool-use-discipline.md` §4 (the most
  direct tool first; desktop control only where nothing else reaches).
- Browser, built-in: Devin Desktop's Browser tabs can be driven by Devin Local sessions, governed by the `BrowserTab(*)` permission rule.
- Desktop, via MCP: computer use is documented for Devin cloud sessions only, not for Devin Local, the agent the adapter configures; an MCP server can add desktop control.
- Evidence: <https://docs.devin.ai/desktop/browser> and <https://docs.devin.ai/work-with-devin/computer-use> (living docs, no-immutable-source exception), read 2026-12-22.

## Commit Attribution

- Vendor-confirmed: `attribution` (`true` or `false`, default `true`) controls whether the agent adds a `Generated with Devin` line and a `Co-Authored-By: Devin` trailer to the commits and pull requests it creates. The config-file reference marks it "user only": it belongs in the user config (`~/.config/devin/config.json`, on Windows `%APPDATA%\devin\config.json`), and project configs take only `permissions`, `read_config_from` and `hooks`.
- Set by the install: `false` in that user config, through `lib/user_settings.py` and `harnesses/_shared/user_setting.py`. A value the operator set is kept, a file with comments is left alone with a note (the page allows comments), and the last uninstall takes the key out while it still holds Apothem's value. The install never makes the `devin` folder, because `lib/harness-presence.yaml` reads it as a sign that Devin is installed; without it the run shows the line to add.
- Evidence: <https://docs.devin.ai/cli/reference/configuration/config-file> (living docs, no-immutable-source exception), read 2026-12-25.

## Vendor Sources

Retrieved 2026-11-02 and re-read 2026-11-28 (the Desktop pages that the Cascade skills, hooks, memories,
`AGENTS.md`, MCP and web search pages and the Devin Local page now redirect to,
and the CLI pages they defer to).

- <https://docs.devin.ai/desktop/devin-local/customizations.md> (every
  customization uses the Devin CLI format and discovery; the Customize page and
  its tabs)
- <https://docs.devin.ai/desktop/devin-local/customizations.md#rule-files> (rule
  files, `trigger` values, the legacy `.windsurf/` imports; replaces the Cascade
  memories page)
- <https://docs.devin.ai/desktop/devin-local/customizations.md#agents-md>
  (`AGENTS.md`, `AGENTS.local.md` and `AGENT.md`; replaces the Cascade `AGENTS.md`
  page)
- <https://docs.devin.ai/desktop/devin-local/customizations.md#skill-scopes>
  (skill folders, among them the one the adapter writes; replaces the Cascade
  skills page)
- <https://docs.devin.ai/desktop/devin-local/customizations.md#configuration>
  (MCP config files; replaces the Cascade MCP page)
- <https://docs.devin.ai/desktop/devin-local/customizations.md#hooks> (hooks in
  the CLI format, none in Restricted Mode; replaces the Cascade hooks page)
- <https://docs.devin.ai/desktop/devin-local/overview.md#restricted-mode> (no
  agent and no hook in Restricted Mode; replaces the Devin Local page)
- <https://docs.devin.ai/desktop/devin-local/overview.md#subagents> (the
  Subagents (Preview) toggle, the flat and directory layouts, discovery left to
  the CLI page; replaces the Devin Local page)
- <https://docs.devin.ai/desktop/cascade.md> (Cascade (legacy): no new or
  reopened Cascade conversations, workflows for Cascade only, the
  `post_setup_worktree` hook in `.windsurf/hooks.json`; replaces the Cascade web
  search page)
- <https://docs.devin.ai/cli/extensibility/skills/overview.md> (the global skill
  folders, among them `~/.codeium/<channel>/skills/`)
- <https://docs.devin.ai/cli/enterprise/team-settings.md#enable-web-search> (web
  search setting; specific URLs are read locally)

Retrieved 2026-10-03 unless marked; both re-read 2026-11-28.

- <https://docs.devin.ai/cli/extensibility/rules.md> (Devin CLI rules; re-read 2026-11-28 for `.devin/` over `.windsurf/`, the `.cursor/rules/` rule activation and `~/.claude/CLAUDE.md` as a global rule)
- <https://docs.devin.ai/cli/reference/configuration/read-config-from.md> (Devin CLI config imports; re-read 2026-11-28 for the import rows, the `cursor` and `claude` keys among them, and the option defaults)

Retrieved 2026-10-28 and re-read 2026-11-28 (the hooks the adapter writes).

- <https://docs.devin.ai/cli/extensibility/hooks/overview.md> (hook files and
  locations, schema, events, stdin and stdout contract, exit codes,
  `read_config_from.claude`, `/hooks`)
- <https://docs.devin.ai/cli/extensibility/hooks/lifecycle-hooks.md> (per-event
  stdin, the matcher regex, the lowercase tool names)
- <https://docs.devin.ai/cli/reference/configuration/read-config-from.md> (the
  `claude` import option and its default, the project and user config examples)
- <https://docs.devin.ai/cli/reference/configuration/global-vs-local.md> (local
  config files, `.devin/config.local.json`, and their exclusion from git)

Retrieved 2026-10-27 and re-read 2026-11-28 (the agents the adapter writes).

- <https://docs.devin.ai/cli/subagents.md> (agent folders, layouts, keys,
  `allowed-tools`, the experimental label, the `subagents_enabled` switch)
- <https://docs.devin.ai/desktop/changelog.md> (flat `agents/<name>.md` files and
  the toggle in v3.6.21, the Subagents section in Customizations)
- <https://docs.devin.ai/cli/extensibility/index.md> (the `.claude/` import
  table)
- <https://docs.devin.ai/cli/reference/configuration/read-config-from.md> (the
  Claude Code import has no agents row; the import default)
- <https://docs.devin.ai/cli/extensibility/plugins/overview.md> (plugin
  subagents, `<plugin>:<name>`)
- <https://docs.devin.ai/cli/extensibility/skills/creating-skills.md> (the
  `allowed-tools` names; restricts on a subagent profile)
- <https://docs.devin.ai/cli/extensibility/hooks/lifecycle-hooks.md> (the
  lowercase tool names hook matchers see)
- <https://docs.devin.ai/cli/changelog/stable.md> (`write` in `allowed-tools`,
  the `tools` alias, `devin doctor` for subagent profiles; on 2026-11-28 also the
  `web_search` tool name, the `ContextInput` hook event and the Kiro skills
  import)
- <https://docs.devin.ai/cli/models.md> (short model names for `--model`)

## Usage Signals

- Usage signal: **none usable**, so Apothem registers no [usage pause](https://apothem.ahmedgad.com/docs/reference/hooks/#usage-pause) here; the save-state guidance in `rules/context-management.md` is the fallback.
- What exists: `PreCompact` carries `context_usage_percent`, `context_tokens` and `context_window_size`; no hook input has a quota field.
- Evidence: <https://docs.devin.ai/cli/extensibility/hooks/lifecycle-hooks.md>, read 2026-12-23.

## Discovery Targets

- Discovery target: mcp_servers by 2027-11-15 — re-review whether Apothem should render the profile's MCP inventory into `~/.config/devin/mcp_config.json` or keep naming it as operator-owned. Decided 2026-11-28: not now. Apothem does not manage MCP servers; users keep their own MCP configuration, and the adapter authors no entries. The date is the re-review, staggered across the pins so they do not all fall due together.

## Long Context and Compaction

- Status: profile-managed, as [the harness contract](../README.md#what-every-pin-shares) describes.
- Vendor compaction: automatic, and `/compact`; `agent.compaction_threshold_tokens` in the user config starts it earlier (v3000.10.21). Evidence: <https://docs.devin.ai/cli/changelog/stable.md>, read 2026-12-25.
- Model, effort and planning controls: in `src/apothem/lib/harness_model_controls.py`. Evidence: <https://docs.devin.ai/cli/subagents.md>, <https://docs.devin.ai/cli/models.md> and <https://docs.devin.ai/cli/fusion.md>, read 2026-12-26.

## Large-Codebase Practice Projection

- Layered context, LSP navigation and hook learning: the [shared state](../README.md#what-every-pin-shares).

## Plugin-alone Persistence

Windsurf (Devin Desktop) exposes **no vendor plugin or extension install surface**
that Apothem ships. The adapter writes a merged rules file at
`<project>/.devin/rules/apothem-rules.md` (the preferred surface;
`.windsurf/rules/` is the backward-compat fallback), the skills at
`~/.agents/skills/`, the rules and templates corpus at `~/.config/apothem/`,
nine agents as Devin Local subagents at `<project>/.devin/agents/`, and the hook
registration at `<project>/.devin/config.local.json` with its scripts under
`<project>/.apothem/support/windsurf/hooks/`, and authors no other cohort. There is no standalone-installable bundle; every artifact
requires the full `apothem install --harness windsurf --project <path>` engine run.

| Artifact class | Persists standalone? | Mechanism / limit |
|---|---|---|
| Rules | No — requires `apothem install` | The merged `apothem-rules.md` (carrying the embedded behavioral mandates) is written only by the engine into the preferred `.devin/rules/` directory (`.windsurf/rules/` backward-compat fallback). Nothing persists before that run. |
| Skills and commands | No — requires `apothem install` | The engine writes them as skills to the user-level `~/.agents/skills/`, one copy shared by every project and every tool that reads that folder. Nothing persists before that run. |
| Agents | No — requires `apothem install` | The engine writes nine of the twelve as Devin Local subagents to the project's `.devin/agents/`. Nothing persists before that run. |
| Workflows | No — adapter scope | The vendor documents workflows (`.devin/workflows/`, or the legacy `.windsurf/workflows/`) for the legacy Cascade agent only ("Devin Local does not support them"), and Desktop no longer starts Cascade conversations; the adapter authors none. |
| Hooks | No — requires `apothem install` | The engine writes the dispatcher to `<project>/.apothem/support/windsurf/hooks/` and registers SessionStart and PostToolUse in `<project>/.devin/config.local.json`. Nothing persists before that run, and Devin runs no hook while the workspace is in Restricted Mode. |
| MCP / Settings | No — operator-owned | `.devin/mcp_config.json`, `.devin/mcp_config.local.json` and `~/.config/devin/mcp_config.json` (MCP) and the shared `config.json` and `hooks.v1.json` are operator-owned; the adapter authors no entries. The Cascade `hooks.json` is not written. |

The Devin CLI documents plugins and team marketplaces, but Apothem ships no
Devin plugin, so a
plugin-alone story does not exist — the files `apothem install` writes are the
sole persistence surface.
