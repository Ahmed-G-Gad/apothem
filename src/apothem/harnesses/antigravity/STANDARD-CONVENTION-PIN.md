# Antigravity Standard Convention Pin

## Snapshot

- Snapshot date: 2026-11-28
- Snapshot note: re-read on 2026-11-28 against every page listed under Vendor Sources, the cited tracker issues, the Gemini CLI transition post, and the permissions page (new source, for the web-fetch cell). Still true: the plugin folder, the rule files, triggers and size limits, the `plugin.json` schema, the skill folders, the hook locations, the MCP config paths, the sidecar data folder, the self-updater, and the docs index's lack of a memory page. Changed or new: the MCP page now also names a per-server tool-schema cache under the app-data folder and still keeps OAuth tokens in `~/.gemini/antigravity/mcp_oauth_tokens.json`; CLI 1.5.16 (2026-11-24) and App 2.36.0 (2026-11-27) also load user-global skills from `~/.agents/skills/`; the hooks pages list six events; plugin skills are namespaced `<plugin>:<skill>`; a plugin's `rules/AGENTS.md` loads as an always-on rule without frontmatter; the web-fetch cell moves from `discovery-pending` to `yes`; the transition post is dated 2026-05-19 and sets 2026-06-18 as the cutover. Previous snapshot 2026-11-03: refreshed against the Antigravity docs at `antigravity.google/docs` (plugins, build plugins, customization discovery, rules, skills, hooks, MCP, sidecars, CLI migration, CLI settings, CLI troubleshooting, changelog), the docs index, and the `google-antigravity/antigravity-cli` issue tracker. The plugin folder is now `~/.gemini/config/plugins/apothem/`, no longer `~/.gemini/antigravity-cli/plugins/apothem/` (see Plugin Location). The refresh also corrects the global hooks locations, the skills locations, the role of `~/.gemini/antigravity-cli/` (the CLI's app-data folder, not its customization root), and the `plugin.json` field list. The global rule files, the rule frontmatter and size limits, and the MCP paths read the same as on 2026-10-03. Previous 2026-10-03.
- Snapshot note (2026-11-29 follow-ups): the customization discovery page and the changelog were read again for the `~/.agents/skills/` double listing (see Skills), which is now confirmed from the docs and documented; the registry records Antigravity as a reader of `~/.agents/skills/`. The `capabilities.yml` `web_fetch` comment now carries the evidence triple of the Web fetch entry.
- Adapter source: `src/apothem/harnesses/antigravity/`.
- Evidence level: vendor-doc pinned (living docs; the pages carry no version or commit, so the no-immutable-source exception stands; the CLI changelog and the issue tracker supply the version evidence for the plugin folder). No vendor-native UI claim is made here.

## Plugin Location

- Plugin root: `~/.gemini/config/plugins/apothem/`. Current Antigravity CLI
  releases (binary `agy`) install plugins into, and load them from,
  `~/.gemini/config/plugins/<name>/`: the plugins page names it as the CLI's
  filesystem location, `agy plugin install` on CLI 1.2.7 placed a plugin there
  and a clean session loaded its rule (issue 1067), and the `/mcp` header on CLI
  1.2.13 names it (issue 1127). The Antigravity App and IDE load the same
  folder, so the plugin loads in all three. A plugin placed in that folder needs
  no registration: the plugins page documents manual placement there, CLI 1.2.11
  handles such plugins (one whose MCP server needs configuration variables
  starts disabled, as a plugin installed through `/plugin` does), and a
  `plugins.json` discovery manifest is optional and adds to the standard
  folders.
- Earlier folder: `~/.gemini/antigravity-cli/plugins/apothem/`, inside the CLI's
  private app-data folder. Issue 123 (2026-05-22) names
  `~/.gemini/antigravity-cli/plugins/<plugin_name>/` as the CLI's install path
  and `~/.gemini/config/plugins/` as the App's ("AGY 2.0") and IDE's, and the
  `/mcp` header read `Plugins (~/.gemini/antigravity-cli/plugins)` on
  2026-05-29 (issue 233). The docs kept naming that folder after the CLI's
  install target moved (issue 1067, 2026-09-20, reports the mismatch against
  CLI 1.2.7); the pages retrieved 2026-11-03 and again on 2026-11-28 name
  `~/.gemini/config/plugins/` and none of them names the earlier plugin folder.
- Evidence for the move (issue numbers are in
  `google-antigravity/antigravity-cli`):
  - CLI changelog, v1.0.2: the `agy plugin` subcommand installs downloaded
    plugins to the shared configuration folder `~/.gemini/config/` instead of
    the private app-data folder. The entry records the install target only: it
    names `~/.gemini/config/`, not `~/.gemini/config/plugins/`, and does not
    say which folders the CLI loads plugins from. The changelog page shows the
    placeholder date January 1, 2026 for v1.0.0 to v1.0.2; issue 123 reports
    1.0.1 on 2026-05-22 and announces the change for the next release.
  - Issue 123 (2026-05-23): a collaborator wrote that the CLI would default
    installation to `~/.gemini/config/plugins/` in the next release. On
    2026-09-05 a collaborator wrote on the same issue that the CLI's plugin
    installation paths had been unified there.
  - Issue 1067 (2026-09-20): on CLI 1.2.7, `agy plugin install` placed a plugin
    in `~/.gemini/config/plugins/<name>/`, and a clean session discovered it
    there and loaded its rule.
  - Issue 1165 (2026-10-05): a valid plugin staged in
    `~/.gemini/antigravity-cli/plugins/` passes `agy plugin validate` but is not
    listed by `agy plugin list` and not loaded, while a plugin under
    `~/.gemini/config/plugins/` is discovered. The report names no CLI version.
  - The `/mcp` panel header reads `Plugins (~/.gemini/config/plugins)` on CLI
    1.2.13 (issue 1127, 2026-09-29); it read
    `Plugins (~/.gemini/antigravity-cli/plugins)` on 2026-05-29 (issue 233).
- Supported minimum: none pinned. CLI 1.2.7 is the oldest release with direct
  evidence of loading plugins from `~/.gemini/config/plugins/`; the 1.0.2
  release note records the install target only. The CLI updates itself in the
  background (a check at most every 15 minutes;
  `AGY_CLI_DISABLE_AUTO_UPDATE=true` turns the updater off). Among the
  tracker's issues 1007 to 1407 (filed 2026-09-12 to 2026-11-03), the oldest
  CLI version named in a version field is 1.1.8 (issue 1155).
- Earlier installs: an install or update over an install that holds the earlier
  folder backs `~/.gemini/antigravity-cli/plugins/apothem/` up under the Apothem
  backup root and removes it, then writes the new folder; an uninstall
  removes the earlier folder and Apothem's files from the current one. A link
  in the earlier folder, or at its path, is left in place with a warning.
  Other files under `~/.gemini/antigravity-cli/` are not touched.
- Shared folder: the App and IDE load the same folder as the CLI (the plugins
  page lists manual placement in `~/.gemini/config/plugins/` for the App and
  for the IDE, and says plugins installed in the App appear in the CLI's
  Installed tab; the customization discovery page lists `~/.gemini/config/` as
  the personal scope of the App and the CLI; issue 1165 describes plugins as
  shared across the CLI, the Desktop App and the IDE). A plugin there reaches
  every surface, so the Apothem plugin's always-on rules, skills and helper
  definitions apply in the App and IDE as well as the CLI. `plugin.json` has no
  field that limits a plugin to one surface and the docs describe no other
  per-surface switch; issue 1165 asks for one.
- TODO(clarify): whether the current CLI (1.5.16, released 2026-11-24, the
  changelog's latest on 2026-11-28; 1.4.12 on 2026-11-03) still loads a
  plugin from `~/.gemini/antigravity-cli/plugins/`. `agy` does not run in the
  repository's checks and no CI job installs it, so a run of a current `agy`
  against a plugin staged there settles it. Issue 1165 reports that such a
  plugin is not loaded; the adapter writes only the new folder either way.

## Plugin rules and manifest (verified 2026-11-28)

- Rules: every `.md` file inside a `rules/` directory must start with YAML
  frontmatter declaring a valid `trigger` (`always_on`, `model_decision`,
  `glob`, or `manual`); a file without one, or with an unrecognised value, is
  silently discarded. `model_decision` requires `description`; `glob` requires
  `globs` (a comma-separated string, not a YAML array; the singular `glob` key
  is also accepted). The Antigravity CLI activates the rules packaged under
  `~/.gemini/config/plugins/<plugin-folder>/rules/`. The one exception is a
  plugin's `rules/AGENTS.md` or `rules/GEMINI.md`, which loads as an always-on
  rule with no frontmatter (build-plugins page); an `AGENTS.md` at the plugin
  root is ignored and `agy plugin validate` warns about it. The adapter writes
  neither file. `manual` rules load only on an `@` mention, which the CLI does
  not support.
  The adapter therefore converts each Apothem rule (`antigravity_rules` install
  mode): `alwaysApply: true` becomes `trigger: always_on`, a non-empty
  `pathFilter` becomes `trigger: glob` with `globs`, any other rule becomes
  `trigger: model_decision`; `description` is always emitted and the Apothem
  keys `name`, `pathFilter`, and `alwaysApply` are dropped.
- Always-on budget: all active global and `always_on` rules share a
  20,000-token budget; past it Antigravity demotes the largest rule files to
  `- <path>: <description>` pointers the agent reads on demand. The adapter
  emits five `always_on` rules (the four core rules and the rule index), about
  21,000 bytes or 6,000 tokens at 3.5 bytes per token, so none is demoted;
  every other rule is `glob`. Single rule files are truncated past 24,000
  bytes. No installed rule file exceeds that; the largest,
  `context-management-protocol`, is 23,097 bytes (measured 2026-12-24).
- Manifest: `plugin.json` at the plugin root (or `.antigravity-plugin/plugin.json`,
  which takes precedence) is checked by `agy plugin validate` against the
  published schema, which sets `additionalProperties: false`. `name` is the only
  required key (lowercase kebab-case). The schema also admits `$schema`,
  `displayName`, `description`, `version`, `disabled`, `logo`,
  `suggestedPrompts`, `skills`, `author`, `homepage`, `repository`, `license`,
  `keywords`, and `extensions`; `displayName`, `description`, `version`, `logo`,
  and `author` are required only for a Marketplace submission (read 2026-12-23,
  <https://antigravity.google/docs/build-plugins.md>). The template carries all
  of these, and up to three `suggestedPrompts`; `logo` names a square SVG that the
  install writes beside a `README.md`. The customization discovery page also
  accepts the manifest in a `.gemini-plugin/` subfolder.
- Agents: plugin agents live in `agents/<name>.md` (or
  `agents/<name>/agent.md`) with required `name` and `description`; the
  optional `mainAgent` and `subagent` keys both default to `true`, so each
  Apothem helper definition can run as a delegated subagent and can also be
  picked as the session's main agent. `tools` is an allowlist defaulting to all
  tools; the adapter leaves it out (see `conversion_losses` in
  `capabilities.yml`).
- Skill names: the vendor pages disagree (re-read 2026-12-20). The
  customization discovery page
  (<https://antigravity.google/docs/customization-discovery.md>) says skills
  from a plugin are named `<plugin>:<skill>`. The plugins pages
  (<https://antigravity.google/docs/plugins.md>,
  <https://antigravity.google/docs/plugins/?tab=cli>) and the build-plugins page
  (<https://antigravity.google/docs/build-plugins.md>) say a plugin skill is
  run as `/<skill-name>` (for example `/hello`) and name only MCP servers with
  a plugin prefix (`<plugin-name>_<server-key>`). `agy` does not run in the
  repository's checks, so neither form is observed. `agy plugin list --json`
  does not settle it: the CLI plugins page calls its output "full component
  names", yet its example lists each skill bare under its plugin (for example
  `firebase-ai-logic`), so it reads as the bare name under both forms. The docs
  name both forms and point users at the places Antigravity lists the skills it
  loaded: in the app, Settings (bottom of the left sidebar), then the project,
  then the Customizations section; in the CLI, `/skills`, which groups skills by
  source (customization discovery page, re-read 2026-12-20). Under either form
  the install leaves out `plan` and `goal`, because no page says which runs
  when a plugin skill shares a name with a built-in command.

## Antigravity CLI Surface Projection

- Context: Antigravity reads global rules from `~/.gemini/AGENTS.md`,
  `~/.gemini/GEMINI.md`, `~/.gemini/config/AGENTS.md`,
  `~/.gemini/config/GEMINI.md`, and `~/.gemini/config/rules/*.md`, and
  workspace rules from `AGENTS.md`, `GEMINI.md`, and `.agents/rules/*.md`.
  Each rule file is truncated past 24,000 bytes. This user-scope adapter writes
  the managed block in `~/.gemini/GEMINI.md`; Gemini CLI loads the same file,
  so the block is tool-neutral and the registry records Antigravity as the
  file's owner. The sibling project-scope gemini_cli adapter writes
  `<project>/GEMINI.md`.
- Migration: the earlier reading records Google folding the standalone Gemini
  CLI for individual tiers into Antigravity CLI (binary `agy`). The Google
  Developers Blog transition post, re-read 2026-11-28, is dated 2026-05-19 and
  sets 2026-06-18 as the date Gemini CLI stops serving Google AI Pro and Ultra
  subscribers and free Gemini Code Assist for individuals; access through
  Gemini Code Assist Standard or Enterprise licenses and through paid API keys
  is unchanged. The post does not mention `GEMINI.md` or `AGENTS.md`; the CLI
  migration page, re-read 2026-11-28, confirms that `~/.gemini/GEMINI.md`,
  workspace `GEMINI.md`, and `AGENTS.md` keep working.
- Customization root: `~/.gemini/config/`, shared by the CLI, the App, and the
  IDE. It holds `rules/`, `skills/`, `agents/`, `plugins/`, `hooks.json`, and
  `mcp_config.json`, plus the optional discovery manifests `skills.json`,
  `rules.json`, `agents.json`, and `plugins.json`. The sidecars page adds
  `sidecars/` and the global `config.json` that switches sidecars on.
- App-data folders: `~/.gemini/antigravity-cli/` is the CLI's own folder
  (`settings.json`, `keybindings.json`, `cache/`, `updater/`, `brain/`),
  `~/.gemini/antigravity/` is the App's, and `~/.gemini/antigravity-ide/` is the
  IDE's; the hooks page names all three as `<app_data_dir>`, which holds each
  one's session transcripts under `brain/`. `~/.gemini/antigravity/` also
  holds `sidecar_data/` (sidecars page), the legacy global skills folder
  `skills/` (the skills page now lists it under the IDE), and an MCP
  tool-schema cache under `mcp/<serverName>/` that the MCP page assigns to both
  the App and the IDE (the CLI's is `~/.gemini/antigravity-cli/mcp/`), and the
  MCP OAuth tokens in `mcp_oauth_tokens.json` (MCP page, re-read
  2026-11-28). Apothem writes no file into these folders. Releases before 2026-11-03 also listed `antigravity` (the retired
  pre-v1.0.1 Apothem tree at `~/.gemini/antigravity/`, a layout Apothem used
  before its first release) in the manifest's stale-sweep list, so every
  install and update backed up and removed the App's folder, with its MCP OAuth
  tokens, session transcripts, legacy skills and `sidecar_data/`. The list
  named no CLI data: its only entries under `~/.gemini/antigravity-cli/` were
  two machinery folders inside Apothem's own plugin folder. The entry is gone:
  install, update and uninstall no longer touch `~/.gemini/antigravity/`. Each
  earlier install or update that found the folder left a copy under
  `~/.apothem/backups/<timestamp>/antigravity/.gemini/antigravity/`, and
  Apothem keeps only the newest 10 Antigravity backup sets.
- Apothem plugin root: `~/.gemini/config/plugins/apothem/` (see Plugin
  Location).
- MCP: `mcpServers` in `mcp_config.json`, globally at
  `~/.gemini/config/mcp_config.json` and per workspace at
  `.agents/mcp_config.json`, plus `<plugin-root>/mcp_config.json` for an
  enabled plugin (stdio servers through `command`; remote servers through
  `serverUrl` or `url` over Streamable HTTP only, since the legacy HTTP+SSE
  transport and the `httpUrl` key are not supported). Tools load lazily by
  default. Apothem names this surface and authors no entries. This settles the earlier ambiguity between
  `~/.gemini/config/`, `~/.gemini/antigravity-cli/`, and `~/.gemini/antigravity/`:
  the first holds the configuration and the other two are app-data folders.
- Skills: workspace `.agents/skills/`, global `~/.gemini/config/skills/` (shared
  by the CLI and the App), and plugin-provided
  `~/.gemini/config/plugins/<plugin-folder>/skills/`. The CLI also loads
  `~/.gemini/antigravity-cli/skills/` and `~/.gemini/skills/`, which the App does
  not read and which take priority over a same-name skill elsewhere
  (customization discovery page). CLI 1.5.16 (2026-11-24 changelog entry) and
  App 2.36.0 (2026-11-27 entry) also discover user-global skills in
  `~/.agents/skills/`, with skills under
  `~/.gemini` winning a name collision; the skills and customization discovery
  pages re-read 2026-11-28 do not list that folder yet. Apothem installs its
  skills into its own plugin's `skills/` directory, a documented location, so
  the registry skills cell is `native`. Read as the customization discovery
  page puts it (the plugins pages give the unprefixed `/<skill-name>` instead;
  see Skill names above; under that reading a plugin skill and a
  `~/.agents/skills/` skill share a name, and the vendor docs do not cover that
  case, because the same-name ranking on the customization discovery page lists
  the repository, workspace, `~/.gemini/config/`, `~/.agents/skills/` and
  built-in sources and leaves plugins out), plugin skills are named
  `apothem:<skill>`, so a same-name skill that another Apothem adapter (Cline, Codex,
  DeepSeek Harness, GitHub Copilot, Grok Build, Muse Code, Windsurf, Zed) writes into `~/.agents/skills/` does
  not collide by name: on a machine with both installs, CLI 1.5.16 and App
  2.36.0 list each Apothem skill twice, once from the plugin and once from
  `~/.agents/skills/`. Confirmed from the docs on 2026-11-29: the customization
  discovery page (<https://antigravity.google/docs/customization-discovery>)
  says "Skills from a plugin are named `<plugin>:<skill>`, so they don't
  conflict with your other skills", and its same-name rule keeps one of two
  skills "When two skills or two custom agents have the same name", which a
  namespaced plugin skill never is; the changelog
  (<https://antigravity.google/docs/changelog>, CLI 1.5.16 of 2026-11-24 and App
  2.36.0 of 2026-11-27) adds discovery of `~/.agents/skills` "with skills in
  ~/.gemini taking precedence if two skills share the same name", a rule that
  again compares bare names. `agy` does not run in the repository's checks, so
  the double listing is read from those pages, not observed. Decided
  2026-11-29: documented, not avoided. Skipping the plugin skills when the
  shared folder already holds them would leave an Antigravity release older
  than CLI 1.5.16 or App 2.36.0 without Apothem's skills, would make the
  Antigravity install depend on other installs (an uninstall of the last of
  them would remove the only copy Antigravity loads), and would change what
  `apothem verify` checks; the plugin copy is also the one with the
  `apothem:` prefix the rest of the plugin uses. The registry instead lists
  Antigravity as a reader of `~/.agents/skills/` ("only in CLI 1.5.16, App
  2.36.0 or later"), so the Antigravity install note names the install whose
  skills it finds there, and the harness registry page describes the double
  listing.
- Commands: converted into Antigravity skills under the Apothem plugin because
  the CLI routes command-like prompts through skills.
- Hooks: `hooks.json` at `.agents/hooks.json` (workspace), at
  `~/.gemini/config/hooks.json` (global), and at the root of an installed
  plugin. The hooks page states that hooks in
  `~/.gemini/antigravity-cli/settings.json` are not loaded (re-read
  2026-11-28); an archived copy of the page from 2026-10-16 still listed that
  file as a global location. Each top-level key of `hooks.json` is a named hook
  group; the events are `SessionStart`, `PreToolUse`, `PostToolUse`,
  `PreInvocation`, `PostInvocation`, and `Stop`. `PreToolUse` and
  `PostToolUse` wrap handlers in `{ "matcher": "<tool regex>", "hooks": [...] }`;
  the other four take a flat handler array. A command hook reads JSON on stdin
  and must exit 0 with a JSON object on stdout; a non-zero exit is logged and
  ignored. A plugin's command hooks run with the plugin root as their working
  directory and should use relative `./scripts/...` paths.
  Apothem registers no hooks for Antigravity and writes no `hooks.json` at the
  plugin root or in `~/.gemini/config/`: its hook scripts, with a copy of its
  `hooks.json`, ship as support files under the plugin's
  `.apothem/support/hooks/`, where Antigravity does not read them. Building the
  hook translation is adapter work, not a documentation gap.
- Memory: the docs index (`antigravity.google/llms.txt`, re-read 2026-11-28)
  lists no durable-memory page, and `antigravity.google/docs/memory` answered
  404 on 2026-10-03 and again on 2026-11-28, so the registry memory cell stays
  `discovery-pending`.
- Web fetch: the permissions page (re-read 2026-11-28) documents a built-in
  web-page reader: "When the agent fetches web page Markdown for research, it
  checks your `read_url` grants", and `read_url` defaults to Ask. A browser
  subagent, gated by `execute_url`, opens pages (browser page). The
  `capabilities.yml` `web_fetch` cell is therefore `yes`; it was
  `discovery-pending` before this reading.

## Tool Presence Signals

- Executables: `agy`, the CLI, and `antigravity-app`, the desktop app's command on Linux. `apothem install` looks for them on PATH, then for the CLI's Windows folder `%LOCALAPPDATA%\agy\bin`, then for `~/.gemini/antigravity-cli` and `~/.gemini/antigravity`.
- Limit: for the desktop app the page says "Applications" on macOS and names no folder on Windows, and it names none for the IDE. A desktop-only install there that has never run is not detected.
- Evidence: <https://antigravity.google/docs/getting-started.md>, read 2026-12-23.

## Browser and Computer Use

- Capability: `computer_use` = browser **built-in**, desktop **via-mcp**.
  The backing dimension for `rules/tool-use-discipline.md` §4 (the most
  direct tool first; desktop control only where nothing else reaches).
- Browser, built-in: the Antigravity App runs a `browser` subagent in its own context with no separate install; business and enterprise accounts, the CLI and the IDE use a `/browser` command that drives a local Chrome instead.
- Desktop, via MCP: no desktop-control tool is documented; an MCP server in `mcp_config.json` can add one.
- Evidence: <https://antigravity.google/docs/browser> (living docs, no-immutable-source exception), read 2026-12-22.

## Vendor Sources

Retrieved 2026-11-28 unless marked.

- <https://antigravity.google/docs/rules> (rules and context files)
- <https://antigravity.google/docs/skills> (skill locations, including the legacy `~/.gemini/antigravity/skills/`, now listed under the IDE)
- <https://antigravity.google/docs/mcp> (`mcp_config.json`, remote transports, the `<app-data-dir>/mcp/` tool-schema cache, `mcp_oauth_tokens.json`)
- <https://antigravity.google/docs/plugins> (plugins and their folders)
- <https://antigravity.google/docs/build-plugins> (`plugin.json` and its schema, plugin layout, plugin agents, rules and hooks)
- <https://antigravity.google/docs/customization-discovery> (customization folders, discovery manifests)
- <https://antigravity.google/docs/hooks> (`hooks.json`, its events, `<app_data_dir>`)
- <https://antigravity.google/docs/sidecars> (`sidecar_data/`, `sidecars/`, `config.json`)
- <https://antigravity.google/docs/cli/gcli-migration> (CLI migration)
- <https://antigravity.google/docs/cli/troubleshooting> (the CLI self-updater)
- <https://antigravity.google/docs/cli/using> (the CLI's `settings.json` and `keybindings.json`)
- <https://antigravity.google/docs/cli/commands/changelog> (the CLI's `cache/` folder)
- <https://antigravity.google/docs/changelog> (CLI changelog, v1.0.2, v1.2.11, and v1.5.16 for `~/.agents/skills/`)
- <https://antigravity.google/docs/permissions> (`read_url` and the web-page reader)
- <https://antigravity.google/docs/browser> (the browser subagent)
- <https://antigravity.google/docs/commands/learn> (`/learn`)
- <https://developers.googleblog.com/en/an-important-update-transitioning-gemini-cli-to-antigravity-cli/> (Gemini CLI transition post, dated 2026-05-19)
- <https://antigravity.google/llms.txt> (docs index)
- <https://github.com/google-antigravity/antigravity-cli/issues/123> (plugin installation default; the CLI's and the App's and IDE's install paths on 2026-05-22)
- <https://github.com/google-antigravity/antigravity-cli/issues/1067> (CLI 1.2.7 installs to `~/.gemini/config/plugins/`)
- <https://github.com/google-antigravity/antigravity-cli/issues/1165> (plugin staged in the earlier folder is not loaded)
- <https://github.com/google-antigravity/antigravity-cli/issues/1127> (`/mcp` header on CLI 1.2.13)
- <https://github.com/google-antigravity/antigravity-cli/issues/233> (`/mcp` header on 2026-05-29)
- <https://github.com/google-antigravity/antigravity-cli/issues/1155> (oldest CLI version in the sampled issues)

## Discovery Targets

- Discovery target: mcp_servers by 2027-02-15 — re-review whether Apothem should render the profile's MCP inventory into `~/.gemini/config/mcp_config.json` or keep naming it as operator-owned. Decided 2026-11-28: not now. Apothem does not manage MCP servers; users keep their own MCP configuration, and the adapter authors no entries. The date is the re-review, staggered across the pins so they do not all fall due together.
- Agent memory (re-checked 2026-11-28 against the docs index
  <https://antigravity.google/llms.txt> and the `/learn` page
  <https://antigravity.google/docs/commands/learn>): the docs name no memory
  store. The page says agents do not remember conversations; `/learn` reviews
  the session, writes a `learning_proposal.md` artifact, and after the user
  approves it saves each lesson as a rule (`GEMINI.md` or `AGENTS.md`, in the
  workspace, `.agents/` or `~/.gemini/` and `~/.gemini/config/`, or a
  `rules/<name>.md` file) or a skill (`.agents/skills/` or
  `~/.gemini/config/skills/`). TODO(clarify): whether a user-approved `/learn`
  write into those files counts as the `agent_memory` surface (`native`
  through the `~/.gemini/GEMINI.md` anchor this adapter writes) or the cell is
  `unsupported`. The cell stays `discovery-pending` until that is decided.
- Discovery target: agent_memory by 2027-03-31 — decide the `agent_memory`
  cell from the `/learn` reading above.

## Long Context and Compaction

- Status: profile-managed, as [the harness contract](../README.md#what-every-pin-shares) describes.
- Vendor compaction: automatic as a conversation nears the model's context limit, and on request with `/compact`. Evidence: <https://antigravity.google/docs/commands/compact>, read 2026-12-25.
- Model, effort and planning controls: in `src/apothem/lib/harness_model_controls.py`. Evidence: <https://antigravity.google/docs/models>, <https://antigravity.google/docs/subagents>, <https://antigravity.google/docs/commands/effort> and <https://antigravity.google/docs/commands>, read 2026-12-26.

## Large-Codebase Practice Projection

- Layered context, LSP navigation and hook learning: the [shared state](../README.md#what-every-pin-shares).

## Plugin-alone Persistence

Antigravity has a plugin directory convention
(`~/.gemini/config/plugins/apothem/`), but that tree is
**engine-materialized**, not a standalone-installable bundle: the `plugin.json`
and every cohort beneath it are written by `apothem install`, not shipped as a
pre-built plugin an operator installs by itself. There is no Apothem-distributed
plugin-alone install path for this harness; everything requires the full
`apothem install --harness antigravity` engine run.

| Artifact class | Persists standalone? | Mechanism / limit |
|---|---|---|
| Context anchor (rules-as-text) | No — requires `apothem install` | `~/.gemini/GEMINI.md` is engine-written; no pre-built bundle carries it. |
| Commands / Skills / Agents / Rules | No — requires `apothem install` | The plugin tree (`plugins/apothem/{skills,agents,rules}/`) is engine-materialized; nothing exists before the install run. |
| Hooks | No — tracked-gap | Antigravity documents a JSON lifecycle-hook surface, but the adapter owns no verified schema-translation layer yet, so it registers no hooks even via the engine. |
| MCP / Settings | No — operator-owned | `mcpServers` lives in operator-owned `mcp_config.json`; the adapter authors no entries. |

Platform note: a plugin directory exists, but as an engine-write target, not a
distributable plugin-alone bundle. Antigravity documents installable plugins and
manual placement in `~/.gemini/config/plugins/<name>/`
(`antigravity.google/docs/plugins`); building a standalone Apothem plugin
package is a separate packaging decision. The CLI install is the sole
persistence path today.
