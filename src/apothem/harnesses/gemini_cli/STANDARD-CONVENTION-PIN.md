<!-- SPDX-License-Identifier: MIT -->

# Gemini CLI Standard Convention Pin

## Snapshot

- Snapshot date: 2026-11-28
- Snapshot note (2026-11-28): every cited page re-read. The pinned docs files are byte-identical at commit `fb972b2f87fe7d5b06d37eac711490162d98de2c` and at the current `main` commit `60f8082b14ffa7f10b608270232f3f57b5abbec8`, except `docs/tools/mcp-server.md`, whose only change is OAuth issuer (`iss`) validation text and two new `oauth` keys (`authorizationResponseIssParameterSupported`, `allowPrivateNetwork`) that touch no claim here. The live pages for subagents and MCP, the tools reference, the releases page and the transition post were re-read the same day. Every claim below still holds; additions recorded: subagents also load from user-level `~/.gemini/agents/*.md` and accept an optional per-agent `mcpServers` frontmatter object; hooks also load from a system `/etc/gemini-cli/settings.json` and from extensions; the context file name is configurable through `context.fileName`; `grep_search` keeps the legacy alias `search_file_content`.
- Previous snapshot note (2026-10-25): refreshed against the Gemini CLI docs at commit `fb972b2f87fe7d5b06d37eac711490162d98de2c` of `github.com/google-gemini/gemini-cli` (GEMINI.md context, custom commands, skills, hooks, MCP, memory files). Correction: Gemini CLI stores durable memories by editing Markdown memory files (project `GEMINI.md`, a private per-project memory folder, and `~/.gemini/GEMINI.md`), so the registry memory cell is `native` through the `GEMINI.md` anchor; the earlier "Auto Memory inbox" reading is not in these docs. Subagent MCP wildcard (`tools: mcp_<server>_*`) and the MCP server-naming rule re-read on 2026-10-25 from the live docs pages listed under Vendor Sources. Previous 2026-10-03, 2026-06-25.
- Adapter source: `src/apothem/harnesses/gemini_cli/`.
- Upstream authority: `github.com/google-gemini/gemini-cli` docs read at commit
  `fb972b2f87fe7d5b06d37eac711490162d98de2c` — an immutable pin.
- Evidence level: official-source-backed for the surfaces below; no vendor-native UI claim is made here.
- Lifecycle decision (2026-11-28): legacy, maintenance only. The registry
  entry sets `lifecycle="legacy"` with `successor="antigravity"`; `apothem
  harnesses list` and `show` print the notice, and the harness page points new
  users to the antigravity adapter.
