# Qwen Code Standard Convention Pin

## Snapshot

- Snapshot date: 2026-12-27
- Snapshot note (2026-12-27): the skills, commands, sub-agents, rules, output-styles, status-line, extension and tools pages were read, with the headless, hooks, settings, memory and extension-releasing pages at v0.32.0 (published 2026-12-26). `qwen` 0.32.0 installed the extension, listed the install's four hooks and reported no hook problem. Found: a skill's tool list is a session grant, sub-agents take `maxTurns`, the tool names `web_search` and `web_fetch`, and folders for rules and output styles (see Skills and the section after it). Arguments inside `!{...}` arrive shell-escaped as one word, so the `/apothem` command asks the model to run the shell tool instead.
- Snapshot note (settings page, 2026-12-25): the settings page was read in full; the latest npm release was 0.31.1. The keys the adapter writes (`general.gitCoAuthor.commit`, `general.gitCoAuthor.pr`, `mcpServers` and the hooks) agree with it. Added: the `QWEN_HOME` limit below, the permission-rule names (Skills) and the compaction settings (Long Context and Compaction).
- Snapshot note (2026-12-22): the Qwen Code v0.30.9 source (tag commit `07cb75e1f5f832789a375628bdbe96a836738a66`, published 2026-12-20) was compared with v0.29.0 for the files under Vendor Sources, and its hooks page (`docs/users/features/hooks.md`) and commands page were read at that tag. The skill keys, the skill folders, the extension command folder and the 23 hook events are unchanged. Changes found: new hook behaviour, and hook matcher names the next CLI refuses (see Hook Events below). Every other page keeps its 2026-11-28 reading.
- Snapshot note (2026-11-28): refreshed against `qwenlm.github.io/qwen-code-docs` (settings, commands, sub-agents, skills, hooks, MCP, `.qwenignore`) and the Qwen Code source. The 2026-10-02 adapter changes followed these pages: hook timeouts are written in seconds, the hook interpreter path is quoted, and the extension's `/apothem` command is Markdown, since TOML commands are deprecated. The 2026-10-24 refresh re-checked skills and hooks against the Qwen Code v0.26.0 source: a skill's tool allow-list is the `allowedTools` array, skills are also read from `.agents/skills/`, and hooks have 22 events (see Skills and Hook Events below). The 2026-11-28 refresh re-read every cited page (settings, commands, sub-agents, skills, hooks, MCP, `.qwenignore`, tools introduction, web search) and the Qwen Code v0.29.0 source (tag commit `e67a8f7b`, published 2026-11-28). Changed since 2026-10-24: hooks now have 23 events (`FileChanged` was added), and the skill `user-invocable` key is confirmed hyphenated in both the skills page and `parseUserInvocableField`, which settles the earlier `TODO(clarify)` (see Skills and Hook Events below). The tools pages restore a built-in `web_search` (see Web-Fetch below). Previous 2026-10-24, 2026-10-03.
- Adapter source: `src/apothem/harnesses/qwen_code/`
- Evidence level: vendor-doc pinned for `~/.qwen/settings.json`, `QWEN.md`
  (read by default, beside `AGENTS.md`), Markdown+YAML commands (TOML deprecated),
  `.qwen/skills/`, sub-agents (Markdown+YAML), `mcpServers`, settings hooks, and
  `.qwenignore`. The extension command-directory behavior is pinned to commit
  `a011f66944768e05b432a10548ffa4576f1d8ef8` of `FileCommandLoader.ts` and
  re-confirmed at v0.30.9 on 2026-12-22. The
  `settings.json` config renders directly (no Jinja template); the shipped
  instruction template is `templates/QWEN.md`. No vendor-native UI claim is made
  here. Docs pages are mutable — no-immutable-source exception for them.
- Home folder: `QWEN_HOME` moves Qwen Code's global folder away from `~/.qwen`
  (settings page, read 2026-12-25). The adapter always writes `~/.qwen/`, so with
  that variable set to another folder Qwen Code does not read the install.
- Official references:
  - <https://qwenlm.github.io/qwen-code-docs/en/users/configuration/settings/>
  - <https://qwenlm.github.io/qwen-code-docs/en/users/features/commands/>
  - <https://qwenlm.github.io/qwen-code-docs/en/users/features/sub-agents/>
  - <https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/>
  - <https://qwenlm.github.io/qwen-code-docs/en/users/features/hooks/>
  - <https://qwenlm.github.io/qwen-code-docs/en/users/configuration/qwen-ignore/>

