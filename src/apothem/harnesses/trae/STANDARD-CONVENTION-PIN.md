# Trae Standard Convention Pin

## Snapshot

- Snapshot date: 2026-11-28
- Snapshot note (full re-read): every page cited below was re-read on 2026-11-28 from the document JSON the pages ship. The English pages all carry `updated_at` 2026-11-06 (a site-wide republish); the English changelog carries 2026-11-12, newest entry TRAE v3.6.13 of 2026-10-31. The Chinese-edition skills page carries 2026-11-18 and the Chinese changelog 2026-11-25, newest entry TRAE v3.4.21 of 2026-11-17. Every claim below still holds. New since the last snapshot: the English site documents native commands (`.trae/commands/`, `~/.trae/commands/`), a hooks configuration reference, the Agent window alongside the IDE window after TraeWork and TraeCode merged into the all-new TRAE, and a WebFetch tool; each is recorded below. Previous 2026-11-02.
- Snapshot note (moved pages): the Chinese-edition skills page and changelog moved from `docs.trae.cn/ide/skills` and `docs.trae.cn/ide/changelog` to `docs.trae.cn/ide_skills` and `docs.trae.cn/ide_changelog`. Both were read on 2026-11-02 from the document JSON the pages ship (skills `updated_at` 2026-10-09; changelog 2026-11-02, newest entry TRAE v3.4.12 of 2026-10-30), and both still carry the claims below. Previous 2026-10-28.
- Snapshot note (review): the Chinese-edition skills page and changelog (`docs.trae.cn`) were read on 2026-10-28 for the global skills folder. Previous 2026-10-27.
- Snapshot note (agents): the adapter now installs Apothem's agents as Trae subagents in `<project>/.trae/agents/`. The Subagents page (English, `updated_at` 2026-10-09; Chinese, 2026-10-22), the built-in Agent page and the changelog (2026-10-22) were read on 2026-10-27 from the document JSON the pages ship, the same method as the rules page. Previous 2026-10-24.
- Snapshot note (skills): the adapter now installs skills and command skills at Trae's own `~/.trae/skills/` and the rules and templates corpus at `~/.config/apothem/`. The skills claims were read on 2026-10-24 from the English page through a text-extraction proxy (the page does not render without a browser) and from the Chinese-edition page directly.
- Snapshot note: the docs site renders its text in the browser, so a plain text extractor sees no body, and its `llms.txt` and `.md` variants redirect to a landing page. The rules page's text ships as document JSON inside the page HTML; the rules claims below were read from that text on 2026-10-03. The MCP claims were read the same way on 2026-11-28 (see MCP and custom agents below). Previous 2026-06-25.
- Snapshot note (2026-11-29 follow-up): the commands page was read again; the adapter keeps shipping commands as skills, and the reason is recorded under Commands.
- Adapter source: `src/apothem/harnesses/trae/`
- Evidence level: every cited page (rules, skills, commands, Subagents, built-in Agent, custom agents, hooks overview and configuration reference, MCP overview, Add MCP servers, the all-new TRAE notice, both changelogs and the Chinese-edition skills and Subagents pages) re-read 2026-11-28 (living docs; no-immutable-source exception). The `Trae-AI/TRAE` repository lists no IDE source, so `docs.trae.ai` is the only primary source. No vendor-native UI claim is made here.

## Official Surface Refresh

- Config-root note: the Trae workspace rules directory is `.trae/rules/`
  (project scope); global rules live under `~/.trae/user_rules`
  (`%userprofile%/.trae/user_rules` on Windows), and the rules directory reads
  subfolders up to three levels deep. Re-checked 2026-10-02, 2026-10-03 and
  2026-11-28 against <https://docs.trae.ai/ide/rules>, which no longer names a
  `project_rules.md` anchor. The page now also reads a `.trae/rules/` folder
  (and an `AGENTS.md`) inside any project subfolder, applied when files in
  that folder are mentioned or read, and documents creating project rules from
  the Agent window by writing Markdown files into `.trae/rules/`. The adapter is project-scope and writes a dedicated
  `<project>/.trae/rules/apothem-rules.md` file and, for the user's standing
  instructions, `~/.trae/user_rules/apothem-user-instructions.md`
  (`lib/harness_instruction_files.py`); it never clobbers other rule files in
  those directories or the global rules.
