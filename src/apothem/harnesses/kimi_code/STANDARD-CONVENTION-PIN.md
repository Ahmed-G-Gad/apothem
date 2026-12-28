# Kimi Code Standard Convention Pin

## Snapshot

- Snapshot date: 2026-12-27
- Snapshot note (release check, 2026-12-27): `latest` on npm is 2.11.1
  (2026-12-27), after 2.11.0 (2026-12-23). The changelog and the
  `moonshotai.github.io` pages were read again, and 2.11.1 was run on a
  generated project with the model address set to a local recorder, so no model
  was called: `kimi doctor` passed, the `AGENTS.md` block, all 53 skills and all
  twelve agents loaded with no warning, and each agent was offered exactly its
  granted tools (except `WebSearch`, which needs a sign-in). The source was not
  read again. What the pages say now: an agent body replaces `${base_prompt}`
  only; the tools reference lists 21 tools, without `WaitFor`, and keeps
  `ReadMediaFile` for sessions from before `Read` took over media; the hooks
  page lists 21 events; two official plugins add browser and desktop control.
- Snapshot note (release check, 2026-12-22): `latest` on npm is 2.10.2
  (2026-12-21), after 2.9.0, 2.9.1, 2.10.0 and 2.10.1. The changelog, the
  `moonshotai.github.io` pages and the source at the
  `@moonshot-ai/kimi-code@2.10.2` tag (`817e5b32b960`) were read and compared
  with the 2.8.1 tag. Every surface the adapter writes is unchanged: the
  `AGENTS.md` names and order, the skill and agent folders, the `SKILL.md`
  parser, the agent-file loader, discovery and roots, the seven agent keys, the
  six skill keys and the `Agent` tool's delegation rule. New, none of it needing
  an adapter change: MCP tools load on demand by default (2.9.0); `[[hooks]]`
  edits apply without a reload (2.10.0); a skill can be turned off with
  `[[skills.config]]` and MCP configuration edits apply on their own (2.10.1);
  organization-managed plugin agents outrank every other scope; and the source
  folders `workspace/` are now named `project/`. Previous 2026-11-28.
- Snapshot note (full re-read, 2026-11-28): every vendor page cited under
  Vendor Sources was read again on 2026-11-28 (the `moonshotai.github.io`
  pages as raw Markdown, the `www.kimi.com` English and Chinese mirrors as
  HTML, all answering 200 at the cited URL with no redirect), together with the
  changelog, the npm registry and the source at the
  `@moonshot-ai/kimi-code@2.8.1` tag (`62402f173c5a`, committed 2026-11-26),
  compared with the 2.5.2 tag. `latest` on npm is 2.8.1 (2026-11-26), after
  2.5.3, 2.6.0 to 2.6.3, 2.7.0 to 2.7.3 and 2.8.0; a 2.9.0 canary line is
  published but not tagged `latest`. Every surface the adapter writes is
  unchanged: the `AGENTS.md` file names and order (`agent/profile/context.ts`
  is identical to 2.5.2), the project skill and agent folders, the `SKILL.md`
  parser (identical), the agent-file loader, discovery and roots (identical),
  the seven agent frontmatter keys, the built-in tool names and the `Agent`
  tool's delegation rule. What changed, none of it needing an adapter change:
  the skills page now documents a flat `<name>.md` skill form at the top of a
  skills folder (Apothem writes only `<name>/SKILL.md` folders, and the
  manifest excludes `README.md` and `AGENTS.md`, so no loose `.md` lands
  there); since 2.6.0 a workspace with several source directories keeps
  same-name skills from different directories as separate variants instead of
  dropping all but one (see Open Questions); `AGENTS.md` and project agents are
  now read from the workspace's primary directory rather than the session's
  working folder (the same folder for a plain terminal session); 2.6.0 applies
  `[[permission.rules]]` from `config.toml` and a trusted
  `.kimi-code/local.toml` when a session starts and makes `primary` an
  ordinary `[secondary_model]` alias; the hooks page now states that hook rules
  live only in the user `config.toml` and in local plugins, with no
  project-level hook file. Previous 2026-11-07.
- Snapshot note (2.5.x check): `@moonshot-ai/kimi-code@2.5.2` (2026-11-06,
  tag commit `1c142a007c10`) is the latest release, after 2.5.0 (2026-11-04)
  and 2.5.1 (2026-11-05). Their release notes and the source at the 2.5.2 tag
  were read on 2026-11-07. Nothing the adapter relies on changed: the
  `SKILL.md` parser, the first-name-wins skill discovery, the agent-file
  loaders and the `Agent` tool description are identical to 2.4.1, and the
  `AGENTS.md` and skill root orders are unchanged apart from moved lines.
  2.5.0 merges project skills from a primary directory and remembered
  additional directories, with the primary winning name conflicts (see the
  skills item under Open Questions). 2.5.0 also drops the implicit `primary`
  model choice and ignores `[secondary_model] force` with a warning; the
  adapter's agent files set no model. Previous 2026-11-03.
- Snapshot note (release check, 2026-11-03): `@moonshot-ai/kimi-code@2.4.1` (2026-10-30)
  is the latest release, after 2.4.0 (2026-10-28). Their release notes and the
  source at the 2.4.1 tag were read on 2026-11-03. The `AGENTS.md`, skills and
  agent loaders are identical to 2.3.3, and neither release changes a file,
  folder or setting the adapter relies on. 2.4.1 returns at most 100,000
  characters or about 25,000 estimated tokens from one `Read`, whichever comes
  first, where it used to allow up to 500,000 characters (`[read] max_chars`).
  The largest file Apothem installs, `skills/plan-suite/master-template.md`,
  has about 71,000 characters, about 19,400 estimated tokens as `Read` shows it
  with line numbers, so every installed file fits in one call. The
  `moonshotai.github.io` docs build from the main branch: they already describe
  later changes, such as a `[secondary_model]` without `force`, and still show
  the `Read` limit from before 2.4.1, which changed only on the release branch.
  Where they differ, the facts below follow 2.4.1. Previous 2026-10-27.
