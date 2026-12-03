<!-- SPDX-License-Identifier: MIT -->

# Claude Code Standard Convention Pin

## Snapshot

- Snapshot date: 2026-11-28
- Snapshot note: refreshed against the Claude Code docs at `code.claude.com/docs/en/` (settings, permissions, memory, hooks, MCP, skills, sub-agents, status line, output styles). The 2026-11-28 refresh re-read every page this pin cites: the Claude Code settings, permissions, memory, hooks, MCP, skills, sub-agents, setup, status line, tools reference, commands and plugin manifest reference pages, the API web-fetch tool page, the `docs.anthropic.com` and `docs.claude.com` redirects, and the Cursor, OpenCode, Devin and VS Code pages behind the shared roots. Every Claude Code claim still held. One shared-root claim changed: OpenCode 2 now documents a `CLAUDE.md` fallback that reads `~/.claude/CLAUDE.md` (see Shared roots below). Only the skills and memory pages were re-read on 2026-10-24, along with the Cursor docs for the shared roots; the other pages keep their earlier retrieval dates. The memory page settles which rules load at launch and what survives a compaction (see Rule loading below). The 2026-10-24 adapter changes followed the skills page: commands are emitted as a slim `SKILL.md` plus `references/` files (the page recommends about 500 lines and on-demand detail files, and re-attaches only the first 5,000 tokens of an invoked skill after a compaction), the Apothem-only frontmatter keys sit under `metadata`, and the plugin ships its commands as skills. The 2026-10-02 adapter changes followed these pages: agent and command frontmatter name the Task tools, and the settings template carries the documented `$schema` line. Previous 2026-10-24, 2026-06-25.
- Adapter source: `src/apothem/harnesses/claude_code/`
- Evidence level: vendor-doc pinned (living MDX docs; no immutable pin). No vendor-native UI claim is made here.
- Authority host: `code.claude.com`; the older `docs.anthropic.com` and `docs.claude.com` paths redirect there.

## MCP and Permissions Surface Projection