- Rule activation (re-checked 2026-10-02, 2026-10-03 and 2026-11-28, same page): a project rule's
  application mode is carried by its frontmatter `alwaysApply` property
  (`true` for Always Apply), with `description` (intelligent apply) or `globs`
  (file-pattern apply) for the other modes. The template emits
  `alwaysApply: true` plus a `description`, as the first content in the file.
  `trigger` is a Windsurf key that Trae does not document. The page also
  documents a `scene: git_message` field for commit-message rules and imports
  a project's `AGENTS.md`, `CLAUDE.md`, and `CLAUDE.local.md`.
- MCP is recognized: `.trae/mcp.json` is operator-owned; the adapter recognizes
  it but does not author entries. `capabilities.yml` `mcp_servers` and the
  shared capability matrix were set accordingly.
- Workspace rules are a `.trae/rules/*.md` directory of Markdown files, not a
  single file; `layered_context_surface` matches.
- Skills (re-read 2026-10-24 and 2026-11-28): project skills live in `.trae/skills/` and
  global skills in `~/.trae/skills/` (`%userprofile%/.trae/skills` on Windows),
  each defined by a `SKILL.md`. The cross-tool `.agents/skills/` folder is read
  only after the setting `Enable .agents Skills Directory` is switched on, and
  `.trae/skills/` wins a name collision; the English page documents
  `~/.agents/skills/` nowhere. The adapter therefore writes Apothem's skills,
  plus its commands wrapped as skills, to `~/.trae/skills/` and not to the
  cross-tool folder.
  TODO(clarify): the vendor docs do not say how Trae treats a `SKILL.md`
  frontmatter key it does not list. The shared emission sets `user-invocable`,
  `disable-model-invocation`, `allowed-tools`, `argument-hint`, and a
  `metadata` map; probe Trae with the full set before a release and, if it
  rejects extras, change `SHARED_TOPLEVEL_KEYS` in `install_driver_shared.py`.
- Skills user folder (Chinese-edition pages read 2026-10-28 and re-read
  2026-11-02 and 2026-11-28 at their new addresses; English page read
  2026-10-27 and re-read 2026-11-28): the editions
  disagree. The English
  skills page (`docs.trae.ai`) gives `~/.trae/skills` (`%userprofile%/.trae/skills`
  on Windows); the Chinese-edition skills page (`docs.trae.cn`, TRAE CN) gives
  `~/.trae-cn/skills` (`%userprofile%/.trae-cn/skills`) and names no
  `~/.trae/skills`. The Chinese changelog's TRAE CN v3.3.63 entry (2026-06-04)
  says, for the personal edition only, that the global skills directories of
  TRAE CN and the international TRAE are compatible. The English changelog has
  no 3.3.6x entry because it numbers the same releases 3.5.6x, so the
  earlier note that neither changelog has a 3.3.63 entry held only for the
  English one. The adapter writes `~/.trae/skills` only, which that entry
  supports for the personal edition of TRAE CN.
  TODO(clarify): whether a TRAE CN install other than the personal edition reads
  `~/.trae/skills`; the changelog entry limits the compatibility to the personal
  edition.