- Snapshot note (agents): the adapter now installs Apothem's agents as Kimi Code
  sub-agents in `<project>/.kimi-code/agents/`. The agents page, the tools
  reference, the configuration-files page and the changelog were read on
  2026-10-27; the other pages keep their 2026-10-24 and 2026-10-03 retrieval
  dates. Previous 2026-10-24.
- vendor-doc-url: <https://moonshotai.github.io/kimi-code/en/>
- snapshot-date: 2026-12-22
- Canonical docs host: `moonshotai.github.io/kimi-code/en/` (Kimi Code CLI,
  Moonshot). The earlier `moonshotai.github.io/kimi-cli` host documented the
  predecessor CLI and is no longer the authority for this adapter. The
  2026-10-24 refresh read the skills, agents, hooks and config-files pages at
  `www.kimi.com/code/docs/en/kimi-code-cli/` (see Vendor Sources); the refresh
  did not establish whether that host replaces the one above. On 2026-11-28
  both hosts served the same content for the skills, agents, hooks and
  config-files pages, so the two are mirrors (the `www.kimi.com` pages were not
  compared again on 2026-12-22).
- canonical-filename: `AGENTS.md`
- canonical-schema: free-form Markdown agent instructions (the AGENTS.md
  convention); no frontmatter.
- Adapter source: `src/apothem/harnesses/kimi_code/`
- Evidence level: vendor-doc pinned (living docs; no-immutable-source
  exception). The vendor also publishes a changelog with versioned releases
  (latest `@moonshot-ai/kimi-code@2.11.1`, 2026-12-27) and an MIT-licensed
  repository, `MoonshotAI/kimi-code`, whose agent loader was read at commit
  `e2ad1dcf21` (2026-10-27), re-read on 2026-11-03 at the
  `@moonshot-ai/kimi-code@2.4.1` tag (`2c73f3f50af4`, committed 2026-10-30;
  the loader files are identical) and checked again on 2026-11-07 at the 2.5.2
  tag (`1c142a007c10`), on 2026-11-28 at the 2.8.1 tag (`62402f173c5a`) and on
  2026-12-22 at the 2.10.2 tag (`817e5b32b960`) for the facts marked "source" below. Line numbers cite the 2.4.1 tag unless
  marked. No
  vendor-native UI claim is made here.

## Official Surface Refresh

- Re-pinned 2026-10-27 for the native agents surface. Read that day on the
  vendor's English pages (the agents page and the tools reference as raw
  Markdown) and, for the facts marked "source", in the agent loader of the open
  repository at commit `e2ad1dcf21`:
  - Agents, locations: project level `.kimi-code/agents/` and `.agents/agents/`
    (the project root is the nearest ancestor containing `.git`); user level
    `$KIMI_CODE_HOME/agents/` (default `~/.kimi-code/agents/`) and
    `~/.agents/agents/`, which stays under the real OS home; also the
    `extra_agent_dirs` array in `config.toml` and the `agents` field of an
    enabled plugin manifest. Each directory is scanned recursively for `.md`
    files; dot-prefixed entries and `node_modules` are skipped and the walk
    stops at depth 8 (source). Priority: explicit `--agent-file`, project,
    extra, user, plugin, built-in; an agent an administrator delivers through an
    organization-managed plugin outranks all of them, `--agent-file` included
    (agents page, read 2026-12-22). Inside the project level `.kimi-code/agents/`
    is scanned before `.agents/agents/` and the first name wins, so the
    Kimi-specific folder beats the shared one on a name clash (source; the docs
    do not say). The docs name no `.claude` agents folder, so Kimi Code does not
    read Claude Code agents; its `/import-from-cc-codex` command imports
    instructions, skills and MCP settings, not agents.
  - Agents, file: Markdown with a frontmatter block, and the body is the system
    prompt. The loader reads seven keys: `name` (optional; kebab-case, matching
    `^[a-z0-9]+(?:-[a-z0-9]+)*$` or the file is skipped with a warning; the file
    name when absent), `description` (required, non-empty), `whenToUse`,
    `override`, `tools`, `disallowedTools` and `subagents`. Any other key is
    ignored. An empty body, or no frontmatter mapping, skips the file with a
    warning and leaves the other files alone (source).
  - Agents, tools: `tools` and `disallowedTools` take a YAML list or a
    comma-separated string. An omitted `tools`, or a lone `*`, allows every
    tool; `tools: []` allows none; `disallowedTools` applies after `tools`.
    Names match exactly and case-sensitively, `mcp__<server>__*` entries match
    MCP tools as globs, and a name no tool has only produces a warning. The
    tools reference (read 2026-12-27) lists: `Read`, `Write`, `Edit`, `Grep`,
    `Glob`, `Bash`, `WebSearch`, `FetchURL`, `ExitPlanMode`, `TodoList`, `Agent`,
    `AgentSwarm`, `AskUserQuestion`, `NotifyUser`, `Skill`, `TaskList`,
    `TaskOutput`, `TaskStop`, `CronCreate`, `CronList` and `CronDelete`. A session
    from before `Read` took over media keeps `ReadMediaFile`. There is no `WebFetch`, `TodoWrite`, `MultiEdit`,
    `NotebookEdit`, `PowerShell`, `Monitor`, `TaskCreate` or `TaskUpdate`.
  - Agents, model: there is no per-agent model key, and the page says Claude
    Code's `model` key is ignored. A sub-agent inherits the main agent's model or
    uses the global `[secondary_model]` in `config.toml` (configuration page,
    re-read 2026-11-28): a lone `default_model` pins every sub-agent to that
    model, and a pool of two or more entries lets the main agent pick one per
    spawn through the `model` parameter of `Agent` and `AgentSwarm`. The main
    agent's own model is not an implicit choice; since 2.6.0 it must be listed
    in the pool, where `primary` is now an ordinary alias.
  - Agents, `override`: a directory-discovered file replaces a built-in agent of
    the same name (`agent`, `coder`, `explore`, `plan`) only when it sets
    `override: true`, and the page warns that a project file named `agent.md`
    with `override: true` replaces the default main agent's whole system prompt.
    Apothem never writes `override`.
  - Agents, body: only `${base_prompt}` is replaced, with the default system
    prompt. Every other `${...}` stays as written, and a bare `$` is never
    special (agents page, read 2026-12-27). No Apothem agent body holds `${`, and
    `tests/unit/test_kimi_devin_agents.py` pins that.
  - Agents, delegation: a custom agent's default list of agents it can dispatch
    is the built-ins (`coder`, `explore`, `plan`) unless its `subagents` key says
    otherwise, so Apothem's agents do not dispatch each other; the main agent's
    list includes every discovered custom agent. The page advises an agent meant
    for delegation to state in its body that its last message is the complete,
    self-contained result for the caller.
  - Changelog 2.3.2 (2026-10-25): the main agent now handles tasks directly by
    default instead of launching sub-agents on its own; delegation is requested
    in a message, in `AGENTS.md`, in a skill or by an enabled multi-agent mode.
    The agents page still says the main agent schedules sub-agents automatically.
  - Agents, reload: the project agent roots are watched and reloaded in a running
    session, with a 200 ms debounce (source; the docs state only that
    `config.toml`, `AGENTS.md`, skills and MCP configuration reload).
