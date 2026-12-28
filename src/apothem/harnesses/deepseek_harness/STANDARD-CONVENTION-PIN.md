# DeepSeek Harness Standard Convention Pin

## Snapshot

- Snapshot date: 2026-12-28
- Pinned release: `dsh-v0.4.0-rc.1` (commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`, read 2026-12-28). The npm package `@deepseek-ai/dsh` served `0.4.0-rc.1`, published 2026-12-26, on its `latest` and `next` dist-tags (read 2026-12-27 from the npm registry).
- Snapshot note (2026-12-28): each file cited below was compared with the same file at `dsh-v0.3.0-rc.4` (commit `22a53e17f6b4c38096bfa655da76c46f2f9887b3`). Instruction files, homes, skill sources and keys, commands, subagents, MCP rows and web tools are unchanged for this adapter. Compaction now starts at 90% of the window or with 32,768 tokens left. Desktop control, the browser providers, the reasoning effort settings and the hook bridge below are in both releases.
- Preview status: the repository README calls DeepSeek Harness a developer preview and warns that compatibility-breaking changes will come (read 2026-12-28 at the pinned commit). Every fact below holds for the pinned tag only; re-read this pin against each new tag.
- Executable and package: `dsh`, published as the npm package `@deepseek-ai/dsh` (MIT); the README runs it with `npx @deepseek-ai/dsh web` (read 2026-12-28).
- Adapter source: `src/apothem/harnesses/deepseek_harness/`
- Evidence level: vendor source and package READMEs pinned to a release commit; no vendor-native UI claim is made here. The package's own skill provider (`@deepseek-ai/dsh-skill-filesystem` 0.4.0-rc.1) was run on an installed home on 2026-12-27 and found every Apothem skill with no warning. The `dsh` program itself was not run.

## Instruction Files

- User-global chain (read 2026-12-28, `packages/context/agent-instructions/README.md`): `$DSH_HOME/AGENTS.md`, then `<agentsHome>/AGENTS.md`. The project chain loads every candidate file from the project root (the nearest folder holding `.git`) down to the working folder. The base candidates are `AGENTS.md` and `CLAUDE.md`; `AGENTS.local.md` and `CLAUDE.local.md` are local overlays in project folders only. A `CLAUDE.md` whose trimmed text matches its `AGENTS.md` renders once.
- Budget: `dsh-base` mounts the plugin with `maxBytes` 65,536 for each chain. Over budget, broader files are dropped first, and in the user-global chain the harness-home file is dropped before the shared-root file.
- Homes (read 2026-12-28, `packages/util/home-paths/README.md` and `src/index.ts`): the harness home is an explicit path, else `$DSH_HOME`, else `~/.dsh`; the agents root is an explicit path, else `$DSH_AGENTS_HOME`, else `~/.agents`. A blank or whitespace-only value counts as unset. `~`, `~/` and `~\` are expanded; other `~name` forms are kept as written. The result is resolved to an absolute path.
- Adapter mapping: the adapter writes an operator-owned managed block into `$DSH_HOME/AGENTS.md` (default `~/.dsh/AGENTS.md`), found through `dsh_home()` in `src/apothem/lib/dsh_home.py`, which applies the same order, blank rule and `~` expansion. The adapter does not write `<agentsHome>/AGENTS.md` or any project file.

## Subagent and Skills Surface Projection

- Skills (read 2026-12-28, `docs/subsystems/skills.md` and `packages/skill/skill-filesystem/README.md`): the filesystem provider ranks sources `<projectRoot>/.dsh/skills` (100), `<projectRoot>/.agents/skills` (200), custom roots (300), `<dshHome>/skills` (400), `<agentsHome>/skills` (500) and bundled skills (600). A skill is `<name>/SKILL.md` or a flat `<name>.md` with a kebab-case name. Frontmatter `name` and `description` are required; `whenToUse`, `metadata`, `disable-model-invocation` and `user-invocable` are optional, and omitting `disable-model-invocation` or `user-invocable` leaves its surface permitted: the model may start the skill and the user may run it as `/name`.
- Invocation (read 2026-12-28, `packages/skill/tool-skill/README.md`): users invoke a user-invocable skill as `/name`, which is the only way to start a skill that sets `disable-model-invocation: true`. Catalog descriptions are capped by `catalogDescriptionMaxLength`; skill bodies are not.
- Adapter mapping: skills and command prompts (converted to skills) go to the shared `~/.agents/skills/`, the `<agentsHome>/skills` source at its default. When `DSH_AGENTS_HOME` names another folder, `apothem install` prints a warning that DeepSeek Harness will not read the installed skills and says how to fix it; the adapter does not follow the variable, because `~/.agents/skills/` is one shared folder that other registered tools read at that path.
- Slash commands (read 2026-12-28, `packages/interaction/commands/README.md`): commands are registered in plugin code with `ctx.commands.register()`, and an unknown slash command is rejected. There is no Markdown command file surface, so Apothem's commands ship as user-invocable skills.
- Subagents (read 2026-12-28, `packages/subagent/README.md` and `docs/subsystems/subagent.md`): delegation is plugin code (in-process spawn and fork, ACP, Codex, Claude Code and DSH SDK backends) and child presets are composition settings; no agent definition file is documented. Apothem's agent definitions land as reference material under `$DSH_HOME/.apothem/support/agents/`, named from the instruction block.
- Built-in names (read 2026-12-28): the package READMEs document the commands `/compact`, `/feedback`, `/goal`, `/plan`, `/export`, `/permission` and the experimental `/timeline`; the Web app adds `/model`, `/file` and the experimental `/side`; and the bundled skills are `office`, `dsh-doc` and the opt-in `dsh-badge`. `src/apothem/lib/harness_builtin_names.py` reserves them so no Apothem skill takes one of these names.

## MCP Surface Projection

- Status (read 2026-12-28, `packages/mcp/mcp-client/README.md`, `apps/cli/reference/README.md` and `docs/user/develop/basic/publish.md`): an MCP server is a `@deepseek-ai/dsh-mcp-client` row whose `config` names `serverName` and a `stdio` (`command`, `args`, `env`, `cwd`) or `streamable-http` (`url`, `headers`) transport. Rows live in `cordis.patch.yml` layers applied in the order bundle patches, profile `cordis.patch.yml`, home `$DSH_HOME/cordis.patch.yml`, then `--patch`. A patch is a YAML list of operations and replaces a row's whole `config`. The CLI ships the client, but no server is enabled by default because a server command is trusted executable code.
- Mechanism: Apothem names this surface in `capabilities.yml` but writes no row; the patch files are operator-owned and may hold `!!js` tags the adapter does not parse.
- Boundary: this pin claims only that the surface exists, not that Apothem materializes it.

## Hook Surface Projection

- Status: DeepSeek Harness reads no hook file by default. Lifecycle listeners are registered by plugin code.
- Opt-in bridge (read 2026-12-28, `packages/experimental/hooks-claude-code/README.md`): the experimental first-party package `@deepseek-ai/dsh-hooks-claude-code` runs command hooks from a Claude Code hooks file that the user names in `configPath`. A hook can block a prompt or a tool call, or ask, and it can add context. It can't approve a call. A hook that fails to run is logged, and the agent goes on. `dsh-hooks-codex` does the same for Codex hook files.
- Mechanism: Apothem's hook scripts land as reference material under `$DSH_HOME/.apothem/support/hooks/`; nothing registers them with DeepSeek Harness, and Apothem adds no bridge row.

## Undocumented at the Pinned Tag

- A Markdown or file-based slash-command surface, a subagent definition file, a hook file read by default, a statusline surface and an output-style surface: none is documented, so none is part of the native surface.
- Chinese command aliases appear in `packages/interaction/commands/src/builtin.ts` only, not in a README; they are not reserved.
- The `https://deepseek.com/harness` product page and the docs site at `https://deepseek-harness.github.io/deepseek-harness/` were not used as evidence; every fact above comes from files at the pinned commit.

## Browser and Computer Use

- Capability: `computer_use` = browser **via-mcp**, desktop **built-in**.
  The backing dimension for `rules/tool-use-discipline.md` §4 (the most
  direct tool first; desktop control only where nothing else reaches).
- Desktop: Computer use is part of the Web and Desktop app on macOS and Windows and is on by default (Plugins, Built-in plugin settings). macOS asks for the Accessibility and Screen Recording permissions.
- Browser: no provider is on by default. The user mounts `dsh-browser-use` with one experimental provider package: Playwright MCP, Chrome DevTools MCP or Stagehand. Two of the three are MCP servers, so the value is **via-mcp**.
- Evidence: <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/computer-use.md> and <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/browser-use.md>, read 2026-12-28.

## Vendor Sources

All retrieved 2026-12-28 at commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` (tag `dsh-v0.4.0-rc.1`), unless the line says otherwise.

- <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/README.md> (developer-preview notice, `npx @deepseek-ai/dsh web`)
- <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/context/agent-instructions/README.md> (instruction chains, candidates, budget)
- <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/util/home-paths/README.md> (`DSH_HOME`, `DSH_AGENTS_HOME`, defaults)
- <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/util/home-paths/src/index.ts> (blank values, `~` expansion)
- <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/subsystems/skills.md> (skill source ranks, invocation keys)
- <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/skill/skill-filesystem/README.md> (skill frontmatter, `dshHome` and `agentsHome`)
- <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/skill/tool-skill/README.md> (`/name` invocation, catalog)
- <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/interaction/commands/README.md> (commands registered in code)
- <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/subagent/README.md> (subagent backends)
- <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/mcp/mcp-client/README.md> (MCP client rows)
- <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/apps/cli/reference/README.md> (patch layer order)
- <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/develop/basic/publish.md> (patch format; no MCP server enabled by default)
- <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/bundle/base/README.md> (the core every shipped `web`, `headless`, `sdk` and `acp` profile includes; web search and HTTP(S) fetch)
- <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/web/tool-web/README.md> (`web_search` and `web_fetch`)
- Built-in command and skill packages at the same commit: `packages/compaction/command-compact`, `packages/feedback/command-feedback`, `packages/goal/command-goal`, `packages/plan/plan-mode`, `packages/session-query/session-log-export`, `packages/interaction/permission-presets`, `packages/experimental/timeline`, `packages/skill/skill-office` and `packages/experimental/skill-badge` (each folder's `README.md`).
- <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/docs/user/guide/providers.md> (the Effort menu, `llm-deepseek.reasoningEffort`)
- <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/subagent/tool-subagent/README.md> (`modelSelection`, `agentOptions`)
- <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/experimental/hooks-claude-code/README.md> (the opt-in hook bridge)
- <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/compaction/compaction-basic/README.md> (when compaction starts)
- <https://registry.npmjs.org/@deepseek-ai/dsh> (dist-tags; retrieved 2026-12-27)

## Discovery Targets

- Discovery target: mcp_servers by 2028-01-17 — re-review whether Apothem should write `@deepseek-ai/dsh-mcp-client` rows into `$DSH_HOME/cordis.patch.yml` or keep naming the file as operator-owned. Decided 2026-12-21: not now. Apothem does not manage MCP servers; users keep their own MCP configuration, and the patch format may change before a stable release. The date is the re-review, staggered across the pins so they do not all fall due together.

## Long Context and Compaction

- Status: profile-managed.
- Mechanism: Apothem keeps full-suite `/plan-execute` runs continuous by keeping state in `.apothem/plans/`, compacting or restarting the session at phase boundaries as needed, and restoring through the Blind Bootstrap sequence. DeepSeek Harness ships a `/compact` command (`packages/compaction/command-compact/README.md`, read 2026-12-28).
- Vendor compaction: automatic in the shipped `dsh` base, at 90% of the window or when 32,768 tokens are left, whichever comes first (`thresholdRatio`, default `0.9`, and `headroomTokens`; `packages/compaction/compaction-basic/README.md` at tag `dsh-v0.4.0-rc.1`, read 2026-12-28).
- Boundary: this pin does not claim a context window size. It pins the adapter-local state handoff and compaction-restoration convention used by `rules/context-management.md`.
- Model, effort and planning controls: in `src/apothem/lib/harness_model_controls.py`. Evidence: `docs/user/guide/providers.md`, `packages/subagent/tool-subagent/README.md` and `packages/interaction/commands/README.md` at commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`, read 2026-12-28. A subagent call names `provider` and `model` together, and `reasoning_effort` only with both.

## Large-Codebase Practice Projection

- Layered context: declared in `capabilities.yml` under `layered_context_surface`; no vendor-native hierarchy is claimed beyond the instruction chains and skill sources above.
- LSP symbol navigation: `tracked-gap` until a vendor-documented plugin or tool surface is pinned.
- Hook learning capture: routed through the `persistent-conventions-vigilance` artifact-evolution cycle; pass-class hooks stay silent and recurring findings become rule, skill, hook, or documentation updates.

## Web-Fetch / Browser-Retrieval Surface

- Capability: `web_fetch` = **yes**. The backing dimension for `rules/authoritative-referencing-access.md §2` step 1 ("a fetch or browser capability").
- Vendor-confirmed: the `dsh-base` core lists web search and HTTP(S) fetch among the tools every profile built on it provides, and says web fetch runs without per-call approval; the `@deepseek-ai/dsh-tool-web` package names the tools `web_search` and `web_fetch`, either of which a composition can turn off.
- Evidence: vendor-doc-url <https://raw.githubusercontent.com/deepseek-ai/deepseek-harness/a27af8b2726eccfcbdbffc1c79b5100248bb81bc/packages/bundle/base/README.md>; snapshot-id commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` (tag `dsh-v0.4.0-rc.1`); snapshot-date 2026-12-28.