- MCP: registered with `claude mcp add --scope local|project|user` and stored in `~/.claude.json` (user and local scope) and the project `.mcp.json`, not `settings.json`. Apothem authors no MCP server entries; the template `settings.json` carries no `mcpServers`.
- Permissions: `settings.json` `permissions` holds `allow`, `ask`, and `deny` rules, evaluated deny, then ask, then allow; the first match in that order decides. The Apothem template uses `allow` and `deny`.
- Hook events: Apothem wires a current subset of the vendor events: `SessionStart`, `PreToolUse` (matchers `Write`, `Edit`, `NotebookEdit`, `Bash|PowerShell`, and `AskUserQuestion`), `PostToolUse`, and `Stop`. The template registers no `PreCompact` or `PostCompact` event.
- Hook failure handling (read 2026-11-28, <https://code.claude.com/docs/en/hooks#block-the-action-when-a-hook-fails>): a `command`, `http` or `mcp_tool` hook may set `onFailure` to `"continue"` or `"block"`; `command` and `http` hooks need Claude Code v2.1.295 or later, an `mcp_tool` hook v2.1.328 or later. Left unset, a hook that cannot start, exits with a code other than 0 or 2, times out, fails to connect or prints output that fails validation lets the action go ahead on most events, except that on Windows without Git Bash a shell-form `PreToolUse`, `PermissionRequest` or `PreSkillShellCommand` command hook that fails with the field unset can block it. With `"block"` the failure acts as exit code 2 does, so a failing `PreToolUse` hook blocks the tool call; on `PermissionRequest` it denies the request. The field has no effect on `Stop`, `SubagentStop`, `TaskCompleted` and `TeammateIdle` hooks or on background command hooks (`async` or `asyncRewake`). The page also documents an `if` field that takes one permission rule, such as `Bash(git *)`, runs the hook only when the tool call matches, is evaluated only on `PreToolUse`, `PostToolUse`, `PostToolUseFailure`, `PermissionRequest`, `PermissionDenied` and `PreSkillShellCommand`, and names no minimum version; the template sets neither field. Apothem's blocking `PreToolUse` guards leave `onFailure` unset and stay fail-open (decided 2026-11-28). With `"block"`, a guard that cannot run, for example because Python moved, an install is broken or half updated, or a check times out on a slow machine, would stop every write, edit and shell command in every session until the install is repaired. Most guards run through the hook dispatcher, which exits 0 with a JSON verdict when a handler fails, so those guards block only on a decision they reached. Re-review this if a guard becomes a hard security boundary.
- Shared roots: `~/.claude/skills/`, where the adapter installs skills, is also loaded by Cursor and OpenCode, and `~/.claude/agents/`, where it installs agents, is also loaded by Cursor (re-checked 2026-11-28 against <https://cursor.com/docs/context/skills> and <https://cursor.com/docs/context/subagents>, which list them for Claude compatibility; <https://opencode.ai/docs/skills/> lists `~/.claude/skills` as a global compatibility source). `~/.claude/CLAUDE.md`, where it writes the Apothem block, is also loaded by Windsurf through Devin's configuration import, which is on by default (re-read 2026-11-28, <https://docs.devin.ai/cli/reference/configuration/read-config-from>), and by OpenCode when its configuration folder holds no `AGENTS.md`. Changed 2026-11-28: OpenCode's Instructions page <https://opencode.ai/docs/instructions/>, which `opencode.ai/docs/rules/`, `opencode.ai/v1/docs/rules/`, `opencode.ai/v2/docs/instructions/` and `opencode.ai/v2/instructions` now redirect to, documents a `CLAUDE.md` fallback: in a folder with no `AGENTS.md` OpenCode reads `CLAUDE.md`, and without a global `~/.config/opencode/AGENTS.md` it reads `~/.claude/CLAUDE.md`; `OPENCODE_DISABLE_CLAUDE_CODE_PROMPT=1` skips every `CLAUDE.md`, and `OPENCODE_DISABLE_CLAUDE_CODE=1` also skips `.claude` skills. The 2026-11-03 reading, that OpenCode 2 discovers only `AGENTS.md` files with no `CLAUDE.md` fallback, no longer matches the page: OpenCode 2 gained the fallback in v2.3.1 (see the OpenCode pin), so the registry's reader condition for OpenCode no longer says "only in OpenCode 1" (changed 2026-11-29). The VS Code docs list `~/.claude/agents` for their Anthropic Claude harness, not for the one GitHub Copilot runs (`~/.copilot/agents`), so Copilot is not a reader (re-read 2026-11-28, <https://code.visualstudio.com/docs/agents/reference/custom-agent-file-reference>). The registry records Claude Code as the owner of the three roots and `apothem install` names the other readers.
- Skill names (read 2026-11-28, <https://code.claude.com/docs/en/skills#resolve-skills-that-share-a-name>, <https://code.claude.com/docs/en/commands>): a personal skill replaces a bundled skill of the same name, and in a local terminal session a built-in command of the same name; aliases keep their built-in target. The engine install writes two such names, `plan` (built-in: enter plan mode) and `code-review` (bundled: review a diff or pull request, alias `/review`). Apothem keeps both names; the Claude Code harness page says how to reach the built-in versions, and `tests/unit/test_claude_code_builtin_names.py` fails on any new clash. Plugin skills are namespaced and clash with nothing.
- Project `AGENTS.md` (read 2026-11-03, re-read 2026-11-07 and 2026-11-28, <https://code.claude.com/docs/en/memory#agents-md>): reading `AGENTS.md` directly requires Claude Code v2.1.277 or later. Under the default **Project instructions** setting, `claude-md-or-agents-md`, Claude Code loads every `AGENTS.md` and `.claude/AGENTS.md` in the working folder and the folders above it at session start, and a subfolder's `AGENTS.md` when its Read tool opens a file there and that subfolder holds none of the three `CLAUDE.md` files of its own, but only when none of those folders holds a `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md`. `~/.claude/CLAUDE.md`, the organization's managed `CLAUDE.md` and `.claude/rules/` files do not count and keep loading alongside it. `claude-md-and-agents-md` loads both kinds, and `claude-md` and `managed-only` load no `AGENTS.md`. The setting can also be written in `~/.claude/settings.json`, a `--settings` file or managed settings, under `pluginConfigs` for the built-in plugin that reads `AGENTS.md`; project and local settings files are ignored, so the setting is user-wide. The plugin's ID is `cc-plugin-agents-md@builtin` from v2.1.285 and `agents-md@builtin` from v2.1.277 to v2.1.284; v2.1.285 and later read an entry under either ID, and earlier releases ignore one under the new ID. A session reads no `AGENTS.md` when that plugin is disabled, in some first sessions after an upgrade from v2.1.276 or earlier, and, before v2.1.281, in some sessions such as those on Amazon Bedrock or with telemetry disabled. These per-session exceptions are recorded here, not in the registry condition. The subfolder rule means a session started in a folder above a project still loads the project's `AGENTS.md` once its Read tool opens a file there, so the registry condition counts the project folder as well as the working folder and the folders above it. So Claude Code is a reader of `<project>/AGENTS.md`, which the Kimi Code install writes, under that condition; Apothem writes no project `CLAUDE.md`, and no install writes `.claude/AGENTS.md`.

## Rule loading

- Launch: a rule file under `~/.claude/rules/` with no `paths` field loads at launch with the priority of `.claude/CLAUDE.md`. A `paths` list that is empty after a trailing `/**` is stripped from each entry, or made only of `**`, scopes nothing, so that rule loads at launch too (read from the loader in the build of 2026-10-20, not from the docs). A rule with a scoping `paths` list loads when Claude reads, writes, or edits a matching file, or reads a single matching file with a Bash command that counts as a read. `paths` is the only frontmatter field Claude Code reads from a rule, and it removes the frontmatter before loading the rule.
- Compaction: after `/compact` the project-root `CLAUDE.md` is re-read and re-injected. A rule with `paths` is not: it loads again only when a file matches again.
- Imports: an `@path` import in a `CLAUDE.md` resolves relative to the file that holds it, so `@rules/<name>.md` in `~/.claude/CLAUDE.md` names `~/.claude/rules/<name>.md`.
- Match: each `paths` pattern is relative to the rule's base directory, which for a user-level rule is the session's primary working directory (memory page, retrieved 2026-10-24, re-read 2026-11-28). The matcher in the build of 2026-10-20 applies `.gitignore` semantics and never matches a file whose path from that directory starts with `..`, so a file outside the working directory does not match. The auto memory directory is outside it.
- Projection: the adapter writes the corpus `pathFilter` as `paths:` (`claude_rules` install mode), drops the `## Bindings` section from each rule copy, and installs five rules without `paths`: the four core rules and the rule index `apothem-rule-index`. Every other rule carries a `paths` list that scopes it; none is `**` alone.
- Agent MCP grants: an explicit `tools` list admits an MCP tool only when an entry names the server, in the form `mcp__<server>__*` (sub-agents page, retrieved 2026-10-25, re-read 2026-11-28). The `claude_agents` install mode copies each agent as written and, for each agent the profile's `agent_mcp_servers` key lists, appends one such entry per named server to its `tools` line. With no key the files match their sources; the plugin tree reads no profile and keeps the plain list.

## Vendor Sources

All re-read 2026-11-28; first retrieval dates are in parentheses.

- <https://code.claude.com/docs/en/settings> (settings files and scopes, `$schema`; MCP servers live in `~/.claude.json`, not `settings.json`; first retrieved 2026-10-03)
- <https://code.claude.com/docs/en/memory> (CLAUDE.md files; `.claude/rules/` `paths`, `@path` import resolution, and what survives `/compact`; retrieved 2026-10-24; its AGENTS.md section, the versions, the Project instructions setting and which files count, re-read 2026-11-03)
- <https://code.claude.com/docs/en/hooks> (hook events, `onFailure`, `if`; first retrieved 2026-10-03)
- <https://code.claude.com/docs/en/mcp> (MCP scopes and storage; first retrieved 2026-10-03)
- <https://code.claude.com/docs/en/permissions> (rule order, `Read` deny scope in Bash, `WebFetch(domain:…)`; retrieved 2026-10-02)
- <https://code.claude.com/docs/en/skills> (skills, `references/` files, post-compaction attachment, same-name resolution; retrieved 2026-10-24)
- <https://code.claude.com/docs/en/sub-agents> (agent frontmatter, `mcp__<server>__*` grants; retrieved 2026-10-02)
- <https://code.claude.com/docs/en/setup> (install methods, among them the npm package `@anthropic-ai/claude-code`, which an npm install upgrades through its `latest` tag, and the `latest` and `stable` release channels; retrieved 2026-11-03)
- <https://code.claude.com/docs/en/commands> (`/plan` built-in, `/code-review` bundled skill with alias `/review`)
- <https://code.claude.com/docs/en/plugins-reference> (plugin manifest fields and default folders; retrieved 2026-10-03)
- <https://code.claude.com/docs/en/statusline> and <https://code.claude.com/docs/en/tools-reference> (see Status Line and Web-Fetch below)

## Status Line

- Vendor surface (status line page, <https://code.claude.com/docs/en/statusline>, retrieved 2026-11-28): Claude Code runs a custom status line only from the `statusLine` settings key, in user or project settings, with `type: "command"`, `command`, and the optional `padding`, `refreshInterval` (seconds, minimum 1) and `hideVimModeIndicator`. It does not scan a `statuslines/` folder.
- What the install does: the manifest copies `statuslines/render.py`, `statusline.md` and `conformity.json` to the Apothem-owned `~/.claude/.apothem/support/statuslines/` (`src/apothem/lib/propagation-manifest.yaml`, the `statuslines/` entry), and the install never writes `statusLine`: the setting stays the user's, so the renderer runs only once the user adds a `statusLine` entry by hand. `conformity.json` holds that entry with only the documented `type` and `command` keys. On update, a copy an earlier release left in `~/.claude/statuslines/` is removed only when its SHA-256 matches the install record and the user's `~/.claude/settings.json` `statusLine` does not run it; the warning names that settings file.
- Open: none. Wiring `statusLine` stays a user choice.

## Discovery Targets

- Discovery target: mcp_servers by 2027-03-15 — re-review whether Apothem should render the profile's MCP inventory into the project `.mcp.json` or keep naming it as operator-owned. Decided 2026-11-28: not now. Apothem does not manage MCP servers; users keep their own MCP configuration, and the adapter authors no entries. The date is the re-review, staggered across the pins so they do not all fall due together.

## Recommended Postfix Rendering

- Status: supported as plain text.
- Mechanism: Apothem emits the literal ` (Recommended)` suffix in the option label. Claude Code-facing prompts and rule text preserve that suffix as authored.
- Boundary: this pin does not claim a harness-native recommended-option widget. It only pins the text-rendered convention used by `rules/interactive-questions.md`.

## Long Context and Compaction

- Status: profile-managed.
- Mechanism: Apothem keeps full-suite `/plan-execute` runs continuous by externalizing state to `.apothem/plans/`, compacting or restarting the harness session at phase boundaries as needed, and restoring via the Blind Bootstrap sequence.
- Boundary: this pin does not claim vendor-native autocompaction or a long-context size. It pins the adapter-local state handoff and compaction-restoration convention used by `rules/context-management.md`.

## Large-Codebase Practice Projection

- Layered context: declared in `capabilities.yml` under `layered_context_surface`; no vendor-native hierarchy is claimed beyond the adapter's documented file/template surface.
- LSP symbol navigation: `tracked-gap` until a vendor-ratified plugin or tool surface is pinned.
- Hook learning capture: routed through the `persistent-conventions-vigilance` artifact-evolution cycle; pass-class hooks stay silent and recurring findings become rule, skill, hook, or documentation updates.

## Web-Fetch / Browser-Retrieval Surface

- Capability: `web_fetch` = **yes**. The backing dimension for `rules/source-accessibility.md` step 1 ("retrieve through the host's browser / fetch capability").
- Vendor-confirmed: Claude Code ships built-in `WebFetch` ("Fetches content from a specified URL") and `WebSearch` ("Performs web searches") tools, both permission-gated; `WebFetch(domain:…)` rules limit fetches by domain.
- Evidence: vendor-doc-url <https://code.claude.com/docs/en/tools-reference> (the built-in tool table and the WebFetch behavior section); snapshot-id living MDX (no immutable commit; living-docs host); retrieved 2026-11-28. The API server tool these build on is documented at <https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-fetch-tool> (latest version `web_fetch_20260318`; retrieved 2026-11-28).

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
| Commands | Yes | Each of the 45 commands ships as a skill directory under `skills/`, invoked as `/apothem:<name>` ([skills](https://code.claude.com/docs/en/skills), retrieved 2026-10-24, re-read 2026-11-28): 43 split `SKILL.md` files with their `references/`, and `projectify` and `workflow`, which keep their native skill. The assembled tree has no `commands/` folder and the manifest declares no `commands` array. |
| Agents | Yes | The manifest `agents` array (14 entries) loads sub-agents from the plugin tree. |
| Skills | Yes | The manifest `skills` reference loads the skill cohort from the plugin tree, including the 43 command-derived skills. |
| Hooks | Yes | The manifest `hooks` field points at the bundled `hooks.json`, wired with `${CLAUDE_PLUGIN_ROOT}`-relative dispatch — the PreToolUse/SessionStart/etc. pipeline fires from the plugin alone. |
| Output styles | Yes | The 4 styles ship in the plugin's default `output-styles/` folder, which Claude Code scans when the manifest sets no `outputStyles` key ([plugins reference](https://code.claude.com/docs/en/plugins-reference), retrieved 2026-10-03, re-read 2026-11-28); they are selectable from `/config` with the plugin alone. |
| Rules | Degraded — requires `apothem install` for full reference tree | The plugin carries no rules-directory primitive; the embedded directives degrade to a SessionStart `additionalContext` pointer. The full `${HARNESS_ROOT}/rules/` reference tree lands only via the engine. |
| Settings / statuslines / gate matchers | No — requires `apothem install` | `settings.json` (managed allow/deny gates only — see the MCP row below), `.apothem/support/statuslines/`, and the conformity `gate.py` + `schemas/` ride beside the engine install, not the plugin package. The statusline ships as a renderer plus a `statusLine` snippet under `.apothem/support/statuslines/`, not as a `settings.json` key: the install never writes `statusLine`. |
| MCP | No — operator-owned | MCP servers register via `claude mcp add` into `~/.claude.json` / project `.mcp.json`; neither the plugin nor the engine authors entries. |

Bundle status: this is the reference plugin-alone implementation — commands,
agents, skills, output styles, and hooks persist from the plugin package
directly; only the full rules reference tree, settings, and the gate engine
need `apothem install`.