- Re-pinned 2026-10-24 for the native skills surface. Read that day on the
  vendor's English and Chinese pages (one vendor, one upstream):
  - Skills, project level: `.kimi-code/skills/` and `.agents/skills/`. The
    project root is the nearest directory containing `.git`, searching upward
    from the working directory, so `--project` must name the repository root
    for Kimi Code to find `<project>/.kimi-code/skills/`.
  - Skills, user level: `$KIMI_CODE_HOME/skills/` (default
    `~/.kimi-code/skills/`) and `~/.agents/skills/`. The Kimi-specific user
    directory moves with `KIMI_CODE_HOME`; `~/.agents/skills/` stays under the
    real OS home. A skill is a subdirectory of a skills directory whose main
    file is named `SKILL.md`.
  - Skills, priority (English page): the page scans four tiers and says "more
    specific scopes take higher priority": Project > User > Extra > Built-in.
    Extra directories come from `extra_skill_dirs` in `config.toml`. The page
    does not rank `.kimi-code/skills/` against `.agents/skills/` inside the
    project tier.
  - Skills, `SKILL.md` frontmatter (English page): `name` and `description`
    (both required in directory form; omitting either one makes parsing fail),
    `type` (`prompt` by default, `inline`, or `flow`; other values are
    skipped), `whenToUse` (also `when-to-use` and `when_to_use`),
    `disableModelInvocation` (also `disable-model-invocation` and
    `disable_model_invocation`), and `arguments`. The page states no rule for a
    key outside that list.
  - Agents, project level: `.kimi-code/agents/` and `.agents/agents/`; user
    level: `$KIMI_CODE_HOME/agents/` and `~/.agents/agents/`. Each directory is
    scanned recursively for `.md` files, and an agent file is "plain Markdown
    with a frontmatter block". Priority: explicit `--agent-file`, then project,
    extra, user, plugin, built-in (organization-managed plugin agents rank above
    all of these, read 2026-12-22).
  - Agents, frontmatter (English page): `name` (optional, kebab-case, defaults
    to the file name), `description` (required), `whenToUse`, `override`,
    `tools`, `disallowedTools` and `subagents`. `tools` and `disallowedTools`
    take a YAML list or a comma-separated string; built-in and user tool names
    match exactly and case-sensitively, MCP tools match as `mcp__<server>__*`
    globs, and a name no tool has is reported with a warning. Unknown fields
    are ignored, including those of other agent tools such as Claude Code's
    `model`, and the comma-separated `tools` form keeps Claude Code-style agent
    files loadable.
  - Hooks: all rules are `[[hooks]]` entries in `~/.kimi-code/config.toml`
    (`$KIMI_CODE_HOME/config.toml` when that variable is set). An entry takes
    exactly four fields: `event` (required), `matcher` (optional regular
    expression), `command` (required), `timeout` (optional, seconds, 1 to 600,
    default 30). An extra field makes the config file fail to load.
  - Facts below that this refresh did not re-read keep their 2026-10-03
    retrieval date under Vendor Sources.
- Re-pinned 2026-10-03 to the Kimi Code docs at
  `moonshotai.github.io/kimi-code/en/`. This resolves the earlier open question
  about the `.kimi-code/` paths: the current docs place every Kimi Code surface
  under `.kimi-code/` (project) and `~/.kimi-code/` (user, relocatable with
  `KIMI_CODE_HOME`).
- Instructions: project instructions live in `AGENTS.md` or
  `.kimi-code/AGENTS.md` under the project tree; Kimi-specific global
  instructions live in `~/.kimi-code/AGENTS.md`, and cross-tool global
  instructions in `~/.agents/AGENTS.md`. The docs do not say which of the two
  project files wins when both exist. In the source neither replaces the
  other: at the 2.4.1 tag, `packages/agent-core-v2/src/agent/profile/context.ts`
  (lines 183-206) joins `$KIMI_CODE_HOME/AGENTS.md`, the first non-empty
  `~/.agents/AGENTS.md` or `agents.md`, and then, in each folder from the
  nearest `.git` ancestor down to the working folder, `.kimi-code/AGENTS.md`
  followed by the first of `AGENTS.md` or `agents.md` that has content; empty
  files are skipped (line 315). Without a `.git` ancestor only the working
  folder is read, and a combined size over 32 KiB adds a warning, not a cut
  (lines 197 and 209-215). The order is the same at the 2.10.2 tag; since
  2.6.x the "working folder" passed to it is the workspace's primary directory
  (`project/projectInstructions/projectInstructionsService.ts:107-113`
  at 2.10.2), which for a plain terminal session is the folder Kimi Code was
  started in. The pages read 2026-12-22 still name the same four files and
  still do not rank the two project files. The adapter keeps
  writing the project-root `AGENTS.md` managed block (operator prose outside
  the sentinels is preserved).
