# CodeBuddy Standard Convention Pin

## Snapshot

- Snapshot date: 2026-12-27
- Snapshot note (2026-12-27): the CLI pages, the IDE release notes and the changelog were read again. CodeBuddy Code is at 2.192.0 (2026-12-25) and the IDE at 5.1.0 (2026-12-18), which renamed the IDE to WorkBuddy Code; the CLI pages still say CodeBuddy Code, and the `.codebuddy` folders and the package name are unchanged. Added pages: <https://www.codebuddy.cn/docs/cli/tools-reference>, <https://www.codebuddy.cn/docs/cli/skills>, <https://www.codebuddy.cn/docs/cli/env-vars>, <https://www.codebuddy.cn/docs/ide/User-guide/preview> and <https://www.codebuddy.cn/docs/ide/release-notes/release-notes>.
- Skill list limits (env-vars page, read 2026-12-27): each description in the model's skill list is cut at 200 characters by default, and the whole list has a budget of 10,000 characters. Every skill Apothem offers to the model stays within 200; the longer ones carry `disable-model-invocation: true` and are not in that list.
- Snapshot note (IDE 5.0, 2026-12-22): the vendor pages under Vendor Sources were read again on 2026-12-22, except the Chinese mirror of the hooks page. CodeBuddy Code is at 2.191.3 (2026-12-15), and the IDE reached 5.0.0 on 2026-12-04, with its Rules, Subagents and hooks pages rewritten and a new upgrade page (<https://www.codebuddy.ai/docs/ide/Getting-Started/Upgrade-5.0>). The IDE now documents flat `.md` rule files, the `disallowedTools` and `maxTurns` agent keys, what a removed tool name does and what `tools: []` means, so two open questions close and two narrow. The two products differ on the key a PreToolUse hook rewrites input with (see Hooks). IDE 5.0 also rejects an imported skill without valid YAML, `name` and `description`, ignores `disable: true` in a `SKILL.md`, and may run commands on Windows through PowerShell instead of `Bash`, which matters to any later `Bash` matcher or an agent whose only shell tool is `Bash`. In CodeBuddy Code, 2.181.0 renamed plugin MCP tools, so older hook matchers no longer match them (Apothem ships no CodeBuddy plugin), and 2.188.0 stopped losing plain-text SessionStart and UserPromptSubmit output. The changelog and the IDE release notes were searched by keyword, not read in full, and neither product was run. Previous 2026-11-28.
- Snapshot note (full re-read): every vendor page listed under Vendor Sources was re-read on 2026-11-28, through the vendor site and, for the hooks page, its official Chinese mirror. Every claim below still holds, with these corrections and additions: the hooks page gives a stdin example for its ten matrix events but an exit-code row for nine (PostCompact is observational and has none); the plugins-reference event table now lists 26 events with a one-line trigger each (the hooks overview still names 27, adding `Setup`); the hooks page's frontmatter section names four hook types (`command`, `prompt`, `agent`, `http`) and limits `prompt` to Stop, UserPromptSubmit and PreToolUse; `disableAllHooks` is documented on the Settings page, not the hooks page; CodeBuddy adds `.codebuddy/settings.local.json` to `.gitignore` itself; the memory page also documents user rules in `~/.codebuddy/rules/*.md` and a `CODEBUDDY.local.md`; the sub-agents page adds `Defer(X)`/`NoDefer(X)` tool modifiers and shows `tools` as a YAML list in some examples; the Settings page's tool table makes WebFetch and WebSearch documented vendor tools (see Web-Fetch Surface). The old `/docs/ide/Rules` address still answers 200 with the same 3,920-byte shell every unknown `/docs/` address gets. Previous 2026-11-03.
- Snapshot note (rules page): the IDE Rules page moved to `/docs/ide/User-guide/Rules` and was re-read there on 2026-11-03, together with the rules section of the CLI memory page. The old address still answers 200 with the same empty page that every unknown address under `/docs/` gets, and only a browser script sends it on to the new one. Where the vendor URL check can reach `www.codebuddy.ai` (not from GitHub's runners, which it reports as unroutable) it therefore counts any `/docs/` address as fine, so the move was found by hand. The IDE page describes one folder per rule holding a `RULE.mdc` file; the flat `.codebuddy/rules/*.md` layout the adapter writes is the one the CLI memory page documents (see Official Surface Refresh). Previous 2026-10-28.
- Snapshot note (hooks): the adapter now registers hooks. The CLI hooks and hooks-guide pages were re-read on 2026-10-28 (the hooks page through its official Chinese mirror, as raw Markdown, and through the vendor site) to settle which events deliver `additionalContext`. Previous 2026-10-27.
- Snapshot note (review): the Settings page was read on 2026-10-28 for the complete tool list. Previous 2026-10-27.
- Snapshot note (agents): the adapter now installs Apothem's agents as CodeBuddy subagents in `<project>/.codebuddy/agents/`. The CLI sub-agents, directory-structure, hooks and plugins-reference pages were read on 2026-10-27, and the IDE Subagents page the same day. The other sections below keep their earlier read dates. Previous 2026-10-24.
- Snapshot note (skills): the adapter now installs skills and command skills at CodeBuddy's own `~/.codebuddy/skills/` and the rules and templates corpus at `~/.config/apothem/`. The CodeBuddy skills page was read on 2026-10-24.
- Snapshot note: refreshed against `www.codebuddy.ai/docs`. Correction: MCP servers live in `.mcp.json` at the project root and `~/.codebuddy/.mcp.json`, not in `.codebuddy/settings.json` as the earlier pin said. CodeBuddy Code also reads `AGENTS.md` as project memory when no `CODEBUDDY.md` exists. Previous 2026-06-25.
- Adapter source: `src/apothem/harnesses/codebuddy/`
- Evidence level: vendor-doc pinned (living docs; no-immutable-source exception). Each entry under Vendor Sources gives the date it was last read. No CodeBuddy source code was read, so runtime behavior the docs do not state is unverified. No vendor-native UI claim is made here.

## Official Surface Refresh

- Canonical filename: `.codebuddy/rules/apothem-rules.md`. CodeBuddy Code
  loads every `.md` file under `.codebuddy/rules/`, subfolders included, from
  the working folder only (not its parents), as project memory with the same
  priority as `.codebuddy/CODEBUDDY.md` (Markdown with optional frontmatter:
  `enabled` and `alwaysApply`, both default `true`, and `paths`). An edit made
  through `/memory` reloads at once, but a rule file added or changed outside
  it, as the install writes it, is read only after a restart. Source: the CLI
  memory page,
  `#basic-structure`, `#subdirectories`, `#rule-control-fields` and
  `#cache-and-reload`, re-read 2026-11-28. The same page documents user rules
  in `~/.codebuddy/rules/*.md`, loaded before project rules so project rules
  win; the adapter writes none. The adapter writes only this
  dedicated file and never clobbers operator rules.
- IDE rules layout: the IDE Rules page (`#rule-file-format`, read 2026-12-22)
  says rules are `.md` files (`.mdc` is also supported) in `.codebuddy/rules/`,
  subfolders allowed, so it covers the flat `apothem-rules.md` the install
  writes. The IDE treats a missing `alwaysApply` as `false`, where CodeBuddy
  Code defaults to `true`; Apothem's template writes `true`, which the page
  calls an Always rule, loaded in full in every conversation. The page shows a
  reminder when one rule passes 10,000 characters; the rendered file is under
  7,000 bytes. This is read from the docs; no IDE run has checked it. The IDE page
  documents `description` (read 2026-12-24): what the rule is for, required for
  the Agent Requested type. The CLI memory page lists only `enabled`,
  `alwaysApply` and `paths` for a rule. Apothem's rule carries a `description`
  and is an Always rule, so nothing depends on it. The CLI
  memory page's compatibility section
  (`#compatibility-with-codebuddy-code-ide`) says both products support rules.
- Memory: `CODEBUDDY.md` or `.codebuddy/CODEBUDDY.md` (project) and
  `~/.codebuddy/CODEBUDDY.md` (user), plus a personal `CODEBUDDY.local.md` the
  page says is added to `.gitignore` automatically. When a project has no `CODEBUDDY.md`,
  CodeBuddy Code uses `AGENTS.md` instead, so the registry lists CodeBuddy as a
  reader of the project `AGENTS.md` that the Kimi Code adapter writes, only
  when the project has no `CODEBUDDY.md`, and the install notes give that
  condition (the memory page's FAQ, re-read 2026-11-28). The adapter authors
  neither file.
- TODO(clarify): the memory page also lists `.codebuddy/CODEBUDDY.md` as a
  project memory file, but its rule for `AGENTS.md` names only `CODEBUDDY.md`;
  whether a `.codebuddy/CODEBUDDY.md` alone keeps `AGENTS.md` out is not
  documented.
- MCP: `.mcp.json` at the project root (or the deprecated `mcp.json`) and
  `~/.codebuddy/.mcp.json` for user scope; the first existing file in each
  scope wins, and the files are not merged (re-read 2026-11-28; the page also
  lists the legacy `~/.codebuddy.json`, which holds the local scope under its
  `projects` key). Operator-owned; the adapter names the surface and authors no
  entries.
- Skills: project skills live in `.codebuddy/skills/` and user skills in
  `~/.codebuddy/skills/`, each a subdirectory with a `SKILL.md`. The skills page
  documents (re-read 2026-11-28) the frontmatter keys `name`, `description`, `agent`, `model`,
  `hooks`, `disable-model-invocation`, `user-invocable`, `allowed-tools`
  (comma-separated), and `context`. From 2.192.0 CodeBuddy Code also finds skills in
  `.agents/skills/` of a trusted project and in `~/.agents/skills/`; for a repeated name
  the order is project `.codebuddy/skills`, project `.agents/skills`, `~/.codebuddy/skills`,
  `~/.agents/skills`, so an Apothem skill is listed once. The
  adapter writes Apothem's skills, plus its commands wrapped as skills, to
  `~/.codebuddy/skills/`, and not to the cross-tool folder. The page lists no
  `metadata` or `argument-hint` key. TODO(clarify): probe CodeBuddy with the
  shared emission's `metadata` map and `argument-hint`; if it rejects either,
  emit this folder without it (the only per-destination variant, chosen by
  folder).
- Agents (re-read 2026-11-28): a sub-agent is one Markdown file with YAML
  frontmatter and the system prompt as the body, in `.codebuddy/agents/`
  (project) or `~/.codebuddy/agents/` (user). On a name clash the project file
  wins, then a `--agents` flag definition, then the user file. A file added by
  hand loads at the next session start. The adapter writes the project folder
  only, one `<name>.md` per Apothem agent, and writes no user-level agents
  folder. A same-named file you wrote is backed up before it is replaced.
- Agent keys: `name` and `description` are required (`name` is lowercase
  letters and hyphens). `tools` is a comma-separated allowlist (omitted means
  every tool of the main thread, MCP tools included); `disallowedTools` is a
  denylist (an array or a comma-separated string) that the page says unions
  with the session's own; `maxTurns` is a documented optional key. The page also documents
  `Defer(X)`/`NoDefer(X)` modifiers inside `tools`, and some of its examples
  write `tools` as a YAML list; the adapter writes the comma string. The page
  also lists `model`, `permissionMode`, `skills`, `mcpServers`, `effort`,
  `background`, `initialPrompt`, `memory` and `disable-model-invocation`. The
  adapter writes `name`, `description`, `tools`, `disallowedTools` and
  `maxTurns` only. It writes no `model` (an agent runs on the model the
  harness selects), no `permissionMode`, and no `hooks`: the hooks page
  denies hooks in the frontmatter of a user or project agent file unless
  `allowUntrustedFrontmatterHooks` is on.
- Agent tools (re-read 2026-11-28): the sub-agents page says a sub-agent can use
  any of CodeBuddy Code's internal tools and points to the Settings page for the
  complete list. That page's "Tools Available to CodeBuddy Code" table names
  AskUserQuestion, Bash, Edit, ExitPlanMode, Glob, Grep, LSP, MultiEdit,
  NotebookEdit, Read, Skill, SlashCommand, Task, TaskCreate, TaskGet, TaskList,
  TaskOutput, TaskStop, TaskUpdate, WebFetch, WebSearch and Write (TaskOutput
  appears twice in the table). The tools reference (read 2026-12-27) adds `Agent`,
  `Artifact` and `PowerShell` and says its names are the ones agent tool lists use. On
  Windows without Git Bash it turns `Bash` off and leaves `PowerShell` as the only shell,
  so the adapter writes `PowerShell` beside `Bash` in either field.
  The `tools` and `disallowedTools` fields carry a source tool only when its name
  is in that vocabulary, in the source order, so Monitor and TodoWrite,
  which no page names, are left out. A source denial of
  MultiEdit and NotebookEdit (citation-auditor and research-scout) and of
  TaskCreate and TaskUpdate (ten of the twelve agents) is carried. A source tool
  with a pattern, such as `Bash(rm *)`, has no form in a comma list: as a grant it
  is left out, and as a denial it denies the whole tool. A source with `tools` is
  never widened: the allowlist stays, and an allowlist that loses every name is
  written as an empty string instead of being omitted.
- CodeBuddy documents no read of `.claude/agents/` or `~/.claude/agents/` (the
  only Claude-named path it accepts is the plugin manifest folder
  `.claude-plugin/`, beside `.workbuddy-plugin/`, behind the preferred
  `.codebuddy-plugin/`), so the Claude Code adapter's agents do not reach it and the
  native folder is the only route.
- The IDE Subagents page (read 2026-12-22) uses the same two folders and
  documents `disallowedTools`, `maxTurns`, `permissionMode`, `skills` and
  `mcpServers`, so it covers every key the adapter writes. `agentMode`,
  `enabled` and `enabledAutoRun` no longer take effect (upgrade page). Agents a
  user starts by hand live in `.codebuddy/manual-agents/`, which the IDE's
  Settings page manages; the adapter writes none there.
- The vendor also documents slash commands and plugins. The adapter authors
  neither. It does author hooks (next section). The Mods middleware layer is a
  separate TypeScript surface that Apothem does not write.
- TODO(clarify): how CodeBuddy treats an agent-file frontmatter key it does not
  list is not documented.
- Unknown tool names: IDE 5.0 ignores a removed tool in `tools`, and an agent
  whose list resolves to nothing cannot start (upgrade page, read 2026-12-22).
- TODO(clarify): the CLI docs do not say whether an unknown name in `tools` or
  `disallowedTools` is ignored or rejected; the adapter writes only the names the
  Settings and sub-agents pages show for that reason.
- TODO(clarify): the docs do not say what an empty `tools` string means. Both
  products document the list form, `tools: []`, as granting no built-in tools
  (read 2026-12-22). The adapter writes the empty string only when a source
  allowlist loses every name, which no current Apothem agent does.

## Hooks

Re-read 2026-12-22 (<https://www.codebuddy.ai/docs/cli/hooks>,
<https://www.codebuddy.ai/docs/cli/hooks-guide>). Hooks are Beta and need
CodeBuddy Code v1.16.0 or later.

- Files: hooks live in the `hooks` key of `~/.codebuddy/settings.json` (user),
  `<project>/.codebuddy/settings.json` (shared) and
  `<project>/.codebuddy/settings.local.json` (local, not committed); an
  enterprise policy bundle and a plugin's `hooks/hooks.json` are the other
  sources. The scopes merge, and every matching hook runs in parallel.
- Schema: `{"hooks": {"<Event>": [{"matcher": "<regex, optional>", "hooks":
  [{"type": "command", "command": "<bash string>", "timeout": <seconds>}]}]}}`.
  The main schema gives `type` as `command` or `prompt` (a `prompt` hook only
  on Stop, UserPromptSubmit and PreToolUse, default timeout 30 s); the page's
  frontmatter section names four types, `command`, `prompt`, `agent` and
  `http`. The page documents a single `command`
  string and no `args` array, so the adapter writes the command form only, with
  no `statusMessage` and no `async`. The default timeout is 60 s, and `timeout`
  is in seconds. Apothem gives both of its entries 30 s, the limit its other
  foreground hooks use: the vendor documents no lower cap, and the handler's own
  10 s target leaves room inside it for a slow first interpreter start. Identical commands are deduplicated. `disableAllHooks` in the
  settings turns every hook off (the Settings page documents it; the hooks page
  does not name it); it is the vendor's kill switch, beside
  Apothem's `APOTHEM_HOOKS_DISABLE=1`.
- Events: 27 names on the hooks page. Only ten have a documented stdin payload
  (PreToolUse, PostToolUse, Notification, UserPromptSubmit, Stop, SubagentStop,
  PreCompact, PostCompact, SessionStart, SessionEnd), and nine of those an
  exit-code row (PostCompact is observational and has none). The other
  seventeen are named only. The plugins-reference event table lists 26 of them
  (all but `Setup`) with a one-line trigger each and no payload.
- Command contract: JSON on stdin (`session_id`, `transcript_path`, `cwd`,
  `permission_mode`, `hook_event_name`, plus `tool_name`, `tool_input` and, for
  PostToolUse, `tool_response`; SessionStart adds `source`). Exit 0 succeeds,
  exit 2 blocks (stdout message first, stderr as the fallback), and any other
  code is non-blocking. Stdout JSON may carry `continue`, `stopReason`,
  `suppressOutput`, `systemMessage` (shown to the operator, not the model) and
  `hookSpecificOutput`. A stdout that parses as a JSON object is read field by
  field; only text that does not parse is used as plain context, and only for
  UserPromptSubmit and SessionStart.
- Where `additionalContext` reaches the model: SessionStart, UserPromptSubmit
  and PostToolUse document `hookSpecificOutput.additionalContext`. PreToolUse
  documents only `permissionDecision` (`allow`, `deny` or `ask`),
  `permissionDecisionReason` and `modifiedInput` (re-read 2026-12-22), so a
  guard that speaks through `additionalContext` there is not known to be
  delivered. PostToolUse also documents `updatedToolOutput`, which replaces the
  tool result. Apothem registers SessionStart (the bootstrap) and
  PostToolUse (the proactive-compaction tracker), and registers no PreToolUse
  guard, no Stop gate, no compaction hook, no NotebookEdit or AskUserQuestion
  guard and no conformity-gate hook. The envelope the dispatcher writes is
  Claude's, which CodeBuddy reads (`--contract codebuddy` changes no byte of it).
- Rewritten tool input: the products name the PreToolUse key differently. The
  IDE hooks page says a hook should return `hookSpecificOutput.updatedInput` and
  that `modifiedInput` does not rewrite arguments in 5.0. The CLI hooks page
  shows only `modifiedInput`, while the CLI changelog for 2.184.0 (2026-11-13)
  names `updatedInput`. No Apothem hook rewrites tool input, so the dispatcher
  writes neither key; one that ever does should write `updatedInput`.
- Matcher: a case-sensitive regex over the tool name for PreToolUse and
  PostToolUse; `*`, an empty string or an omitted field matches all tools. The
  adapter writes `"matcher": "*"` for PostToolUse and omits the field for
  SessionStart, which the page lists with the sources
  `startup|resume|clear|compact` and which has no tool name to match.
- Shell: commands run through `$SHELL` on macOS and Linux and through Git Bash
  on Windows (cmd.exe and PowerShell are not supported), so the adapter writes
  bash quoting: `"<interpreter>" -E -s "<script>" ...`. `CODEBUDDY_CODE_GIT_BASH_PATH`
  names a custom `bash.exe`. The page recommends
  calling Python as `python3 script.py` because a shebang is unreliable under
  Git Bash; the adapter names the interpreter Apothem resolved at install time
  (an absolute path, version-probed), not `python3`. `$CODEBUDDY_PROJECT_DIR` is
  the project root.
- Activation: settings are snapshotted at startup and are not hot-loaded, and
  an externally edited settings file needs review in the `/hooks` panel before
  its hooks apply (the page says the change "Requires review in the `/hooks`
  panel before changes apply", re-read 2026-11-28). The install prints that step as an advisory.
  The only pre-approval setting the docs name is
  `allowUntrustedFrontmatterHooks`, which covers agent and skill frontmatter,
  not settings files.
- Files the adapter writes: the dispatcher tree at
  `<project>/.apothem/support/hooks/` (Apothem-owned; the project's
  `.gitignore` snippet ignores `.apothem/support/`) and the registration in the
  uncommitted `<project>/.codebuddy/settings.local.json`, key-merged: the
  operator's own hooks and keys stay, and an uninstall removes only the handlers
  that tells Apothem's entry apart by what its command runs (the `.apothem/support/<harness>/hooks/dispatch.py` path with a `--contract` argument, read from the command text alone, so the project path it was written under does not matter and an operator's own `hooks/dispatch.py` or `python -m apothem.conformity.gate` is never taken for Apothem's). An uninstall that finds the file unreadable (comments, trailing commas) while it still names the dispatcher leaves it as it is and reports the entry as skipped, with the reason, instead of a success. `verify` requires the file to hold at least one such entry. A project or interpreter path holding `$`, a backtick, a double quote, a backslash or a control character is refused at install (the plan validation reports it before anything is written): one escape rule cannot serve `sh`, Git Bash and PowerShell, and inside the quoted command such a path runs a different file. Each command
  names an absolute interpreter and project path, which are machine-specific;
  that is why the registration goes in the local file and not the committed
  `settings.json`. The adapter never edits `settings.json`, never writes
  frontmatter hooks (denied by default, `allowUntrustedFrontmatterHooks` false)
  and ships no plugin.
- TODO(clarify): whether the `/hooks` review is a one-time trust prompt or
  recurs on every change, and whether it can be pre-approved or skipped
  non-interactively, are not documented.
- TODO(clarify): whether PreToolUse consumes `additionalContext` is not
  documented; until a probe shows it does, the PreToolUse guards stay
  unregistered.
- TODO(clarify): the matcher for a sub-agent spawn is `Task` on the CLI hooks
  page, while the CLI tools reference names the tool `Agent`; IDE 5.0 renamed the
  matcher from `Task` to `Agent` (IDE hooks page). No sub-agent matcher is
  registered.
- TODO(clarify): the payload, matcher and blocking behavior of the seventeen
  name-only events, and whether the IDE reads a CLI settings file the same way.
  The IDE hooks page describes seven events, names Notification and SubagentStop
  as well in its 5.0 section, and contradicts itself on scopes: it says project
  configuration "overrides" user configuration, and in the 5.0 section that
  configurations are "merged by event" (read 2026-12-22).
- TODO(clarify): whether CodeBuddy trims or caps `additionalContext` is not
  documented; the SessionStart bootstrap is a few kilobytes.
- TODO(clarify): the support tree at `<project>/.apothem/support/hooks/` is the
  first one to sit directly under the project's `.apothem/` folder (the Kimi Code
  and Gemini CLI trees nest under their own harness folder). A second project-scope
  adapter that writes the same path would share it with no install-ledger count,
  so one uninstall would remove the other's dispatcher. Either give the shared
  project tree ledger-counted sharing, as the `${USER_HOME}` folders have, or nest
  one tree per harness, before another adapter targets this path.
- TODO(clarify): Apothem's `.gitignore` snippet ignores `.apothem/support/` but not
  `.codebuddy/settings.local.json`. CodeBuddy's directory-structure page says
  CodeBuddy Code adds that file to `.gitignore` itself (re-read 2026-11-28), and
  the Settings page says it configures git to ignore it; the install does not
  edit `.gitignore`. Whether the snippet should still list hook registration
  files is undecided.
- TODO(clarify): the format of the file `transcript_path` names is not documented. The
  PostToolUse tracker reads the context size from a Claude-style usage record in it;
  where it finds none it counts tool calls and output bytes instead.

## Web-Fetch Surface

Read 2026-12-22 (<https://www.codebuddy.ai/docs/cli/settings>). The Settings
page's "Tools Available to CodeBuddy Code" table lists `WebFetch` and `WebSearch`
as built-in tools, both marked as needing permission; network reach under
the sandbox is governed by WebFetch permission rules, and there is no
separate settings key for it. `capabilities.yml` records `web_fetch: "yes"`
(changed 2026-11-29 from `discovery-pending`, together with the sweep state
in `rules/agent-capability-discipline-matrix.md`).

## Tool Presence Signals

- Executable: the npm package `@tencent-ai/codebuddy-code` installs the commands `codebuddy` and `cbc`, among others (registry `bin` map; 2.191.3 read 2026-12-22). `apothem install` looks for either on PATH before `~/.codebuddy`.
- Evidence: <https://registry.npmjs.org/@tencent-ai%2fcodebuddy-code/latest> and <https://www.codebuddy.ai/docs/cli/installation>, read 2026-12-22.

## Browser and Computer Use

- Capability: `computer_use` = browser **built-in**, desktop **via-mcp**.
  The backing dimension for `rules/tool-use-discipline.md` §4 (the most
  direct tool first; desktop control only where nothing else reaches).
- Browser, built in to the IDE only: it has browser tools of its own from 5.0 (2026-12-04), on while `codingcopilot.browserAutomation` is on (<https://www.codebuddy.cn/docs/ide/User-guide/preview>, read 2026-12-27). CodeBuddy Code lists none; an MCP server in `.mcp.json` can add one.
- Desktop, via MCP: neither product lists a desktop tool; an MCP server in `.mcp.json` can add one.
- Evidence: <https://www.codebuddy.ai/docs/cli/settings> (living docs, no-immutable-source exception), read 2026-12-22.

## Commit Attribution

- Vendor-confirmed: `includeCoAuthoredBy` (boolean, default `true`) adds a `co-authored-by CodeBuddy` line to git commits and pull requests. The Settings page lists it in the `settings.json` options table without a scope; its command example, `codebuddy config set -g includeCoAuthoredBy false`, sits under the comment "Set global-only configuration (requires -g flag)", which points to the user file `~/.codebuddy/settings.json`.
- Set by the install: `false` in the operator's `~/.codebuddy/settings.json`, through `lib/user_settings.py` and `harnesses/_shared/user_setting.py`. A value the operator set is kept, a file with comments is left alone with a note, and the last uninstall takes the key out while it still holds Apothem's value. The project's `.codebuddy/settings.json` stays the operator's; whether a project-level value of this key is honored is unconfirmed.
- Evidence: <https://www.codebuddy.ai/docs/cli/settings> (living docs, no-immutable-source exception), read 2026-12-22.

## Vendor Sources

Each entry gives its retrieval date.

- <https://www.codebuddy.ai/docs/ide/User-guide/Rules#rule-file-format> (IDE project rules: `.md` files in `.codebuddy/rules/`, `.mdc` also supported, the rule types, the frontmatter fields; retrieved 2026-12-22. It moved from `/docs/ide/Rules`, which now serves an empty page that only a browser script redirects)
- <https://www.codebuddy.ai/docs/cli/memory> (memory files, the `.codebuddy/rules/*.md` layout and rules frontmatter, `AGENTS.md` fallback, user rules; retrieved 2026-12-22)
- <https://www.codebuddy.ai/docs/cli/skills> (skills; retrieved 2026-12-22)
- <https://www.codebuddy.ai/docs/cli/mcp> (`.mcp.json` locations; retrieved 2026-12-22)
- <https://www.codebuddy.ai/docs/cli/hooks> (hook files, schema, events, command contract, matcher, Windows shell, `additionalContext` per event, frontmatter-hooks gate, hook types; retrieved 2026-12-22)
- <https://www.codebuddy.ai/docs/cli/hooks-guide> (the `/hooks` panel review of externally edited files, the `python3` and `$CODEBUDDY_PROJECT_DIR` command forms; retrieved 2026-12-22)
- <https://cnb.cool/codebuddy/codebuddy-code/-/git/raw/main/docs/hooks.md> (the official project mirror of the hooks page, raw Markdown in Chinese, re-read 2026-11-28 for the `additionalContext` rules; corroboration only)
- <https://www.codebuddy.ai/docs/ide/Features/hooks> (the IDE hooks page, the 5.0 changes: `updatedInput`, the `Agent` matcher, configurations merged by event; retrieved 2026-12-22)
- <https://www.codebuddy.ai/docs/cli/sub-agents> (sub-agent folders, frontmatter keys, precedence, model fallback; retrieved 2026-12-22)
- <https://www.codebuddy.ai/docs/cli/settings> (the "Tools Available to CodeBuddy Code" table, the complete tool list the sub-agents page points to, `disableAllHooks` and `allowUntrustedFrontmatterHooks`, the web-fetch tools; retrieved 2026-12-22)
- <https://www.codebuddy.ai/docs/cli/codebuddy-dir> (project and user `agents/` folders and the project-over-user rule, `settings.local.json` auto-ignored; retrieved 2026-12-22)
- <https://www.codebuddy.ai/docs/cli/plugins-reference> (fields a plugin agent accepts and the `.claude-plugin/` compatibility note, the 26-event table; retrieved 2026-12-22)
- <https://www.codebuddy.ai/docs/ide/Features/Subagents> (IDE Subagents page: same two folders, the agent keys, `tools: []`; retrieved 2026-12-22)
- <https://www.codebuddy.ai/docs/ide/Getting-Started/Upgrade-5.0> (IDE 5.0: agent keys that no longer work, removed tools, skill import; retrieved 2026-12-22)
- <https://cnb.cool/codebuddy/codebuddy-code/-/git/raw/main/CHANGELOG.md> (the CodeBuddy Code changelog, in Chinese; searched by keyword 2026-12-22)
- <https://www.codebuddy.ai/docs/cli/installation> (install methods: the npm package `@tencent-ai/codebuddy-code`, a Homebrew tap, and a native binary in beta; retrieved 2026-12-22)

## Usage Signals

- Usage signal: **none usable**, so Apothem registers no [usage pause](https://apothem.ahmedgad.com/docs/reference/hooks/#usage-pause) here; the save-state guidance in `rules/context-management.md` is the fallback.
- What exists: the status line's JSON has the session, model, cost and `context_window`; no hook input has a quota field.
- Evidence: <https://www.codebuddy.ai/docs/cli/statusline> and <https://www.codebuddy.ai/docs/cli/hooks>, read 2026-12-23.

## Discovery Targets

- Discovery target: mcp_servers by 2027-04-15 — re-review whether Apothem should render the profile's MCP inventory into the project `.mcp.json` or keep naming it as operator-owned. Decided 2026-11-28: not now. Apothem does not manage MCP servers; users keep their own MCP configuration, and the adapter authors no entries. The date is the re-review, staggered across the pins so they do not all fall due together.

## Long Context and Compaction

- Status: profile-managed, as [the harness contract](../README.md#what-every-pin-shares) describes.
- Vendor compaction: automatic while `autoCompactEnabled` is on; `autoCompactWindow` (100,000 to 1,000,000 tokens) or `CODEBUDDY_AUTO_COMPACT_WINDOW` narrows the window it measures against. The page gives no default for the switch. The adapter sets none of them. Evidence: <https://www.codebuddy.cn/docs/cli/settings> (the vendor's Chinese site), read 2026-12-25.
- Model, effort and planning controls: in `src/apothem/lib/harness_model_controls.py`. Evidence: the sub-agents, settings, slash-commands, environment-variables and common-workflows pages of the vendor's Chinese documentation (<https://www.codebuddy.cn/docs/cli/sub-agents>), read 2026-12-26.

## Large-Codebase Practice Projection

- Layered context, LSP navigation and hook learning: the [shared state](../README.md#what-every-pin-shares).

## Plugin-alone Persistence

CodeBuddy exposes **no vendor plugin or extension install surface** that Apothem
ships. The adapter writes a merged rules file at
`<project>/.codebuddy/rules/apothem-rules.md`, the agents at
`<project>/.codebuddy/agents/`, the hook registration at
`<project>/.codebuddy/settings.local.json` with its scripts under
`<project>/.apothem/support/hooks/`, the skills at `~/.codebuddy/skills/`, and
the rules and templates corpus at `~/.config/apothem/`, and authors no other
cohort. There is no standalone-installable bundle; every artifact requires the
full `apothem install --harness codebuddy --project <path>` engine run.

| Artifact class | Persists standalone? | Mechanism / limit |
|---|---|---|
| Rules | No — requires `apothem install` | The merged `apothem-rules.md` (carrying the embedded behavioral mandates) is written only by the engine into the vendor-native `.codebuddy/rules/` directory. Nothing persists before that run. |
| Skills and commands | No — requires `apothem install` | The engine writes them as skills to the user-level `~/.codebuddy/skills/`. Nothing persists before that run. |
| Agents | No — requires `apothem install` | The engine writes them as subagents to the project's `.codebuddy/agents/`. Nothing persists before that run. |
| Hooks | No — requires `apothem install` | The engine writes the dispatcher to `<project>/.apothem/support/hooks/` and registers SessionStart and PostToolUse in `<project>/.codebuddy/settings.local.json`. Nothing persists before that run, and CodeBuddy applies the entries only after the operator restarts it and reviews them in `/hooks`. |
| MCP / Tools / Settings | No — operator-owned | `.mcp.json` (MCP servers), `.codebuddy/settings.json`, and `CODEBUDDY.md` memory are operator-owned; the adapter authors no entries. CodeBuddy documents slash commands; the adapter authors none. |

CodeBuddy documents a plugin surface, but Apothem ships no CodeBuddy plugin, so
the files `apothem install` writes are the sole persistence surface.
