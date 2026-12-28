# Gemini CLI Standard Convention Pin

## Snapshot

- Snapshot date: 2026-12-27
- Snapshot note (2026-12-27): v0.74.1 is still the latest release. The custom-commands, import, extension-reference and best-practices pages were read, and the CLI was run offline: `gemini extensions validate` accepts the extension. Found: inside a shell block Gemini CLI escapes `{{args}}` into one shell argument, so a command that takes several words asks the model to run it with `run_shell_command`; and `@name` in a context file is read as a file to import, so the profile block writes a GitHub name as its address.
- Snapshot note (2026-12-22): the releases from v0.72.0 to v0.74.1 (published 2026-12-17) were searched by keyword, and the pinned docs files were compared between `main` commit `60f8082b14ffa7f10b608270232f3f57b5abbec8` and the `v0.74.1` tag: only `docs/tools/mcp-server.md` changed, by a note on `npx`. The sandbox and extension reference pages were read at the `v0.74.1` tag. Changes found: the default container sandbox image has no `npx`, and an extension update asks for consent again when its content changes (see Plugin-alone Persistence below). The live pages keep their 2026-11-28 reading.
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
  (<https://github.com/google-gemini/gemini-cli/releases>, read 2026-12-22)
  lists v0.74.1 (2026-12-17) as the latest release, with nightly and preview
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
  <https://geminicli.com/docs/core/subagents/>): Markdown files with YAML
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
  to `write_todos`, per <https://geminicli.com/docs/reference/tools/>, re-read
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
  the pinned commit `fb972b2f87fe7d5b06d37eac711490162d98de2c` and at `main`
  commit `60f8082b14ffa7f10b608270232f3f57b5abbec8`, and unchanged at the
  `v0.74.1` tag, compared 2026-12-22; the June 2026 reading was at commit
  `013914071c5412188661014f2670ce3818cb98c3`).

## Browser and Computer Use

- Capability: `computer_use` = browser **built-in**, desktop **via-mcp**.
  The backing dimension for `rules/tool-use-discipline.md` §4 (the most
  direct tool first; desktop control only where nothing else reaches).
- Browser, built-in: the browser agent is a subagent backed by a bundled `chrome-devtools-mcp` server that Gemini CLI starts itself; it needs Chrome 144 or later and asks for consent on first use.
- Desktop, via MCP: no built-in desktop-control tool is documented; an MCP server in `settings.json` `mcpServers` can add one.
- Evidence: <https://geminicli.com/docs/core/subagents/> (living docs, no-immutable-source exception), read 2026-12-22.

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
- <https://geminicli.com/docs/reference/tools/> (built-in tool names; live page, not commit-pinned; re-read 2026-11-28)
- <https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/> (lifecycle; re-read 2026-11-28)
- <https://github.com/google-gemini/gemini-cli/releases> (Gemini CLI releases, tagged `v` and the version, with nightly and preview builds marked as prereleases; live page, not commit-pinned; retrieved 2026-11-03, re-read 2026-12-22)
- <https://github.com/google-gemini/gemini-cli/blob/v0.74.1/docs/cli/sandbox.md> (what the default container sandbox image holds; read 2026-12-22)
- <https://github.com/google-gemini/gemini-cli/blob/v0.74.1/docs/extensions/reference.md> (when an extension update asks for consent again; read 2026-12-22)

## Usage Signals