- Configuration: `~/.kimi-code/config.toml` (runtime settings) and
  `~/.kimi-code/tui.toml` (terminal UI), both moving with `KIMI_CODE_HOME`,
  plus the project-local `<project>/.kimi-code/local.toml` (project permission
  rules, read only in a trusted workspace, and a legacy `additional_dir` list).
  Operator-owned; the adapter writes none of them (configuration page, re-read
  2026-11-28).
- MCP: `mcp.json` at two levels, `~/.kimi-code/mcp.json` (user) and
  `.kimi-code/mcp.json` (project, overrides same-named user entries; stdio
  entries prompt through workspace trust; a headless run leaves them disabled
  unless the workspace is trusted or `KIMI_CODE_TRUST_WORKSPACE=1`). The project
  file is read at the repository root, also when a session starts in a
  subfolder. A project entry with no connection fields may set only `enabled`,
  `deferred`, `enabledTools` or `disabledTools` and keeps the rest of the
  same-named user entry. Edits apply to open sessions on their own while file
  watching is on (2.10.1), and MCP tools load on demand by default (2.9.0,
  `default_deferred`). Operator-owned; the adapter names the project file and
  authors no entries (MCP page, re-read 2026-12-22).
- Skills: `~/.kimi-code/skills/`, `~/.agents/skills/`, `.kimi-code/skills/`,
  and `.agents/skills/` (`SKILL.md` folders). The adapter writes Apothem's
  skills, and its commands wrapped as skills, to `<project>/.kimi-code/skills/`
  (native). It never writes `.agents/skills/`: that folder is shared with other
  tools, so a write there would reach them too. Operator-authored skills with
  other names beside Apothem's in `.kimi-code/skills/` are kept on install,
  update and uninstall. A skill whose name matches an Apothem skill is
  replaced: install and update overwrite its directory (a file of the operator
  skill that Apothem's skill lacks is gone) and uninstall removes it, each after
  a timestamped copy under `~/.apothem/backups/`. The install prints no
  collision notice, and `tests/unit/test_kimi_code_native_skills.py` pins this
  behavior. The skills page, re-read 2026-11-28, also documents a flat form: a
  `<name>.md` file at the top of a skills folder registers as a skill (a
  `<name>/SKILL.md` folder wins over it). The adapter writes only folders, and
  the manifest's `exclude` list keeps `README.md` and `AGENTS.md` out, so it
  puts no loose `.md` file there. From 2.10.1 an operator can turn a skill off,
  Apothem's included, with a `[[skills.config]]` entry in `config.toml` that
  names it by `name` or by absolute `path` and sets `enabled = false`; the file
  stays in place. A source directory inside a Git repository resolves to that
  repository's root, so a subfolder's own `.kimi-code/skills/` or
  `.agents/skills/` is not read (skills page, read 2026-12-22).
- Agents: `~/.kimi-code/agents/`, `.kimi-code/agents/`, `~/.agents/agents/` and
  `.agents/agents/`. The adapter writes one `<name>.md` per Apothem agent (all
  twelve) into `<project>/.kimi-code/agents/`, with `name`, `description` and,
  where the source restricts tools, `tools` and `disallowedTools` as YAML lists
  of Kimi tool names. `WebFetch` becomes `FetchURL` and `TodoWrite` becomes
  `TodoList`; a name Kimi Code has no tool for (`MultiEdit`, `NotebookEdit`,
  `PowerShell`, `Monitor`, `Artifact`, `TaskCreate`, `TaskUpdate`, an `mcp__`
  entry) is left out, and a grant that loses every name is written as
  `tools: []` because an omitted `tools` would allow every tool. A source tool
  pattern such as `Bash(git status)` has no Kimi form: in a grant it is left out
  and in a denial it denies the whole tool. The adapter never writes `model`
  (Kimi Code has no such key), `override`, `subagents` or `whenToUse`, nor
  Apothem's `maxTurns`, `version`, `updated` and `portability`. It never writes
  `.agents/agents/` (shared with Devin, whose tool names are lowercase, so one
  file could not serve both readers), `~/.kimi-code/agents/` or
  `~/.agents/agents/`. A same-named file you wrote in `.kimi-code/agents/` is
  backed up before it is replaced. A project-level file there ranks above a
  same-name definition at the extra, user and plugin levels (only an
  explicit `--agent-file` and an organization-managed plugin agent outrank it),
  so an Apothem agent would shadow a user-level definition of the same name;
  the names are the agents' own (`quality-gate`, `security-scanner` and so on). The agent bodies copy
  the source text, so the three web agents still name `WebFetch` in prose where
  Kimi Code's tool is `FetchURL`.
- Hooks: `[[hooks]]` in the user-scope `~/.kimi-code/config.toml`, still
  limited to `event`, `matcher`, `command` and `timeout` (hooks page, re-read
  2026-12-27, 21 events). Hook rules live only in the user `config.toml` and in
  local plugins, with no project-level hook file; administrators can also set
  `[[hooks]]` through organization-managed policy
  (<https://moonshotai.github.io/kimi-code/en/configuration/managed-policy.md>,
  read 2026-12-22). From 2.10.0 an edit to
  `[[hooks]]` applies to running sessions without a reload while file watching
  is on. A hook's JSON output may carry `permissionDecision` with
  `permissionDecisionReason`, `additionalContext` (SessionStart and
  UserPromptSubmit), `updatedInput` (PreToolUse, replaces the whole input) and
  `updatedToolOutput` (PostToolUse).
  The adapter writes no hooks (see Open Questions). Apothem's hook helpers land in the
  support tree.
- Tool permissions: `default_permission_mode` (`manual`, `yolo`, `auto`) and
  `[[permission.rules]]` entries in `config.toml`. Apothem does not yet project
  its universal-deny floor into them (see Discovery Targets).
- Support tree: the cohorts Apothem does not install natively (rules,
  templates, hooks) land under the Apothem-owned
  `<project>/.kimi-code/.apothem/support/` subtree and are referenced from the
  `AGENTS.md` anchor. They are never written into `.agents/` or other
  vendor-read directories.
- Migration: an install from before 2026-10-24 held skills at
  `<project>/.kimi-code/.apothem/support/skills/`, and every release from v1.0.1
  to v1.4.0 held the agents at `<project>/.kimi-code/.apothem/support/agents/`.
  Both paths are in the manifest's `stale-sweep` list: an update removes them
  (after a backup) and writes the native directories, and an uninstall removes
  them too, so each skill and each agent is present once and no orphan copy of
  the agents stays in the support tree.
- Web fetch (`web_fetch` = **yes**): Kimi Code ships built-in `FetchURL`
  (returns a page's body text) and `WebSearch` tools, both auto-allowed, backed
  by the `moonshot_fetch` and `moonshot_search` services in `config.toml`
  (tools reference and configuration page, re-read 2026-12-27; the tool list
  has 21 names).
- Model family: vendor-pinned and selected through the operator's own Kimi Code
  configuration; the adapter authors no model id.

## Tool Presence Signals

- Executable: the npm package `@moonshot-ai/kimi-code` installs the command `kimi` (registry `bin` map; 2.11.1 read 2026-12-27). `apothem install` looks for `kimi` on PATH before the `$KIMI_CODE_HOME` folder. The command reference documents the same name; the vendor's older Python CLI used it too, so a match alone does not prove Kimi Code.
- Evidence: <https://registry.npmjs.org/@moonshot-ai%2fkimi-code/latest> and <https://moonshotai.github.io/kimi-code/en/reference/kimi-command.md>, read 2026-12-27.

## Browser and Computer Use

- Capability: `computer_use` = browser **vendor-mcp**, desktop **vendor-mcp**.
  The backing dimension for `rules/tool-use-discipline.md` §4 (the most
  direct tool first; desktop control only where nothing else reaches).
- Browser and desktop, from the vendor's plugins: Kimi Browser Extension and Kimi Computer Use (macOS and Windows), both installed from the Official tab of `/plugins`. The browser plugin also needs its browser extension; the Windows desktop plugin has its own install command. The built-in tools hold no browser or desktop tool.
- Evidence: <https://moonshotai.github.io/kimi-code/en/customization/plugins.md> and <https://moonshotai.github.io/kimi-code/en/reference/tools.md> (living docs, no-immutable-source exception), read 2026-12-27.

## Vendor Sources

Retrieved 2026-12-27, except the source at its tags and the `www.kimi.com` mirrors, which were last read on
2026-11-28 and only checked for a 200 answer since.

- <https://moonshotai.github.io/kimi-code/en/> (docs home)
- <https://moonshotai.github.io/kimi-code/en/release-notes/changelog.md>
  (releases 2.5.3 to 2.11.1)
- <https://registry.npmjs.org/@moonshot-ai%2fkimi-code> (`latest` is 2.11.1,
  published 2026-12-27)
- <https://moonshotai.github.io/kimi-code/en/customization/agents.md> (agent
  locations, file format, keys, tool matching, `override`, delegation,
  priority, organization-managed agents, instruction files; still says sub-agents are scheduled
  automatically)