- Commands (read 2026-11-28): Trae has a native command surface, added in
  v3.5.54 (2026-04-28). Project commands live in `.trae/commands/` (nested up
  to three levels, v3.5.56) and global commands in `~/.trae/commands/`
  (`%userprofile%/.trae/commands` on Windows), one `<name>.md` per command
  with a name, a description and the instructions below `---`; the user runs
  one by typing `/` in the chat box. The Agent window also creates commands,
  scoped Local or Cloud. The adapter does not write this folder: it wraps
  Apothem's commands as skills in `~/.trae/skills/` (`custom_command_support:
  "skills"`). Decided 2026-11-29, after reading
  <https://docs.trae.ai/ide/slash-commands> again (the document JSON the page
  ships): the commands stay skills, because the page does not give the command
  file's format. It names three fields, Name ("automatically populated with the
  command name"), Description and Instructions ("Below `---`, define the
  specific actions"), as the labels of the Create Command form, and spells no
  frontmatter key, no argument placeholder, no tool list and no rule for a
  command and a skill of one name. Apothem's commands carry `argument-hint`,
  `disable-model-invocation` and `allowed-tools`, and a long command is split
  into a `SKILL.md` and `references/` files, which a single command file cannot
  hold and a skill folder does. Writing both would list
  each command twice. Re-check when the page shows a command file's
  frontmatter.
- Agents (read 2026-10-27, re-read 2026-11-28): a subagent is one Markdown file with YAML
  frontmatter (standard YAML, no BOM) and the system prompt as the body. The
  project folder is `{project_folder}/.trae/agents/<name>.md`, corroborated by
  the changelog entry for v3.5.67 (2026-06-17). A project subagent overrides a
  user subagent of the same name. The adapter writes the project folder only,
  one `<name>.md` per Apothem agent, and a same-named file you wrote there is
  backed up before it is replaced.
- Agent keys: `name` (required; starts with a letter, letters, digits and
  hyphens only, ends with a letter or digit, at most 50 characters) and
  `description` (required; it is the text Trae matches against the request, and
  a file without it cannot be parsed). `tools` and `disallowedTools` are
  comma-separated strings, not YAML lists; `disallowedTools` wins when a tool
  is in both, and an empty `tools` string disables every tool. Also documented
  are `model` (limited to TRAE's built-in model ids) and `mcpServers` (a YAML
  list of servers already configured in the IDE). The adapter writes `name`,
  `description`, `tools` and `disallowedTools` only. It writes no `model` (the
  subagent then uses the model chosen for the Agent in the chat box) and no
  `mcpServers`.
- Agent tools: the vocabulary is Bash, Edit, Glob, Grep, Read, Skill,
  TodoWrite, WebFetch, WebSearch, Write and LSP, plus
  `mcp__<server_name>__<tool_name>` together with `mcpServers`. This is not the
  hook matcher vocabulary (where Bash is RunCommand). The `tools` and
  `disallowedTools` fields carry a source tool only when its name is in that
  list, in the source order, so MultiEdit, NotebookEdit, PowerShell, Monitor,
  Agent, Artifact, TaskCreate and TaskUpdate are left out. A source with `tools`
  is never widened: an allowlist that loses every name is written as an empty
  string instead of being omitted.
- Feature gate: the English page says Settings > Beta > Subagents > Enable
  Subagents Directory must be on. The Chinese page, updated later, says the
  feature is usually on by default. Which applies to the current international
  build is unverified, so the docs page for this adapter names the switch.
- The Subagents page documents no read of `.claude/agents/`, `~/.claude/agents/`
  or `.agents/agents/`, and no turn-limit key, so `maxTurns` is not written.
- TODO(clarify): the Subagents page documents the user folder as
  `~/.trae-cn/agents/` (`%userprofile%/.trae-cn/agents/` on Windows), in both
  editions, while every other user path on the English site uses `~/.trae/`. Which
  of `~/.trae/agents/` and `~/.trae-cn/agents/` an international install reads is
  unverified, so the adapter writes no user-level agents folder.
- TODO(clarify): the docs do not say how Trae treats a frontmatter key it does
  not list, or an invalid `model` value.
- TODO(clarify): whether a `tools` entry that is not in the vocabulary (for
  example NotebookEdit) is ignored or rejected is unverified; the adapter leaves
  such names out.
- TODO(clarify): whether `.trae/agents/` applies to the Agent window of the
  merged "all-new TRAE" (v3.6.x) as it does to the IDE window; the Agent window
  pages carry no subagent text.
- The vendor also documents custom agents created in the UI
  (`docs.trae.ai/ide/agent`, shared by link or imported from one, no file
  surface), hooks (`hooks.json`, changelog v3.5.66), `AGENTS.md`, and MCP
  (`.trae/mcp.json`, three transport types). The adapter authors none of
  those. The custom agents on that page are a different feature from the
  Markdown subagents in `.trae/agents/` the adapter writes: they are built in
  the Create Agent panel with a prompt, MCP servers and built-in tools, and
  the page names no file for them. The project `.trae/skills/` folder stays
  operator-owned.
- MCP and custom agents (re-read 2026-11-28 from the document JSON the pages
  ship): the MCP overview (`updated_at` 2026-10-22) names the stdio, SSE and
  Streamable HTTP transports. The Add MCP servers page (`updated_at`
  2026-11-06) adds servers from the MCP settings or a raw `mcp.json`, and a
  project's servers live in `<project>/.trae/mcp.json` once the Project MCP
  switch under Settings > MCP is on. The custom-agent page (`updated_at`
  2026-11-06) matches the item above. The Add MCP servers page also scopes
  global servers added from the Agent window as Local or Cloud, and the
  Project MCP switch is an IDE-window setting.
- Hooks (read 2026-11-28 from the hooks overview and the hook configuration
  reference, both `updated_at` 2026-11-06; hooks arrived in v3.5.66): global
  hooks live in `~/.trae/hooks.json` (`%userprofile%/.trae/hooks.json` on
  Windows) and project hooks in `<project>/.trae/hooks.json`. The file is
  `{"version": 1, "hooks": {"<EventName>": [{"matcher", "loop_limit",
  "hooks": [{"type": "command", "command", "timeout"}]}]}}`. The six events
  are SessionStart, UserPromptSubmit, PreToolUse, PostToolUse, Stop and
  Notification; commands read JSON on stdin and exit code 2 blocks where the
  event allows it. The matcher tool names are Read, Write, Edit, Glob, Grep,
  LS, RunCommand, WebSearch, WebFetch, AskUserQuestion, Skill and
  `mcp__<serverName>__<toolName>`. Trae can also import Claude Code hooks from
  `~/.claude/settings.json`, `.claude/settings.json` and
  `.claude/settings.local.json` behind a switch, and runs hooks in a sandbox or
  locally by a setting. The adapter authors no hooks.
- Lifecycle (read 2026-11-28): TraeWork and TraeCode were merged into the
  all-new TRAE, one app with an Agent mode (the Agent window) and an IDE mode,
  on desktop, web and mobile. The English changelog's newest entry is v3.6.13
  (2026-10-31). The rules, skills, commands, MCP and hooks pages document both
  windows; the Subagents page still documents the IDE window only.

## Web-Fetch / Browser-Retrieval Surface

- Capability: `web_fetch` = **yes**. The backing dimension for
  `rules/authoritative-referencing-access.md §2` step 1 ("a fetch or browser
  capability").
- Vendor-confirmed: the Subagents page lists WebFetch ("Fetches webpage
  content") and WebSearch ("Searches the web") among the tools an agent can
  call, and the hook configuration reference lists the same two under its
  Network tool category.
- Evidence: vendor-doc-url <https://docs.trae.ai/ide/subagents> and
  <https://docs.trae.ai/ide/hook-configuration-reference>; snapshot-id living
  docs (`updated_at` 2026-11-06); snapshot-date 2026-11-28.

## Tool Presence Signals

- Executable: none documented. `apothem install` looks for `~/.trae`, then for `~/.trae-cn`.
- Limit: the pages under Vendor Sources name no command and no install folder, so detection rests on the two configuration folders, and an install that has never run is not detected.
- Evidence: the pages under Vendor Sources, at the dates given there.

## Browser and Computer Use

- Capability: `computer_use` = browser **built-in**, desktop **via-mcp**.
  The backing dimension for `rules/tool-use-discipline.md` §4 (the most
  direct tool first; desktop control only where nothing else reaches).
- Browser, built-in: the AI can control the IDE's built-in browser when Settings > Browser allows it, and can route web tasks to Chrome through the vendor's browser extension; the Chat agent cannot control the browser.
- Desktop, via MCP: no desktop-control tool is documented; an MCP server in `.trae/mcp.json` can add one.
- Evidence: <https://docs.trae.ai/ide/browser-use> (living docs, no-immutable-source exception), read 2026-12-22.

## Vendor Sources

- <https://docs.trae.ai/ide/rules> (rules directories, activation, nesting;
  retrieved 2026-10-03, re-read 2026-11-28)
- <https://docs.trae.ai/ide/skills> (skills; retrieved 2026-10-24, re-read 2026-11-28, the folder the adapter writes)
- <https://docs.trae.ai/ide/slash-commands> (native commands in `.trae/commands/` and `~/.trae/commands/`; retrieved 2026-11-28)
- <https://docs.trae.ai/ide/subagents> (subagent file format, keys, tool vocabulary, project and user folders; retrieved 2026-10-27, re-read 2026-11-28, the folder the adapter writes agents to)
- <https://docs.trae.ai/ide/built-in-agent> (the built-in Agent invokes custom agents and Markdown subagents; retrieved 2026-10-27, re-read 2026-11-28)
- <https://docs.trae.ai/ide/automate-actions-with-hooks> (hook events, global and project hooks, Claude Code import; retrieved 2026-11-28)
- <https://docs.trae.ai/ide/hook-configuration-reference> (`hooks.json` paths, format, matcher tool names; retrieved 2026-11-28)
- <https://docs.trae.ai/ide/traework-to-traecode-data-migration> (TraeWork and TraeCode merged into the all-new TRAE; retrieved 2026-11-28)
- <https://docs.trae.ai/ide/changelog> (v3.5.67 adds the `.trae/agents` directory and its switch; v3.5.66 adds hooks; v3.5.54 adds commands; retrieved 2026-10-27, re-read 2026-11-28)
- <https://docs.trae.cn/ide_skills#991b40ad> (Chinese-edition skills page, its skills-folder section: global skills at `~/.trae-cn/skills`, and no `~/.trae/skills`; moved from `/ide/skills`; retrieved 2026-11-02, re-read 2026-11-28)
- <https://docs.trae.cn/ide_changelog#70a158ea> (Chinese-edition changelog, the 2026-06-04 entry: TRAE CN v3.3.63, global skills directories compatible with the international edition, personal edition only; the 2026-06-17 entry, v3.3.67, loads `.trae/agents` behind the Beta switch; moved from `/ide/changelog`; retrieved 2026-11-02, re-read 2026-11-28)
- <https://docs.trae.cn/ide_subagents> (Chinese-edition Subagents page: the feature is usually on by default, user folder `~/.trae-cn/agents/`; re-read 2026-11-28)
- <https://docs.trae.ai/ide/agent> (custom agents created in the UI, no file surface; retrieved 2026-11-28)
- <https://docs.trae.ai/ide/model-context-protocol> (MCP overview, transports; retrieved 2026-11-28)
- <https://docs.trae.ai/ide/add-mcp-servers> (adding servers, project `.trae/mcp.json` behind the Project MCP switch; retrieved 2026-11-28)

## Discovery Targets

- Discovery target: mcp_servers by 2027-10-15 — re-read the Trae skills, agents,
  and MCP pages, confirm the claims above, and re-review whether Apothem should
  render the profile's MCP inventory into `.trae/mcp.json` or keep naming it as
  operator-owned. Decided 2026-11-28: not now. Apothem does not manage MCP
  servers; users keep their own MCP configuration, and the adapter authors no
  entries. The date is the re-review, staggered across the pins so they do not
  all fall due together.

## Long Context and Compaction

- Status: profile-managed, as [the harness contract](../README.md#what-every-pin-shares) describes.
- Vendor compaction: automatic when the context exceeds the window, and a Compact button. Evidence: <https://docs.trae.ai/ide/context-compaction>, read 2026-12-25.
- Vendor memory: `~/.trae/memory/user_profile.md` and `~/.trae/memory/projects/{project_path}/project_memory.md`, switched on in Settings, Rules & Memories. Evidence: <https://docs.trae.ai/ide/memories>, read 2026-12-25 through a search extract, since the page is rendered by script.
- Model, effort and planning controls: in `src/apothem/lib/harness_model_controls.py`. Evidence: <https://docs.trae.ai/ide/auto-mode>, <https://docs.trae.ai/ide/models> and <https://docs.trae.ai/ide/subagents>, read 2026-12-26.

## Large-Codebase Practice Projection

- Layered context, LSP navigation and hook learning: the [shared state](../README.md#what-every-pin-shares).

## Plugin-alone Persistence

Trae exposes **no vendor plugin or extension install surface** that Apothem
ships. The adapter writes a merged rules file at
`<project>/.trae/rules/apothem-rules.md` (alongside, never clobbering, the
operator's other project rules or the `~/.trae/user_rules` global rules), the
agents at `<project>/.trae/agents/`, the skills at `~/.trae/skills/`, and the
rules and templates corpus at `~/.config/apothem/`, and authors no other
cohort.
There is no standalone-installable bundle; every artifact requires the full
`apothem install --harness trae --project <path>` engine run.

| Artifact class | Persists standalone? | Mechanism / limit |
|---|---|---|
| Rules | No — requires `apothem install` | The merged `apothem-rules.md` (carrying the embedded behavioral mandates) is written only by the engine into the vendor-native `.trae/rules/` directory. Nothing persists before that run. |
| Skills and commands | No — requires `apothem install` | The engine writes them as skills to the user-level `~/.trae/skills/`. Nothing persists before that run. |
| Agents | No — requires `apothem install` | The engine writes them as subagents to the project's `.trae/agents/`. Nothing persists before that run. |
| Hooks / MCP / Settings | No — operator-owned | `.trae/mcp.json` (MCP) is operator-owned; the adapter authors no entries. Trae documents `~/.trae/hooks.json` and `<project>/.trae/hooks.json`; the adapter authors none. |

Apothem ships no Trae plugin or extension, so the files `apothem install` writes
are the sole persistence surface.