- Usage signal: **none usable**, so Apothem registers no [usage pause](https://apothem.ahmedgad.com/docs/reference/hooks/#usage-pause) here; the save-state guidance in `rules/context-management.md` is the fallback.
- What exists: the hook base fields are `session_id`, `transcript_path`, `cwd`, `hook_event_name` and `timestamp`; the model response adds `usageMetadata.totalTokenCount`. No field has a quota or a limit.
- Evidence: <https://geminicli.com/docs/hooks/reference/>, read 2026-12-23.

## Discovery Targets

- Discovery target: mcp_servers by 2027-07-15 — re-review whether Apothem should render the profile's MCP inventory into `.gemini/settings.json` or keep naming it as operator-owned. Decided 2026-11-28: not now. Apothem does not manage MCP servers; users keep their own MCP configuration, and the adapter authors no entries. The date is the re-review, staggered across the pins so they do not all fall due together.

## Long Context and Compaction

- Status: profile-managed.
- Mechanism: Apothem keeps full-suite `/plan-execute` runs continuous by externalizing state to `.apothem/plans/`, compacting or restarting the harness session at phase boundaries as needed, and restoring via the Blind Bootstrap sequence.
- Vendor compaction: at a share of the context window, `model.compressionThreshold` (default 0.5).
- Memory: `GEMINI.md` files, with `/memory show` and `/memory reload`. `experimental.autoMemory` is off by default; its proposals wait for approval.
- Model, effort and planning controls: in `src/apothem/lib/harness_model_controls.py`. Evidence: <https://geminicli.com/docs/cli/model/>, <https://geminicli.com/docs/cli/generation-settings/>, <https://geminicli.com/docs/cli/plan-mode/> and <https://geminicli.com/docs/core/subagents/>, read 2026-12-26.
- Parallel work: a subagent cannot call another. The page gives no limit on how many run at once.
- Evidence: <https://geminicli.com/docs/reference/configuration/> (its first 100,000 characters), <https://geminicli.com/docs/cli/gemini-md/> and <https://geminicli.com/docs/core/subagents/>, read 2026-12-23.
- Adapter boundary: the install sets none of these keys; `rules/context-management.md` has the state handoff.

## Large-Codebase Practice Projection

- Layered context, LSP navigation and hook learning: the [shared state](../README.md#what-every-pin-shares).

## Plugin-alone Persistence

Gemini CLI exposes a vendor extension surface (`gemini extensions install`). The
repo root IS the extension root: `gemini-extension.json` (manifest), `GEMINI.md`
(the manifest's `contextFileName` anchor), and a sibling `commands/apothem.toml`
the harness auto-discovers. Installing the extension *alone* — without running
`apothem install` — persists only what the vendor extension surface carries; the
full per-project cohort still requires the engine, which converts each Apothem
artifact to its Gemini-native shape.

Updates (read 2026-12-22 at `v0.74.1`,
<https://github.com/google-gemini/gemini-cli/blob/v0.74.1/docs/extensions/reference.md>):
from v0.73.0 `gemini extensions update` asks for consent again when hooks,
context files, skills, sub-agents, commands, policy files, MCP server entries,
settings or any other file of the extension changed; a change to the manifest's
`version` alone does not ask, and declining keeps the installed version.
`commands/apothem.toml` names the npm package version, so every Apothem release
changes a command and asks.

| Artifact class | Persists extension-alone? | Mechanism / limit |
|---|---|---|
| Context anchor (rules-as-text) | Yes | `GEMINI.md` is loaded as session context by `contextFileName`; it now embeds the core engineering disciplines (Plans-Locality, Authority hygiene, Definitiveness, Production-ready, Plain-language) so those directives persist as context text. |
| Commands | Bootstrap only | The bundled `/apothem` command (`commands/apothem.toml`) auto-discovers and persists; it asks the model to run `npx @ahmed-g-gad/apothem` with the words the user typed. From v0.74.0 the default container sandbox image has no `npm` or `npx` (<https://github.com/google-gemini/gemini-cli/blob/v0.74.1/docs/cli/sandbox.md>, read 2026-12-22), so the command needs a session outside that sandbox or a sandbox image with `npx` (inferred from the page, not run). The full converted command cohort (`.gemini/commands/*.toml`) requires `apothem install`. |
| Skills | No — requires `apothem install` | The extension manifest bundles no skills; `.gemini/skills/*/SKILL.md` lands only via the engine. |
| Rules (as native primitive) | No — platform limit | Gemini CLI has no native rules-directory primitive; Apothem rules persist as the `GEMINI.md` context text above, or as the CLI-installed `.gemini/.apothem/support/rules/` reference tree. |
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