- <https://moonshotai.github.io/kimi-code/en/customization/skills.md> (skill
  folders, tiers, frontmatter keys, the flat form, same-name variants across
  workspace directories, turning a skill off)
- <https://moonshotai.github.io/kimi-code/en/customization/hooks.md>
  (`[[hooks]]` location, four-field schema, events, structured output, reload)
- <https://moonshotai.github.io/kimi-code/en/customization/mcp.md>
  (`mcp.json` levels, partial overrides, workspace trust, loading on demand)
- <https://moonshotai.github.io/kimi-code/en/customization/plugins.md>
  (`/plugins install`, the manifest `agents` and `hooks` fields)
- <https://moonshotai.github.io/kimi-code/en/configuration/config-files.md>
  (`config.toml`, `tui.toml`, `local.toml`, `extra_agent_dirs`,
  `extra_skill_dirs`, `[secondary_model]`, `[[skills.config]]`, `[watch]`,
  `[[permission.rules]]`, `services`)
- <https://moonshotai.github.io/kimi-code/en/reference/tools.md> (the
  built-in tool names, including `FetchURL`, `WebSearch` and `TodoList`)
- <https://www.kimi.com/code/docs/en/kimi-code-cli/customization/skills.html>,
  <https://www.kimi.com/code/docs/en/kimi-code-cli/customization/agents.html>,
  <https://www.kimi.com/code/docs/en/kimi-code-cli/customization/hooks.html>
  and <https://www.kimi.com/code/docs/en/kimi-code-cli/configuration/config-files>
  (the English mirror, same content)
- <https://www.kimi.com/code/docs/kimi-code-cli/customization/skills.html>,
  <https://www.kimi.com/code/docs/kimi-code-cli/customization/agents> and
  <https://www.kimi.com/code/docs/kimi-code-cli/customization/hooks.html>
  (the Chinese editions, same folders and hook limits)
- The `MoonshotAI/kimi-code` repository at the `@moonshot-ai/kimi-code@2.10.2`
  tag (`817e5b32b960`), compared with the 2.8.1 tag: the agent-file loader,
  discovery and roots, the `SKILL.md` parser and the `Agent` tool description
  (identical), the `AGENTS.md` loader (same order), the project agent and
  instruction loaders (moved from `workspace/` to `project/`), the watch switch
  and the `/reload` path