## Web-Fetch / Browser-Retrieval Surface

- Capability: `web_fetch` = **partial**. The backing dimension for
  `rules/authoritative-referencing-access.md §2` step 1 ("a fetch or browser
  capability").
- Vendor-confirmed PARTIAL: qwen-code ships a built-in `web_fetch` tool (URL
  retrieval) and a built-in `web_search` tool that appears only when the
  session's provider can back it. The tools page lists `web_search` as
  "Available at startup when a supported provider can back it". The web-search
  page names two backends: DashScope (a server-side search call through the
  DashScope Responses API) and a Qwen Plus or Pro subscription sign-in (the
  Qwen MCP search service). It is on by default for a subscription,
  ModelStudio Standard or Token Plan keys, and QwenCloud Standard or Token Plan
  keys. It is off for the ModelStudio Coding Plan, third-party providers
  (OpenRouter, DeepSeek, ModelScope), other custom endpoints and local models,
  where the page points to MCP search servers instead, and off in bare and safe
  mode. A provider that cannot back it gets no tool and no warning. The
  `tools.webSearch.*` settings (`enabled`, `model`, `webExtractor`,
  `timeoutMs`, `allowedHosts`, `maxPerSession`) configure it. The older
  multi-provider tool (Tavily, Google, GLM, DashScope) and its `webSearch`
  settings block were removed. The `partial` subset boundary is: fetch always;
  built-in search only on a DashScope or Qwen subscription backend, MCP search
  otherwise.
- Evidence: vendor-doc-url
  <https://qwenlm.github.io/qwen-code-docs/en/developers/tools/introduction/>
  (`web_fetch` and `web_search` listed) and
  <https://qwenlm.github.io/qwen-code-docs/en/developers/tools/web-search/>
  (backends, settings, the removed tool; page last updated 2026-11-13);
  snapshot-id living docs; retrieved 2026-11-28. This replaces the
  commit-pinned 2026-06-21 reading, which said web search was MCP-only.

## Commit Attribution

- Vendor-confirmed: `general.gitCoAuthor.commit` (boolean, default `true`) adds
  a Co-authored-by trailer and a per-file attribution git note
  (`refs/notes/ai-attribution`) to commits made through Qwen Code, and
  `general.gitCoAuthor.pr` (boolean, default `true`) appends an attribution
  line to pull requests opened with `gh pr create`. The materializer writes
  both as `false` in `~/.qwen/settings.json` as defaults: the install
  (`install.py` `render_config`) leaves out a switch the operator already set,
  unless the install record shows Apothem wrote that same value, so the merge
  neither overwrites it nor records it as Apothem's, and uninstall leaves it in
  place. Older settings files carry a single boolean `general.gitCoAuthor`,
  which Qwen Code migrates; the install leaves such a value as it is.
- Not set by the adapter: `review.attribution` (boolean, default `true`) adds a
  footer naming the model and CLI version to what `/review` posts; `false` also
  drops the visible severity markers. The install leaves it to the operator,
  because switching it off also costs the severity markers.
- Evidence: <https://raw.githubusercontent.com/QwenLM/qwen-code/main/docs/users/configuration/settings.md>
  (living docs, no-immutable-source exception), read 2026-12-22. The boolean
  migration: <https://raw.githubusercontent.com/QwenLM/qwen-code/v0.29.0/packages/cli/src/config/migration/versions/v3-to-v4.ts>,
  read 2026-12-22.

## Browser and Computer Use

- Capability: `computer_use` = browser **vendor-mcp**, desktop **vendor-mcp**.
  The backing dimension for `rules/tool-use-discipline.md` §4 (the most
  direct tool first; desktop control only where nothing else reaches).
- Browser and desktop, vendor MCP server: Computer Use runs through the standalone Node REPL MCP server, registered in user settings (Node.js 22 or later), on macOS, Windows and Linux (X11 only); it handles browser tasks through the Qwen browser extension. The built-in tool list has no browser or desktop tool.
- Evidence: <https://qwenlm.github.io/qwen-code-docs/en/users/features/computer-use/> and <https://qwenlm.github.io/qwen-code-docs/en/developers/tools/introduction/> (living docs, no-immutable-source exception), read 2026-12-22.

## Vendor Sources

All retrieved 2026-11-28 unless a line says otherwise; the source files at v0.30.9 read 2026-12-22.

- <https://qwenlm.github.io/qwen-code-docs/en/users/configuration/settings/> (settings file locations, `context.fileName`, which the adapter does not set, `mcpServers`; page last updated 2026-11-15)
- <https://raw.githubusercontent.com/QwenLM/qwen-code/main/packages/core/src/utils/memory-constants.ts> (the default context files, `QWEN.md` then `AGENTS.md`; a `context.fileName` name or list replaces both; read 2026-12-25)
- <https://raw.githubusercontent.com/QwenLM/qwen-code/main/docs/users/features/memory.md> (Qwen Code also reads a repository's `AGENTS.md`; auto memory, on by default, and `/remember`, `/forget`, `/dream`; read 2026-12-25)
- <https://qwenlm.github.io/qwen-code-docs/en/users/features/commands/> (Markdown commands in `~/.qwen/commands/` and `.qwen/commands/`; TOML deprecated with a migration prompt; page last updated 2026-11-15)
- <https://qwenlm.github.io/qwen-code-docs/en/users/features/mcp/> (MCP: `mcpServers` in user or project `settings.json`, `command` / `httpUrl` / `url` transports; page last updated 2026-10-19)
- <https://qwenlm.github.io/qwen-code-docs/en/users/features/sub-agents/> (sub-agents: Markdown+YAML in `.qwen/agents/` and `~/.qwen/agents/`, `tools`, `disallowedTools` and `maxTurns` keys; read 2026-12-27)
- <https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/> (skills; read 2026-12-27)
- <https://github.com/QwenLM/qwen-code/blob/v0.32.0/docs/users/features/headless.md> (what a one-shot run needs to load a skill; read 2026-12-27)
- <https://qwenlm.github.io/qwen-code-docs/en/users/features/rules/> (rules folders and `paths:`; read 2026-12-27)
- <https://qwenlm.github.io/qwen-code-docs/en/users/features/status-line/> and <https://qwenlm.github.io/qwen-code-docs/en/users/features/output-styles/> (read 2026-12-27)
- <https://qwenlm.github.io/qwen-code-docs/en/users/features/hooks/> (hook events, matchers, timeouts in seconds, `CLAUDE_PROJECT_DIR`)
- <https://github.com/QwenLM/qwen-code/blob/v0.30.9/docs/users/features/hooks.md> (the same page at the pinned tag: hook output per event, `onFailure`, `if`, `hooks.disabled`)
- <https://github.com/QwenLM/qwen-code/pull/18960> and <https://github.com/QwenLM/qwen-code/pull/18971> (the tool names the next CLI refuses in settings; read 2026-12-22)
- <https://qwenlm.github.io/qwen-code-docs/en/users/configuration/qwen-ignore/> (`.qwenignore`, gitignore syntax, project root; page last updated 2026-10-19)
- <https://raw.githubusercontent.com/QwenLM/qwen-code/v0.30.9/packages/core/src/skills/types.ts> (`parseAllowedToolsField`, `parseUserInvocableField`)
- <https://raw.githubusercontent.com/QwenLM/qwen-code/v0.30.9/packages/core/src/config/storage.ts> (`SKILL_PROVIDER_CONFIG_DIRS`)
- <https://raw.githubusercontent.com/QwenLM/qwen-code/v0.30.9/packages/core/src/skills/skill-manager.ts> (skill base directories)
- <https://raw.githubusercontent.com/QwenLM/qwen-code/v0.30.9/packages/core/src/hooks/types.ts> (`HookEventName`)
- <https://raw.githubusercontent.com/QwenLM/qwen-code/a011f66944768e05b432a10548ffa4576f1d8ef8/packages/cli/src/services/FileCommandLoader.ts> (extension command directories; the v0.30.9 copy still reads the manifest `commands` key in `getExtensionCommandsPaths`)

## Context Files

- Default: Qwen Code loads `QWEN.md` and `AGENTS.md` from the user folder and the project. A `context.fileName` value, a name or a list, replaces that list, so the install writes none.
- Retirement: earlier installs wrote `"QWEN.md"` there. An update or uninstall removes it where the install record lists it (or predates ownership recording). Where an install replaced a value the user had, the record does not list the key: the value goes back from the backup that install took, but only while a compaction hook of those releases is still in the file. Without that proof the value stays and the run prints a notice (`context_setting.py`).

## Skills

Pinned to the Qwen Code v0.30.9 source (tag commit
`07cb75e1f5f832789a375628bdbe96a836738a66`, published 2026-12-20), retrieved
2026-12-22, and the skills page (last updated 2026-10-19), retrieved 2026-11-28.
First pinned to v0.26.0 on 2026-10-24.

- Tool list: Qwen Code reads the camelCase `allowedTools` key as a YAML list and
  ignores `allowed-tools`. The list is a grant, not a limit: when a skill loads,
  each entry becomes an allow rule for the rest of the session, in the syntax of
  `permissions.allow`, and in a one-shot `qwen -p` run the model cannot load a
  skill with `allowedTools` or `hooks` unless a rule such as `Skill(name)` allows
  it (headless page at v0.32.0, read 2026-12-27). The `native_skills` install
  mode therefore writes no tool list: every skill loads without a rule, and
  Qwen Code asks before a web search or a helper as it does anywhere else.
- Sub-agent files keep `tools` and `disallowedTools` in Qwen Code's tool names,
  where a list is a limit; Markdown commands carry only `description`.
- Discovery roots: `SKILL_PROVIDER_CONFIG_DIRS = ['.qwen', '.agents']`
  (`packages/core/src/config/storage.ts`), joined with the project root and with
  the home directory. Qwen Code reads `<project>/.qwen/skills/`,
  `<project>/.agents/skills/`, `~/.qwen/skills/` and `~/.agents/skills/`. A skill
  in a `.qwen` root wins over a same-named skill in the matching `.agents` root.
  The skills page also loads directories listed in `skills.directories` as
  personal skills, and orders name collisions project, then personal, then
  extension, then bundled.
  Apothem writes `~/.qwen/skills/`, so its copy shadows a same-named skill that
  another adapter wrote to `~/.agents/skills/` (the Codex adapter does). A stale
  comment in `skill-manager.ts` orders the roots `.qwen > .agent > .cursor`; the
  array is what runs. `.claude/skills` is not a default root.
- User-invocable key: Qwen Code reads `user-invocable`, which hides a skill from
  the `/` picker when it is `false` (`parseUserInvocableField` in
  `packages/core/src/skills/types.ts` and the skills page, re-read 2026-12-27).
  The `native_skills` mode writes that name for the source's `userInvocable`. The
  skills page also reads `disable-model-invocation`, which the corpus writes
  hyphenated.

## Rules, Status Line and Output Styles

Read 2026-12-27.

- Rules folders: `~/.qwen/rules/` (or `$QWEN_HOME/rules/`) and, in a trusted
  workspace, `<project>/.qwen/rules/`, with their subfolders. A rule without a
  `paths:` list is part of the system prompt from the first request; one with
  `paths:` joins once a tool call reads or edits a matching file. An extension's
  `rules/` folder may hold only rules with `paths:`.
- What Apothem does: its rules stay reference files under
  `~/.qwen/.apothem/support/rules/`, named by the block in `QWEN.md`, and the
  install writes nothing to `~/.qwen/rules/`.
- Status line: a `statusLine` object under `ui` in `~/.qwen/settings.json` runs a
  command. Output styles: Markdown files in `~/.qwen/output-styles/`. Apothem
  writes neither.

## Hook Events

Pinned to the Qwen Code v0.30.9 source and the hooks page at that tag, retrieved
2026-12-22. First pinned to v0.26.0 (22 events) on 2026-10-24.

- Qwen Code defines 23 hook events (the `HookEventName` enum in
  `packages/core/src/hooks/types.ts`; the hooks page table lists the same 23):
  `PreToolUse`, `PostToolUse`, `PostToolUseFailure`, `PostToolBatch`,
  `Notification`, `UserPromptSubmit`, `UserPromptExpansion`, `SessionStart`,
  `Stop`, `MessageDisplay`, `SubagentStart`, `SubagentStop`, `PreCompact`,
  `PostCompact`, `SessionEnd`, `SessionDelete`, `PermissionRequest`,
  `PermissionDenied`, `StopFailure`, `TodoCreated`, `TodoCompleted`,
  `InstructionsLoaded`, `FileChanged`. `FileChanged` is new since the v0.26.0
  reading.
- Twenty of the 23 share a name with a Claude Code event (Claude Code also has
  `FileChanged`). `SessionDelete`,
  `TodoCreated` and `TodoCompleted` do not; Claude Code names the todo events
  `TaskCreated` and `TaskCompleted`.
- Apothem emits `SessionStart`, `PreToolUse` and `Stop`. All three are among the 23, so none is dead config, and none is one of
  the three Qwen Code-only names. A unit test fails when the materializer emits
  a name outside its list of the 23 events.
- Output per event: a `Stop` or `SubagentStop` hook's `additionalContext`
  continues the turn with that text, and a `PreCompact` hook can stop the
  compaction (`decision` `block` or `deny`, or exit code 2); both from v0.29.2.
  `PreCompact` `additionalContext` or plain text becomes extra instructions for
  the summary, cut to 4,000 characters for all hooks together
  (`packages/core/src/services/chatCompressionService.ts`); it would steer the
  summarizer, which cannot write files. `PostCompact` output is ignored. The
  adapter registers neither event, because nothing it prints there reaches the
  model as guidance. After a compaction Qwen Code fires `SessionStart` with the
  `source` `compact` (the hooks page), and the bootstrap prints the recovery text
  for that source. TODO(clarify): not yet confirmed in a live session.
- Failure and conditions: a command or HTTP hook takes `onFailure`, `continue`
  (the default) or `block` (from v0.29.4), and a hook takes an `if` permission
  rule (from v0.29.9). From v0.30.0 `hooks.disabled` turns single hooks off, and
  a failing hook on an event it cannot block is muted for the session; a
  synchronous hook on a blocking event, such as `PreToolUse`, never is. The
  adapter sets neither key.
- Timeouts: the hooks page gives command, HTTP and prompt hook timeouts in
  seconds (defaults 60, 600 and 30); a command-hook value of 1000 or more is
  still read as milliseconds for backward compatibility.
- Matchers: the next Qwen Code CLI (`packages/qwen` in the same repository, not
  published yet on 2026-12-22) stops at startup with exit code 52 when a tool
  hook's matcher matches a 0.28 tool name but not the tool that replaced it
  (pull requests #18960 and #18971). There `run_shell_command` is `Bash` and
  `write_file` (display name `WriteFile`) is `Write`, so the adapter writes
  `^(run_shell_command|Bash)$` and `WriteFile|Write|Edit`, which name the tools
  of both CLIs.
- Claude Code compatibility: the hooks page accepts Claude Code tool names in a
  matcher (`"Bash"` and `"Write|Edit"` work unchanged; the matcher is an
  unanchored regex) and sets `CLAUDE_PROJECT_DIR` alongside `QWEN_PROJECT_DIR`. It does not state that the hook input and output JSON
  match Claude Code's, so this pin does not claim it.

## Usage Signals

- Usage signal: **none usable**, so Apothem registers no [usage pause](https://apothem.ahmedgad.com/docs/reference/hooks/#usage-pause) here; the save-state guidance in `rules/context-management.md` is the fallback.
- What exists: the status line's JSON has the context window and session metrics, and the `Stop` hook has `context_usage`, `context_limit` and `input_tokens`; `rate_limit` is only a matcher of `StopFailure`, after the limit is hit. No field has a quota. The hooks page was read in its first 100,000 characters.
- Evidence: <https://qwenlm.github.io/qwen-code-docs/en/users/features/status-line/> and <https://github.com/QwenLM/qwen-code> `docs/users/features/hooks.md`, read 2026-12-23.

## Discovery Targets

- None. No capability cell for this harness is discovery-pending.

## Long Context and Compaction

- Status: profile-managed.
- Mechanism: Apothem keeps full-suite `/plan-execute` runs continuous by externalizing state to `.apothem/plans/`, compacting or restarting the harness session at phase boundaries as needed, and restoring via the Blind Bootstrap sequence.
- Vendor compaction: automatic, at most at `context.autoCompactThreshold` (default 0.85) of the window; a small window may compact earlier. `context.autoCompactTokenLimit` (unset) adds a limit in tokens. It also starts after 20 images returned by tools (`model.chatCompression.screenshotTriggerThreshold`). `compactionModel` picks the model; empty uses the main one.
- Old tool results: cleared after 60 idle minutes (`context.clearContextOnIdle.toolResultsThresholdMinutes`), keeping the last 5.
- Memory: Qwen Code's own auto memory is in `~/.qwen/projects/<encoded-workspace-path>/memory/`. `memory.enableManagedAutoMemory` controls saving and `memory.enableManagedAutoDream` the periodic cleanup.
- Model, effort and planning controls: in `src/apothem/lib/harness_model_controls.py`. Evidence: <https://github.com/QwenLM/qwen-code> `docs/users/configuration/settings.md`, `docs/users/features/sub-agents.md` and `docs/users/features/commands.md`, read 2026-12-26.
- Plan Mode: read-only analysis that ends in a plan. `/plan`, `/approval-mode` or `tools.approvalMode: "plan"` turns it on; it is not the default.
- Parallel work: subagents nest five deep, `model.maxSubagentDepth` (1 to 100). The settings page gives no limit on how many run at once. Forks share the parent's request prefix, so the provider's cached copy of it is reused; a fork cannot start subagents.
- Evidence: <https://github.com/QwenLM/qwen-code> `docs/users/configuration/settings.md` (read in full 2026-12-25) and <https://qwenlm.github.io/qwen-code-docs/en/users/features/memory/>, and `docs/users/features/sub-agents.md` and `docs/users/features/approval-mode.md` in that repository, read 2026-12-23.
- Adapter boundary: the install sets none of these keys; `rules/context-management.md` has the state handoff.

## Large-Codebase Practice Projection

- Layered context, LSP navigation and hook learning: the [shared state](../README.md#what-every-pin-shares).

## Plugin-alone Persistence

Qwen Code exposes a vendor extension surface (`qwen extensions install`). The
repo root IS the extension root: `qwen-extension.json` (manifest), `QWEN.md`
(the manifest's `contextFileName` anchor), and `qwen-commands/apothem.md`, which
the manifest's `commands` key names as the extension's command directory. The
shared `commands/` directory keeps the Gemini CLI extension's TOML command; the
`commands` key keeps Qwen Code from reading that deprecated TOML file (the key
is read by `getExtensionCommandsPaths` in
<https://raw.githubusercontent.com/QwenLM/qwen-code/a011f66944768e05b432a10548ffa4576f1d8ef8/packages/cli/src/services/FileCommandLoader.ts>,
retrieved 2026-10-02; a Qwen Code build without the key falls back to
`commands/` and still finds the TOML command). Installing the extension *alone* — without running
`apothem install` — persists only what the vendor extension surface carries; the
full per-target cohort still requires the engine, which converts each Apothem
artifact to its Qwen-native shape (Markdown+YAML commands/agents, `.qwen/skills/`).

| Artifact class | Persists extension-alone? | Mechanism / limit |
|---|---|---|
| Context anchor (rules-as-text) | Yes | `QWEN.md` is loaded as session context by the manifest's `contextFileName`; it now embeds the core engineering disciplines (Plans-Locality, Authority hygiene, Definitiveness, Production-ready, Plain-language) so those directives persist as context text. |
| Commands | Bootstrap only | The bundled `/apothem` command (`qwen-commands/apothem.md`, Markdown with a `description` frontmatter key) persists; it has the model run `npx @ahmed-g-gad/apothem` with the shell tool, which asks first. The full converted command cohort (`~/.qwen/commands/`) requires `apothem install`, and the engine converts it to the Markdown+YAML shape. Qwen Code documents TOML commands as deprecated and shows a migration prompt when it finds one, so the Qwen extension no longer reads the Gemini TOML file. |
| Skills | No — requires `apothem install` | The extension manifest bundles no skills; `~/.qwen/skills/*/SKILL.md` lands only via the engine, without a tool list. |
| Rules (as native primitive) | No | The extension carries no rules folder. Apothem rules persist as the `QWEN.md` context text above, or as the CLI-installed `~/.qwen/.apothem/support/rules/` reference tree; the install does not use the native `~/.qwen/rules/`. |
| Hooks | No — requires `apothem install` | The adapter's materializer authors the native `settings.json` `hooks` block (SessionStart, PreToolUse, Stop, all among Qwen Code's 23 events); the extension manifest bundles none, so hooks land only via the engine run. Hook helper material lands under `~/.qwen/.apothem/support/hooks/`. |
| MCP servers | No — requires `apothem install` | The adapter's materializer projects the profile's MCP inventory into the native `settings.json` `mcpServers` block; the extension manifest authors no MCP entries, so they land only via the engine run. |
| Tools / settings | No — requires `apothem install` | `~/.qwen/settings.json` is materializer-rendered by the engine (co-author switches, hooks, MCP); the extension manifest writes none of it. |

Bundle wiring status: the extension bundle persists the context anchor + the
`/apothem` bootstrap command. Embedding the full converted command, skill, and
sub-agent cohort into the extension package is a documented future enhancement —
the conversion logic lives in the engine (`markdown_commands` / `qwen_agents`
modes in `propagation-manifest.yaml`), so a build step that pre-renders those
into a bundled `commands/` + `.qwen/` tree would let the extension carry the
cohort without a post-install engine run.