- Lifecycle (re-read 2026-11-28): Google's post "An important update:
  Transitioning Gemini CLI to Antigravity CLI" (2026-05-19,
  <https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/>)
  says Gemini CLI stopped serving Google AI Pro and Ultra plans and free
  Gemini Code Assist for individuals on 2026-06-18, in favour of Antigravity
  CLI (binary `agy`). Organizations with a Gemini Code Assist Standard or
  Enterprise license keep unchanged access, with continued updates, and so do
  paid Gemini and Gemini Enterprise Agent Platform API keys; the post gives no
  end date for them. The live docs (<https://geminicli.com/docs/core/subagents/>,
  read 2026-11-28) carry a banner that Gemini CLI was replaced by Antigravity
  CLI for unpaid-tier and Google One users on June 18th, 2026, and a notice
  that it has not been optimized for the newest Gemini model, pointing to
  Antigravity for it. The project still ships: the releases page
  (<https://github.com/google-gemini/gemini-cli/releases>, read 2026-11-28)
  lists v0.71.1 (2026-11-24) as the latest release, with nightly and preview
  builds after it, and the repository is not archived. So this adapter stays
  valid for those paid and enterprise accounts.

## Native Surfaces

- Project context anchor (re-read 2026-11-28): `<project>/GEMINI.md`, loaded
  with `~/.gemini/GEMINI.md`, workspace and parent-directory files, and
  just-in-time files; the name is configurable through the `context.fileName`
  setting (default `GEMINI.md`). Antigravity, the Copilot CLI,
  and Zed also read a project `GEMINI.md`, so the Apothem block is tool-neutral
  and the registry records Gemini CLI as the file's owner. The global
  `~/.gemini/GEMINI.md` belongs to the antigravity adapter, so this project-scope
  adapter writes under `<project>/` only.
- MCP (re-read 2026-11-28): the top-level `mcpServers` object in the operator-owned `settings.json`
  (user `~/.gemini/settings.json`, project `.gemini/settings.json`), with stdio
  (`command`/`args`) and HTTP (`url` for SSE, `httpUrl` for streamable)
  servers. Apothem names this surface and authors no entries.
- Hooks (re-read 2026-11-28): a native `hooks` object in `settings.json`
  (project `.gemini/settings.json`, user `~/.gemini/settings.json`, system
  `/etc/gemini-cli/settings.json`, plus extension-defined hooks) spanning eleven
  events (SessionStart, SessionEnd, BeforeAgent, AfterAgent, BeforeModel,
  AfterModel, BeforeToolSelection, BeforeTool, AfterTool, PreCompress,
  Notification).
  Apothem keeps its hook prose as support material under
  `<project>/.gemini/.apothem/support/` and registers no native hooks (the
  operator owns `settings.json`).
- Skills (re-read 2026-11-28): built-in, extension, user (`~/.gemini/skills/` or `~/.agents/skills/`),
  and workspace (`.gemini/skills/` or `.agents/skills/`, the `.agents` alias
  taking precedence) tiers, each a `SKILL.md` folder. Apothem installs to
  `<project>/.gemini/skills/`. The user tier's `~/.agents/skills/` is Codex's
  shared root, so a Codex install's skills reach Gemini CLI too.
- Commands (re-read 2026-11-28): TOML custom commands (`.toml`, required `prompt`, optional
  `description`) under `~/.gemini/commands/` (user) / `.gemini/commands/`
  (project). Apothem converts its command cohort to this native TOML shape:
  `description` from the source, and a `prompt` holding the command body with
  the source frontmatter and license comment stripped. Every other source key
  is dropped (see `conversion_losses` in `capabilities.yml`).
- Subagents (re-checked 2026-11-28 against
  <https://geminicli.com/docs/core/subagents>): Markdown files with YAML
  frontmatter under `.gemini/agents/` (project) or `~/.gemini/agents/` (user);
  `name` and `description` are required, and `kind` (`local` default or
  `remote`), `tools` (an allowlist of Gemini tool names; omitted means every
  tool), `mcpServers` (inline MCP servers isolated to that agent), `model`
  (default `inherit`), `temperature` (default 1), `max_turns` (default 30) and
  `timeout_mins` (default 10) are optional. Apothem writes project agents only
  and emits no per-agent `mcpServers`. The `gemini_agents` converter emits `name`,
  `description`, `kind: local`, the source tool grant minus its deny list
  mapped to Gemini tool names (`Read` to `read_file` / `read_many_files` /
  `list_directory`, `Glob` to `glob`, `Grep` to `grep_search`, `Bash` to
  `run_shell_command`, `Write` to `write_file`, `Edit` to `replace`,
  `WebSearch` to `google_web_search`, `WebFetch` to `web_fetch`, `TodoWrite`
  to `write_todos`, per <https://geminicli.com/docs/reference/tools>, re-read
  2026-11-28; `grep_search` lists `search_file_content` as a legacy alias), and
  `max_turns` from `maxTurns`. No model is set, so it inherits. The `tools`
  field accepts wildcards: `*` (every tool), `mcp_*` (every tool of every
  connected MCP server) and `mcp_<server>_*` (every tool of one server, for
  example `mcp_my-server_*`); the page's schema table writes the last form as
  `mcp_server_*`, the wildcard section as `mcp_my-server_*`, and the example uses
  the server's own name. The MCP page names every MCP tool `mcp_{serverName}_{toolName}`,
  says the policy parser splits it on the first underscore after `mcp_`, and tells
  authors not to use underscores in server names. The page lists no other
  character rule for server names, so Apothem writes a per-server entry only for
  a name of letters, digits and `-`. For an agent the profile's
  `agent_mcp_servers` key lists, the `gemini_agents` converter appends one
  `mcp_<server>_*` entry per addressable server to the explicit `tools` list
  (sorted, unique); an agent with no `tools` field or one holding `mcp_*`
  already reaches every server and is left unchanged.
- Memory (re-read 2026-11-28): the memory tool edits Markdown memory files — shared project
  instructions in repository `GEMINI.md` files, private notes in a per-project
  memory folder, cross-project preferences in `~/.gemini/GEMINI.md` — and the
  stored facts load into every session.
- Web fetch (`web_fetch` = **yes**): built-in `web_fetch` and
  `google_web_search` tools, documented at `docs/tools/web-fetch.md` and
  `docs/tools/web-search.md` in the same repository (re-read 2026-11-28 at
  the pinned commit `fb972b2f87fe7d5b06d37eac711490162d98de2c`, at the
  `v0.71.1` tag and at `main` commit `60f8082b14ffa7f10b608270232f3f57b5abbec8`; the June 2026 reading was at commit
  `013914071c5412188661014f2670ce3818cb98c3`).

## Vendor Sources

First retrieved 2026-10-03 unless marked, at commit `fb972b2f87fe7d5b06d37eac711490162d98de2c`; every source below re-read 2026-11-28 (the commit-pinned files compared against `main` commit `60f8082b14ffa7f10b608270232f3f57b5abbec8`).

- <https://raw.githubusercontent.com/google-gemini/gemini-cli/fb972b2f87fe7d5b06d37eac711490162d98de2c/docs/cli/gemini-md.md> (context files)
- <https://raw.githubusercontent.com/google-gemini/gemini-cli/fb972b2f87fe7d5b06d37eac711490162d98de2c/docs/cli/custom-commands.md> (TOML commands)
- <https://raw.githubusercontent.com/google-gemini/gemini-cli/fb972b2f87fe7d5b06d37eac711490162d98de2c/docs/tools/mcp-server.md> (`mcpServers`)
- <https://raw.githubusercontent.com/google-gemini/gemini-cli/fb972b2f87fe7d5b06d37eac711490162d98de2c/docs/tools/memory.md> (memory files)
- <https://raw.githubusercontent.com/google-gemini/gemini-cli/fb972b2f87fe7d5b06d37eac711490162d98de2c/docs/cli/skills.md> (skill tiers; retrieved 2026-10-02, re-read 2026-11-28)
- <https://raw.githubusercontent.com/google-gemini/gemini-cli/fb972b2f87fe7d5b06d37eac711490162d98de2c/docs/hooks/index.md> (hook events; retrieved 2026-10-02, re-read 2026-11-28)
- <https://geminicli.com/docs/core/subagents/> (subagent paths, frontmatter fields, `tools` wildcards `*`, `mcp_*`, `mcp_<server>_*`; live page, not commit-pinned; retrieved 2026-10-25, re-read 2026-11-28)
- <https://geminicli.com/docs/tools/mcp-server/> (`mcp_{serverName}_{toolName}` names, no underscores in server names; live page, not commit-pinned; retrieved 2026-10-25, re-read 2026-11-28)
- <https://geminicli.com/docs/reference/tools> (built-in tool names; live page, not commit-pinned; re-read 2026-11-28)
- <https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/> (lifecycle; re-read 2026-11-28)
- <https://github.com/google-gemini/gemini-cli/releases> (Gemini CLI releases, tagged `v` and the version, with nightly and preview builds marked as prereleases; live page, not commit-pinned; retrieved 2026-11-03, re-read 2026-11-28)

## Discovery Targets

- Discovery target: mcp_servers by 2027-07-15 — re-review whether Apothem should render the profile's MCP inventory into `.gemini/settings.json` or keep naming it as operator-owned. Decided 2026-11-28: not now. Apothem does not manage MCP servers; users keep their own MCP configuration, and the adapter authors no entries. The date is the re-review, staggered across the pins so they do not all fall due together.

## Recommended Postfix Rendering

- Status: supported as plain text.
- Mechanism: Apothem emits the literal ` (Recommended)` suffix in the option label. Gemini CLI-facing templates preserve that suffix as authored.
- Boundary: this pin does not claim a harness-native recommended-option widget. It only pins the text-rendered convention used by `rules/interactive-questions.md`.

## Long Context and Compaction

- Status: profile-managed.
- Mechanism: Apothem keeps full-suite `/plan-execute` runs continuous by externalizing state to `.apothem/plans/`, compacting or restarting the harness session at phase boundaries as needed, and restoring via the Blind Bootstrap sequence.
- Boundary: this pin does not claim vendor-native autocompaction or a long-context size. It pins the adapter-local state handoff and compaction-restoration convention used by `rules/context-management.md`.

## Large-Codebase Practice Projection

- Layered context: declared in `capabilities.yml` under `layered_context_surface`; no vendor-native hierarchy is claimed beyond the adapter's documented file/template surface.
- LSP symbol navigation: `tracked-gap` until a vendor-ratified plugin or tool surface is pinned.
- Hook learning capture: routed through the `persistent-conventions-vigilance` artifact-evolution cycle; pass-class hooks stay silent and recurring findings become rule, skill, hook, or documentation updates.

## Plugin-alone Persistence

Gemini CLI exposes a vendor extension surface (`gemini extensions install`). The
repo root IS the extension root: `gemini-extension.json` (manifest), `GEMINI.md`
(the manifest's `contextFileName` anchor), and a sibling `commands/apothem.toml`
the harness auto-discovers. Installing the extension *alone* — without running
`apothem install` — persists only what the vendor extension surface carries; the
full per-project cohort still requires the engine, which converts each Apothem
artifact to its Gemini-native shape.

| Artifact class | Persists extension-alone? | Mechanism / limit |
|---|---|---|
| Context anchor (rules-as-text) | Yes | `GEMINI.md` is loaded as session context by `contextFileName`; it now embeds the core engineering disciplines (Plans-Locality, Authority hygiene, Definitiveness, Production-ready, Plain-language) so those directives persist as context text. |
| Commands | Bootstrap only | The bundled `/apothem` command (`commands/apothem.toml`) auto-discovers and persists; it shells `npx @ahmed-g-gad/apothem`. The full converted command cohort (`.gemini/commands/*.toml`) requires `apothem install`. |
| Skills | No — requires `apothem install` | The extension manifest bundles no skills; `.gemini/skills/*/SKILL.md` lands only via the engine. |
| Rules (as native primitive) | No — platform limit | Gemini CLI has no native rules-directory primitive; Apothem rules persist as the `GEMINI.md` context text above, or as the engine-installed `.gemini/.apothem/support/rules/` reference tree. |
| Hooks | No — platform limit | Native `settings.json` hooks are operator-owned; Apothem does not register them. Hook support material lands only via `apothem install` under `.gemini/.apothem/support/hooks/`. |
| MCP servers | No — operator-owned | `mcpServers` lives in operator-owned `settings.json`; neither the extension manifest nor the engine authors MCP entries. |
| Tools / settings | No — operator-owned | `settings.json` is operator-owned and never written by the adapter or the extension. |

Bundle wiring status: the extension bundle persists the context anchor + the
`/apothem` bootstrap command. Embedding the full converted command, skill, and
agent cohort into the extension package is a documented future enhancement —
the conversion logic lives in the engine (`gemini_commands` / `gemini_agents`
modes in `propagation-manifest.yaml`), so a build step that pre-renders those
into a bundled `commands/` + `.gemini/` tree would let the extension carry the
cohort without a post-install engine run.