Retrieved 2026-11-28.

- The `MoonshotAI/kimi-code` repository at the `@moonshot-ai/kimi-code@2.8.1`
  tag (`62402f173c5a`), compared with the 2.5.2 tag: `agent/profile/context.ts`
  and `features/skill/catalog/parser.ts` (identical), the agent-file loader,
  discovery and roots (identical), `features/skill/catalog/skillRoots.ts`,
  `fileSkillDiscovery.ts` and `registry.ts` (same-name variants), the
  workspace agent and instruction loaders (primary directory), and the
  `Agent` tool description (same delegation rule)

Retrieved 2026-11-07.

- <https://moonshotai.github.io/kimi-code/en/release-notes/changelog.md>
  (releases 2.5.0, 2.5.1 and 2.5.2)
- <https://registry.npmjs.org/@moonshot-ai%2fkimi-code> (`latest` is 2.5.2;
  the publish dates of 2.5.0, 2.5.1 and 2.5.2)
- The `MoonshotAI/kimi-code` repository at the `@moonshot-ai/kimi-code@2.5.2`
  tag (`1c142a007c10`): the skill roots, `rootFileSkillSource.ts`, the
  `AGENTS.md` loader, the agent loaders and the `Agent` tool description,
  compared with the 2.4.1 tag

Retrieved 2026-11-03.

- <https://moonshotai.github.io/kimi-code/en/release-notes/changelog.md>
  (releases 2.4.0 and 2.4.1; first read 2026-10-27 for release 2.3.3 and the
  2.3.2 delegation default)
- <https://registry.npmjs.org/@moonshot-ai%2fkimi-code> (the `latest` tag and
  the publish dates of 2.3.3, 2.4.0 and 2.4.1)
- <https://moonshotai.github.io/kimi-code/en/customization/agents.md> (re-read:
  unchanged since the 2026-10-27 read; still says sub-agents are scheduled
  automatically)
- The `MoonshotAI/kimi-code` repository at the `@moonshot-ai/kimi-code@2.4.1`
  tag (`2c73f3f50af4`): `packages/agent-core-v2/src/agent/profile/context.ts`
  for the `AGENTS.md` order, and the agent and skill loaders, compared with the
  2.3.3 tag (`ec495f0cb00f`)

Retrieved 2026-10-27.

- <https://moonshotai.github.io/kimi-code/en/customization/agents.md> (agent
  locations, file format, keys, tool matching, `override`, delegation, priority)
- <https://moonshotai.github.io/kimi-code/en/reference/tools.md> (the built-in
  tool names, including `FetchURL` and `TodoList`)
- <https://moonshotai.github.io/kimi-code/en/configuration/config-files.md>
  (`extra_agent_dirs`, `[secondary_model]`, the `[watch]` switch)
- The agent loader in the `MoonshotAI/kimi-code` repository at commit
  `e2ad1dcf21` (`agentFile.ts`, `agentFileDiscovery.ts`, `agentRoots.ts`), read
  for the name pattern, the empty-body rule, the scan depth and the first-name-
  wins order. These are implementation facts, not documented guarantees.

Retrieved 2026-10-24.

- <https://www.kimi.com/code/docs/en/kimi-code-cli/customization/skills.html>
  (skill directories, project and user level, `KIMI_CODE_HOME`)
- <https://www.kimi.com/code/docs/kimi-code-cli/customization/skills.html>
  (the same page, Chinese edition)
- <https://www.kimi.com/code/docs/en/kimi-code-cli/customization/agents.html>
  (agent file locations and format, priority order)
- <https://www.kimi.com/code/docs/kimi-code-cli/customization/agents>
  (the same page, Chinese edition)
- <https://www.kimi.com/code/docs/en/kimi-code-cli/customization/hooks.html>
  (`[[hooks]]` location and four-field schema)
- <https://www.kimi.com/code/docs/kimi-code-cli/customization/hooks.html>
  (the same page, Chinese edition)
- <https://www.kimi.com/code/docs/en/kimi-code-cli/configuration/config-files>
  (`config.toml` location, `hooks` as an `array<table>`)

Retrieved 2026-10-03.

- <https://moonshotai.github.io/kimi-code/en/> (docs home)
- <https://moonshotai.github.io/kimi-code/en/customization/agents> (instruction
  files, agent files, `SYSTEM.md`)
- <https://moonshotai.github.io/kimi-code/en/configuration/config-files>
  (`config.toml`, permissions, services)
- <https://moonshotai.github.io/kimi-code/en/customization/mcp> (`mcp.json`)
- <https://moonshotai.github.io/kimi-code/en/customization/skills> (skill
  directories)
- <https://moonshotai.github.io/kimi-code/en/reference/tools> (`FetchURL`,
  `WebSearch`)

## Open Questions

Each item below is a decision the vendor docs read on 2026-10-24 did not settle.
No Apothem behavior was changed on the strength of a guess; the item names what
stays as it is. The source notes added on 2026-11-03 say what the code at the
2.4.1 tag does (the same at 2.3.3, where the `Agent` tool description is
worded differently but states the same rule); paths are under
`packages/agent-core-v2/src/` unless given in full. The docs still do not
state these points, except that the agents page says the opposite on
delegation.

- TODO(clarify): how Kimi Code treats a `SKILL.md` frontmatter key outside the
  list the skills page documents (`name`, `description`, `type`, `whenToUse`,
  `disableModelInvocation`, `arguments`). The page states no rule for an unknown
  key. Apothem ships the source frontmatter unchanged, with no Kimi-specific
  translation. Every shipped skill and command-as-skill carries `name`,
  `description` (both required in directory form) and `disable-model-invocation`
  (a spelling the page accepts), so those three are read. The keys outside the
  documented list are `version`, `updated`, `archetype`, `userInvocable`,
  `argument-hint`, `portability` and `allowed-tools`; until the vendor states a
  rule for them, a key Kimi Code rejects would surface when it loads that skill,
  and a key it ignores changes behavior (a tool restriction that
  `allowed-tools` declares would not apply). Source: the parser keeps every key
  as metadata and rejects a file only for a broken frontmatter block, a missing
  `name` or `description`, or an unsupported `type`
  (`features/skill/catalog/parser.ts:55-128`), and no code outside the tests
  reads `allowed-tools`. So no shipped key is rejected, and an `allowed-tools`
  restriction does not apply. On 2026-12-22 the page lists the same six keys
  and `parser.ts` is identical at the 2.10.2 tag.
- TODO(clarify): whether the main agent delegates to Apothem's agents on its own.
  The agents page says the main agent schedules sub-agents automatically, while
  changelog 2.3.2 (2026-10-25) says tasks are handled directly by default and
  delegation must be requested. The `AGENTS.md` block tells the reader to ask for
  a helper by name; revisit when the page and the changelog agree. Source: the
  `Agent` tool description still says not to launch a subagent unless the user
  explicitly asks, and counts `AGENTS.md` or skill instructions as asking
  (`agent/tools/agent/agent.md:3`); the agents page, re-read 2026-11-03, still
  says the main agent schedules sub-agents automatically. Both unchanged on
  2026-12-22: the page says the same, and `agent.md` at the 2.10.2 tag states
  the same rule.
- TODO(clarify): whether the `[watch]` switch also governs the reload of project
  agent files. The reload is source-derived (a 200 ms debounce at commit
  `e2ad1dcf21`); the docs state it only for `config.toml`, `AGENTS.md`, skills
  and MCP configuration. Source: the file watcher is the only automatic
  trigger of the project agent reload
  (`workspace/workspaceAgentProfileLoader/workspaceAgentProfileLoaderService.ts:67-74`),
  and `[watch] enabled = false` or `KIMI_CODE_WATCH=0` turns that watcher off
  (`human/utils/watch.ts:522-529`). With the switch off, a running session
  picks up edits to project agent files only through `/reload`
  (`packages/node-sdk/src/sdk-rpc-client-v2.ts:1725-1733`); the first load at
  startup still happens. At the 2.5.2 tag the watcher call sits at
  `workspaceAgentProfileLoaderService.ts:63-82`, and `/reload` now calls one
  `program.reload()` (`sdk-rpc-client-v2.ts:1929-1934`); whether that reloads
  the project agent files is not confirmed. At the 2.10.2 tag the watcher is
  set up in `refreshProjectAgentRoots`
  (`project/projectAgentProfileLoader/projectAgentProfileLoaderService.ts:89-112`),
  which also returns early when watching is off, the switch is read at
  `human/utils/watch.ts:609-616`, and `/reload` calls `reloadProgramForSession`
  (`sdk-rpc-client-v2.ts:2069`), which calls `program.reload`
  (`packages/agent-core-v2/src/app/sessionManager/sessionLookup.ts:28-35`). The
  configuration page, re-read 2026-12-22, lists `local.toml`, `AGENTS.md`, skills, MCP configuration and
  `config.toml` as what `[watch]` reloads, still not agent files.
- TODO(clarify): hooks. Apothem writes no `[[hooks]]` entry. Three facts decide
  it. (1) The repository has no TOML read-merge-write with a surgical
  uninstall: the shared ownership merge reads and rewrites JSON and YAML, the
  plain-file uninstall deletes a file only when it equals the rendered
  template, the engine supports Python 3.10 where `tomllib` is absent, and no
  TOML writer is vendored. (2) `~/.kimi-code/config.toml` is user scope and
  moves with `KIMI_CODE_HOME`, while this adapter writes under `--project` and
  the install driver refuses a target outside the project root; the hooks
  page, re-read 2026-12-22, says hook rules live only in the user `config.toml`
  and in local plugins, with no project-level hook file (administrators can also
  set `[[hooks]]` through organization-managed policy,
  <https://moonshotai.github.io/kimi-code/en/configuration/managed-policy.md>).
  (3) An entry allows exactly four fields and an extra one stops the config from loading, so
  there is no field to mark an entry as Apothem's; removal would have to match
  on the `command` text. Decide whether Apothem takes on a user-scope TOML
  surface before any hook is written.
- TODO(clarify): how Kimi Code ranks `<project>/.kimi-code/skills/` against
  `<project>/.agents/skills/` when both hold a skill of the same name. The
  skills page ranks the tiers (Project > User > Extra > Built-in), so the
  project-level copy this adapter writes takes precedence over a user-level copy
  of the same name, such as the `~/.agents/skills/` copy the Codex adapter
  writes. The page does not rank the two project folders against each other.
  Source: the project roots are scanned `.kimi-code/skills` first, then
  `.agents/skills` (`features/skill/catalog/skillRoots.ts:36-37`), and the
  first root to register a name keeps it
  (`features/skill/catalog/fileSkillDiscovery.ts:185-187`), so the copy this
  adapter writes wins over a same-named `.agents/skills/` copy in the same
  project. At the 2.5.2 tag the order is the same (`skillRoots.ts:12-13,49-50`).
  Since 2.5.0 a project with remembered additional directories scans the
  primary directory's two folders first, then each additional directory's
  (`workspace/rootFileSkillSource.ts:79-82`, `skillRoots.ts:54-66`), so the
  Apothem copy wins only in the primary directory. This is read from the root
  order; the merge was not run. Since 2.6.0 the skills page says same-name
  skills from different workspace directories stay available as separate
  variants, and an unqualified name resolves to the primary directory first.
  At the 2.8.1 tag a variant is keyed by name and workspace directory
  (`features/skill/catalog/fileSkillDiscovery.ts:194-201`), and both project
  folders of one directory carry the same workspace directory
  (`skillRoots.ts:47-51`), so inside one directory the `.kimi-code/skills/`
  copy is still the only one kept. The page still does not rank the two
  project folders (re-read 2026-11-28).

## Discovery Targets

- Discovery target: mcp_servers by 2027-08-16 — re-review whether Apothem should
  render the profile's MCP inventory into `.kimi-code/mcp.json` or keep naming
  it as operator-owned. Decided 2026-11-28: not now. Apothem does not manage MCP
  servers; users keep their own MCP configuration, and the adapter authors no
  entries. The date is the re-review, staggered across the pins so they do not
  all fall due together.
- Permission rules (configuration page
  <https://www.kimi.com/code/docs/en/kimi-code-cli/configuration/config-files>,
  re-read 2026-11-28): each `[[permission.rules]]` entry has a required
  `decision` (`allow`, `deny` or `ask`) and `pattern` (`ToolName` or
  `ToolName(arg-pattern)`), and optional `scope` and `reason`; `deny` wins over
  `ask`, which wins over `allow`. User rules load from the user `config.toml`;
  project rules load from `<project>/.kimi-code/local.toml`, only in a trusted
  workspace, and accept only the `project` and `user` scopes. The projection of
  the universal-deny floor into them is still not built.
- Discovery target: tool_surface_restrictions by 2027-04-30 — decide how the
  universal-deny floor maps onto `[[permission.rules]]` (user `config.toml` or
  project `.kimi-code/local.toml`).

## Verification

Adapter output MUST produce an `AGENTS.md` managed block that Kimi Code reads as
project instructions, MUST write each skill and each command-as-skill to
`<project>/.kimi-code/skills/<name>/SKILL.md`, and MUST write each agent to
`<project>/.kimi-code/agents/<name>.md`; deviations are findings per
`rules/harness-adapter-shape-schemas.md` §4 Standard-Conformance.

## MCP Surface Projection

- Status: `.kimi-code/mcp.json` (project) and `~/.kimi-code/mcp.json` (user) are
  the documented MCP surfaces. Apothem names the project file in
  `capabilities.yml` and authors no entries.
- Boundary: the registry capability cell stays `discovery-pending` until the
  target above is resolved.

## Tool-Surface Restriction Projection

- Status: `discovery-pending`. The vendor surface is now identified
  (`default_permission_mode` and `[[permission.rules]]` in `config.toml`); the
  projection of the universal-deny floor (secrets paths, destructive shell ops,
  network-write to unsigned endpoints) into it is not yet built. The floor binds
  regardless per `rules/agent-capability-discipline.md` §5 and is named in
  `capabilities.yml` under `tool_surface_restrictions`.

## Long Context and Compaction

- Status: profile-managed, as [the harness contract](../README.md#what-every-pin-shares) describes.
- Vendor compaction: automatic, at `compaction_trigger_ratio` (default 0.85) under `[loop_control]`. Evidence: <https://moonshotai.github.io/kimi-code/en/configuration/config-files.md>, read 2026-12-25.
- Model, effort and planning controls: in `src/apothem/lib/harness_model_controls.py`. Evidence: <https://moonshotai.github.io/kimi-code/en/configuration/config-files.md>, <https://moonshotai.github.io/kimi-code/en/customization/agents.md> and <https://moonshotai.github.io/kimi-code/en/reference/slash-commands.md>, read 2026-12-26.

## Large-Codebase Practice Projection

- Layered context: declared in `capabilities.yml` under
  `layered_context_surface` — `AGENTS.md` plus the native skills and agents and
  the support tree; no vendor-native hierarchy is claimed beyond the adapter's
  documented file/template surface.
- LSP symbol navigation: `tracked-gap` until a vendor-ratified plugin or tool
  surface is pinned.
- Hook learning capture: routed through the `persistent-conventions-vigilance`
  artifact-evolution cycle; pass-class hooks stay silent and recurring findings
  become rule, skill, hook, or documentation updates.

## Refresh cadence

Re-verify against vendor reality every 90 days. On refresh, update the snapshot
date, the retrieval date under Vendor Sources, and any moved URL in the same
change-set, and emit a `[Pin — refreshed: kimi_code; …]` ledger entry per
`rules/disclosure-ledger.md`. A pin older than 90 days, or a discovery target
past its date, fails `scripts/dev/validate_harness_convention_pins.py`.

## Plugin-alone Persistence

Kimi Code documents a plugin mechanism (`/plugins install`, per user, with
manifest fields for agents and hooks), but **Apothem ships no Kimi Code plugin**.
The adapter is project-scope: it writes the `AGENTS.md` managed block plus
native skills under `<project>/.kimi-code/skills/`, native agents under
`<project>/.kimi-code/agents/` and an Apothem support tree under
`<project>/.kimi-code/.apothem/support/`. There is no
standalone-installable bundle; every artifact requires the full
`apothem install --harness kimi-code --project <path>` engine run.

| Artifact class | Persists standalone? | Mechanism / limit |
|---|---|---|
| Context anchor (rules-as-text) | No — requires `apothem install` | `AGENTS.md` is written by the engine; nothing persists before that run. |
| Skills / Commands (as skills) | No — requires `apothem install` | Written by the engine to the native `<project>/.kimi-code/skills/`. |
| Agents | No — requires `apothem install` | Written by the engine to the native `<project>/.kimi-code/agents/`. |
| Rules / Templates / Hooks | No — deliberate posture | The support tree under the Apothem-owned subtree is engine-materialized as reference material. Kimi Code documents `[[hooks]]` in `~/.kimi-code/config.toml`; the adapter authors none, for the reasons under Open Questions, not an absence-of-surface claim. |
| MCP servers | No — operator-owned | `.kimi-code/mcp.json` is operator-owned; the adapter authors no entries. |

## Bindings

- Established by ↑ `rules/harness-adapter-shape-schemas.md` §6.
- Cross-bound with ↔ `src/apothem/harnesses/kimi_code/__init__.py` (the adapter
  whose discovery walk this pin anchors).
