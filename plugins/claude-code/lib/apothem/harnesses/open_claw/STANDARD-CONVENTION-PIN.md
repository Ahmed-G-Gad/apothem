# Open-Claw Standard Convention Pin

## Snapshot

- Snapshot date: 2026-12-27
- Snapshot note (2026-12-27): OpenClaw 2026.12.22 was run offline on an installed home (`config validate`, `skills list`, `skills lint`), and the skills, slash-command, computer-use and ClawHub pages were read again. Corrected: the frontmatter keys OpenClaw reads, the built-in computer tool, the command name form and the size limit of the skill list.
- Snapshot note (rules file content, 2026-12-25): the system prompt, bundled hooks and workspace pages were re-read. The six files, the hook, the `AGENTS.md` reach to sub-agents and the 20,000 / 60,000 limits hold. The rules file now also carries the shared disciplines section. The pages also document `agents.entries.*.sharedAgentsDir`, a folder whose `AGENTS.md` loads beside the workspace one, off by default; it "gets the space the workspace files leave", so the adapter does not count it (see Margin), and it does not write it.
- Snapshot note (release check, 2026-12-22): the pages this pin cites and the source files behind its claims were compared between commit `a737f42590c1` and the v2026.12.17 tag (commit `db01929db97d`, released 2026-12-21; `latest` on npm). Every fact the adapter relies on holds; the source line numbers below are updated to that tag. New: the per-agent `subagents` block also accepts `delegateToolsWithoutOwnAllowlist` (2026.12.15); on the Codex runtime, nested `AGENTS.md` files that `bootstrap-extra-files` supplies now reach the turn (2026.12.15, see Rules File), and OpenClaw shows when an `AGENTS.override.md` replaces the workspace instructions there (<https://docs.openclaw.ai/plugins/codex-harness/configuration>); when two plugins declare the same skill name, the first in discovery order always wins (2026.12.6); a shared chat menu drops a skill shortcut that means different skills for different agents (2026.12.11). The seeded `AGENTS.md` template is shorter and still tells the agent to update that file or the relevant skill, and `openclaw mcp add` and `configure` gained options while the subcommand list is unchanged. The changelogs were searched by keyword, not read in full. Previous 2026-11-28.
- Snapshot note (full re-read, 2026-11-28): every page under Vendor Sources was re-read on `docs.openclaw.ai` and in the docs and source of `openclaw/openclaw` at commit `a737f42590c1`. The skill, allowlist, MCP, hook, bootstrap-file, workspace, roster, id and limit facts hold; source line numbers below are updated to that commit. Corrections: (1) the system prompt page now says a session in another folder (a managed worktree or a `workspaceOnly` execution workspace) gets only that folder's `AGENTS.md`, after the agent's files; bootstrap files come from that root only when it is a checkout of the agent workspace's own Git repository (see Workspace Instruction Files). (2) Turn startup no longer re-creates `SOUL.md`, `IDENTITY.md` or `USER.md` once workspace setup is completed; only `AGENTS.md` is re-created then (source `src/agents/workspace.ts:690-711`). (3) A truncated file named `AGENTS.md` keeps its head, a digest of its policy lines and its tail (source `src/agents/embedded-agent-helpers/bootstrap.ts:135-210`). (4) The `openclaw mcp` page is now an index over six sub-pages; the subcommand list is unchanged. (5) `mcp.*` hot-applies except the MCP Apps listener settings, which need a restart (hot-reload page). (6) The per-agent key list on the entries page now also names `subagents.maxChildrenPerAgent`, `maxSpawnDepth` and `archiveAfterMinutes`, which the per-agent schema still rejects. New: OpenClaw's built-in `web_fetch` tool is on by default (`tools.web.fetch.enabled`), so `capabilities.yml` `web_fetch` is now `yes`. Previous 2026-11-08.
- Snapshot note (rules file, 2026-11-08): the adapter now delivers Apothem's rules through the `bootstrap-extra-files` hook, the route the operator chose on 2026-11-07; see Rules File. Read against `docs.openclaw.ai` and the source at commit `89ba6b0f12ff`. Previous 2026-11-03.
- Snapshot note (agents and workspace files): re-read on 2026-11-03 against `docs.openclaw.ai` and the source at `openclaw/openclaw` commit `716621b9f55b` (the files cited below are identical at `bfa67fd1`). Correction: per-agent settings live in the `agents.entries` map, keyed by agent id. The `agents.list[]` array the earlier pin named fails config validation, and `openclaw doctor --fix` converts it. Correction: OpenClaw does load instruction files. It injects `AGENTS.md` and five other files from each agent's workspace into the system prompt (see Workspace Instruction Files); the adapter writes none of them. The skill-loading facts from 2026-10-24 hold, the skills page answers the two allowlist and state-directory questions (the 2026-10-24 check missed those passages), and the pin now lists every `openclaw mcp` subcommand. Previous 2026-10-24.
- Snapshot note (2026-10-24): skill loading re-checked against `docs.openclaw.ai` (skills, skills config, config extensions) on 2026-10-24. Correction: `skills.load.extraDirs` is a documented `string[]` of extra skill directories read at the lowest precedence of the skill sources, so the adapter lists its support skills directory there. The agent workspace, allowlist, MCP and plugin facts carry over from 2026-10-03: skills also filter through the agent skill allowlists (`agents.defaults.skills`); MCP servers live in the `mcp.servers` config block, managed with `openclaw mcp list|show|set|unset`; OpenClaw also documents plugins and the ClawHub registry. Previous 2026-10-03.
- Adapter source: `src/apothem/harnesses/open_claw/`
- Evidence level: vendor-doc pinned for `~/.openclaw/openclaw.json` (JSON5).
  Skills load from these sources, highest precedence first, and the highest
  source wins when the same skill name appears in more than one:
  `<workspace>/skills`, `<workspace>/.agents/skills`, `~/.agents/skills`
  (default state directory only), `<state-dir>/skills` (`~/.openclaw/skills` by
  default), workshop skills, bundled and custodian skills, then every directory
  under `skills.load.extraDirs` together with plugin skills (the config page
  puts `extraDirs` below plugin skills). A session that runs in a separate
  execution workspace also loads that workspace's `skills/` and
  `.agents/skills/`, after the whole list above, so there an `extraDirs` skill
  wins over a same-named execution-workspace skill (skills page, re-read
  2026-11-03, again 2026-11-28). The vendor examples write an entry with a leading `~/`. With a
  non-default `OPENCLAW_STATE_DIR`, extra-directory skills "continue to load
  normally"; only home-scoped roots such as `~/.agents/skills` drop out. OpenClaw
  then reads its config from `$OPENCLAW_STATE_DIR/openclaw.json`
  (`OPENCLAW_CONFIG_PATH` overrides both; where-things-live FAQ, source
  `src/config/paths.ts:178-202`), while the adapter writes only
  `~/.openclaw/openclaw.json`, so under a non-default state directory, profile
  or config path OpenClaw does not read the Apothem entry. The operator's skill
  allowlist lives under `agents.defaults.skills`; an `agents.entries.<id>.skills`
  list replaces it for that agent, and `[]` means no skills. Allowlists filter
  skills wherever they load from, and an omitted `agents.defaults.skills` sets
  no allowlist for an agent without its own list (skills page,
  `#agent-allowlists`). Subagents are documented via
  `agents.entries.<id>.subagents.allowAgents`, which falls back to
  `agents.defaults.subagents.allowAgents` (sessions-and-subagents page). The
  per-agent `subagents` block accepts only `allowAgents`, `requireAgentId`,
  `delegationMode`, `delegateToolsTo`, `delegateToolsWithoutOwnAllowlist` (off by
  default; first in 2026.12.15,
  <https://docs.openclaw.ai/tools/subagents/tool-policy>), `model` and `thinking`;
  `maxConcurrent` and `runTimeoutSeconds` belong under
  `agents.defaults.subagents` (source,
  `src/config/zod-schema.agent-entry-base.ts:115-125`,
  `src/config/zod-schema.agent-defaults-base.ts:163-199`, commit
  `db01929db97d`), although the entries page still lists
  `subagents.maxConcurrent`, and now also `maxChildrenPerAgent`,
  `maxSpawnDepth` and `archiveAfterMinutes`, among the per-agent keys
  (re-read 2026-11-28).
  MCP servers live in the `mcp.servers` config block; the `openclaw mcp`
  subcommands list / show / set / unset read and write only that block. The CLI
  also has serve (OpenClaw as an MCP server), status, doctor, probe, add,
  configure, tools, login, logout and reload. As of 2026-11-28 the `cli/mcp`
  page is an index over six sub-pages (`/cli/mcp/serve`, `registry`,
  `json-output`, `transports`, `control-ui`, `apps`) and keeps the old anchors;
  the subcommand list is unchanged. `mcp` changes hot-apply without a restart,
  except the MCP Apps listener settings (hot-reload page, read 2026-11-28).
  OpenClaw's built-in `web_fetch` tool (plain HTTP GET with readable-content
  extraction) is on by default and turned off with
  `tools.web.fetch.enabled: false`; `web_search` and a browser tool are separate
  (web fetch page, read 2026-11-28). The adapter configures none of them.
  OpenClaw is a multi-channel
  messaging gateway. No vendor-native UI claim is
  made here. Versionless docs carry no version or SHA — no-immutable-source
  exception.
- Adapter skill wiring: the adapter appends `~/.openclaw/.apothem/support/skills`
  to `skills.load.extraDirs` and owns only that entry. The operator's own
  `extraDirs` entries stay first and survive an uninstall, and the adapter
  writes into none of the higher-precedence skill folders, so a skill of the
  same name that the operator keeps in any of them wins over the Apothem copy.
  `apothem verify` requires the entry.
- The adapter edits neither allowlist, so an operator who keeps one names the
  Apothem skills in it. The two open questions the 2026-10-24 check left on the
  allowlist and on `OPENCLAW_STATE_DIR` are answered above: the skills page
  already held those passages, and that check missed them.
- `SKILL.md` frontmatter keys (<https://docs.openclaw.ai/tools/skills>, read
  2026-12-27): `name`, `description`, and the optional `homepage`,
  `user-invocable` (default `true`), `disable-model-invocation`,
  `command-dispatch`, `command-tool` and `command-arg-mode`. The emission writes
  `userInvocable` as `user-invocable`.
- Command names (<https://docs.openclaw.ai/tools/slash-commands>, read
  2026-12-27): a skill's command uses `a-z0-9_`, so `plan-execute` is
  `/plan_execute`; `/skill plan-execute` works too.
- Skill list limit (<https://docs.openclaw.ai/tools/skills>, read 2026-12-27):
  above `skills.limits.maxSkillsPromptChars` (18,000 by default) OpenClaw
  shortens every description, then leaves skills out. With Apothem's skills and
  its own 23 the list needs about 24,500 characters. The adapter does not set
  the limit, because a longer list costs tokens in every session.
- TODO(clarify): the adapter writes only `~/.openclaw/openclaw.json`, so it does
  not reach a config that `OPENCLAW_STATE_DIR`, a named profile or
  `OPENCLAW_CONFIG_PATH` moves elsewhere.

## Workspace Instruction Files

Read 2026-11-03 in the docs and, where marked "source", in the repository at
commit `716621b9f55b`; re-read 2026-12-22 in the docs and at commit
`db01929db97d`, v2026.12.17 (line numbers below are from that commit). Source facts are
implementation details, not documented guarantees.

- Files: OpenClaw injects `AGENTS.md`, `SOUL.md`, `IDENTITY.md`, `USER.md`,
  `BOOTSTRAP.md` and `MEMORY.md`, in that order, from the agent's workspace
  into the system prompt (system prompt page,
  `#workspace-bootstrap-injection`; agent runtime page,
  `#bootstrap-files-(injected)`; source
  `src/agents/workspace-bootstrap-policy.ts:25-32`). `BOOTSTRAP.md` is seeded only on a brand-new
  workspace and drops once setup completes. A missing `MEMORY.md` or `USER.md`
  is left out, and any other missing file gets a `[MISSING]` marker (agent
  workspace page, `#workspace-file-map`; source
  `src/agents/workspace-file-read.ts:288-319`); the agent runtime page
  exempts only `MEMORY.md`, and the context page lists the first five files
  and omits `MEMORY.md`. Sub-agent sessions get `AGENTS.md` only, cron
  sessions the first four files, and `MEMORY.md` is left out of sub-agent,
  cron, group and channel sessions (source, `src/agents/workspace.ts:737-795`).
- Workspace: an `agents.entries.<id>.workspace` when set. Otherwise a sole
  agent uses `agents.defaults.workspace`, then `OPENCLAW_WORKSPACE_DIR`, then
  `<state-dir>/workspace` (`~/.openclaw/workspace` by default); in a roster of
  several agents, an entry without its own `workspace` uses
  `<agents.defaults.workspace>/<id>`, else `<state-dir>/workspace-<id>`
  (source, `src/agents/agent-scope-config.ts:497-520`). Several agents
  therefore mean several workspaces, each with its own `AGENTS.md`
  (multi-agent page, `#paths`).
- Other roots (changed, re-read 2026-11-28): a session that runs in another
  folder, such as a managed worktree or a `workspaceOnly` execution workspace,
  gets only that folder's `AGENTS.md` as project context, after the agent's
  workspace files; it supplies no `SOUL.md`, `IDENTITY.md`, `USER.md`,
  `MEMORY.md` or `BOOTSTRAP.md`. Only when that recorded root is a checkout of
  the agent workspace's own Git repository do the bootstrap files come from it,
  with no fallback to the shared checkout or a template (a selected personal
  `USER.md` still loads from the configured workspace). A `cwd` override alone
  selects no bootstrap files (system prompt page, `#workspace-bootstrap-injection`).
  The 2026-11-03 pin said every recorded root and `workspaceOnly` run read all
  bootstrap files from that root.
- Limits: 20,000 characters per file and 60,000 in total by default
  (`agents.defaults.bootstrapMaxChars`, `bootstrapTotalMaxChars`); `USER.md`
  keeps a fixed 4,000-character cap. With the default
  `agents.defaults.contextInjection: "always"`, the embedded runtime re-reads
  and injects the files on every run; `"continuation-skip"` skips eligible
  continuation turns and `"never"` turns injection off.
- Seeding: `openclaw onboard`, `configure`, `setup` and the start of each turn
  create a missing `AGENTS.md`, `SOUL.md`, `IDENTITY.md` or `USER.md` from
  OpenClaw's templates (and `BOOTSTRAP.md` on a brand-new workspace, never
  `MEMORY.md`), only in the agent's configured workspace, and never overwrite
  an existing file (agent workspace page, `#workspace-file-map`; system prompt
  page). Changed (source, re-read 2026-11-28): once the workspace's setup is
  recorded as completed, `SOUL.md`, `IDENTITY.md` and `USER.md` are no longer
  re-created; only `AGENTS.md` is (`src/agents/workspace.ts:642-660`).
  One-shot `openclaw agent --local` and `agent exec` runs create none of them
  (workspace and bootstrap page). `agents.defaults.skipBootstrap` stops the creation, not the
  injection. The seeded `AGENTS.md` tells the agent to record lessons in
  `AGENTS.md` or the relevant skill (`/reference/templates/AGENTS`).
- Adapter: writes none of these six files. It brings Apothem's rules in through
  an extra file, `<workspace>/apothem/AGENTS.md` (see Rules File). The profile
  document at `~/.openclaw/apothem/rules/00-apothem-profile.md` carries the
  same profile and is still not loaded by OpenClaw.
- Decision (operator, 2026-11-07): an Apothem-owned file named `AGENTS.md`
  in each workspace, registered with the bundled `bootstrap-extra-files` hook.
  The operator turned down a managed block in the workspace `AGENTS.md` (OpenClaw,
  Doctor and the agent rewrite that file), the Agent Guidance plugin (reach to
  sub-agent and cron sessions unconfirmed, and a plugin reload after every
  update) and no instruction file.

## Rules File (`bootstrap-extra-files`)

Read 2026-11-08 in the docs (hooks configuration and bundled hooks pages) and
in the repository at commit `89ba6b0f12ff` (2026-11-08), where marked "source";
re-read 2026-12-22 in the docs and at commit `db01929db97d`, where every fact
below still holds (line numbers updated to that commit).

- Adapter: writes `<workspace>/apothem/AGENTS.md` into every workspace it finds
  (see below) as a managed-block file, and adds `apothem/AGENTS.md` to the
  hook's entry `hooks.internal.entries.bootstrap-extra-files` in
  `~/.openclaw/openclaw.json`. It never writes the workspace's own `AGENTS.md`
  or `hooks.internal.enabled`. The file holds one managed block: the profile,
  the support announcement, which names the rule index under
  `~/.openclaw/.apothem/support/rules/`, and the shared disciplines section
  (`harnesses/_shared/disciplines.md`). Where only that section passes a limit,
  the adapter writes the file without it and warns.
- Hook config: `paths` (aliases `patterns`, `files`) lists glob or literal paths
  "resolve[d] relative to the event's workspace" that "must remain inside it,
  including after symlink resolution"; only the six bootstrap basenames load
  (bundled hooks page, `#bootstrap-extra-files-config`). The handler reads the
  first non-empty list of `paths`, `patterns`, `files`, so they are alternatives,
  not merged (source `src/agents/workspace-bootstrap-policy.ts:82-94`); the
  adapter joins the list the operator already uses. An entry set to
  `enabled: false` yields no paths. A missing file is skipped with a "missing"
  diagnostic (source `src/agents/workspace.ts:887-968`).
- Enabling: the entry alone turns the hook on unless `hooks.internal.enabled`
  is `false`. Named entries form an allowlist; `hooks.internal.enabled: true`
  with no named entry, no `load.extraDirs` and no tracked install means
  open-ended discovery, and "Adding the first named entry can narrow a
  previously broad selection" (hooks configuration page; source
  `src/hooks/configured.ts:13-56`). The adapter therefore registers nothing,
  and warns, when `hooks.internal.enabled` is `false`, when the entry is
  `enabled: false`, and when `hooks.internal.enabled` is `true` with no named
  hook and no `load.extraDirs`. `openclaw doctor --fix` removes a legacy-only
  `hooks.internal.enabled: true` "to avoid broad discovery" (same page).
- Tracked hook installs: hook packs installed with OpenClaw also widen or name
  the selection, but their list lives in OpenClaw's state database under
  `hooks.internal.installs`, not in `openclaw.json` (source
  `src/hooks/installs.ts:17-37`). The adapter does not read that database, so
  with `hooks.internal.enabled: true` and no named entry it refuses to register
  even when an installed pack would keep the selection open; the warning says
  so. This errs toward leaving the operator's hooks alone.
- Comments: a config that parses only as JSON5 cannot be rewritten without
  dropping its comments. The adapter then registers nothing it would have to
  add, writes the workspace files, and warns with the entry to add by hand.
- Session reach: an extra file keeps its basename as its bootstrap name, so
  `apothem/AGENTS.md` passes the sub-agent allowlist (`AGENTS.md` only) and the
  cron allowlist (`AGENTS.md`, `SOUL.md`, `IDENTITY.md`, `USER.md`); session
  filtering runs after the hook (source `src/agents/workspace.ts:737-795`,
  `src/hooks/bundled/bootstrap-extra-files/handler.ts`). The bundled hooks page
  says extra files "go through normal bootstrap filtering".
- Codex runtime: from 2026.12.15 nested `AGENTS.md` files that
  `bootstrap-extra-files` supplies also reach a turn that runs on the Codex
  runtime (<https://github.com/openclaw/openclaw/pull/222417>). That this covers
  `<workspace>/apothem/AGENTS.md` is an inference (high confidence); it was not
  run.
- Brand-new workspaces: OpenClaw treats a workspace as brand-new when
  `AGENTS.md`, `SOUL.md`, `IDENTITY.md`, `USER.md` and `memory/` are absent and
  there is no `MEMORY.md` or workspace skill; an `apothem/` folder is none of
  these (source `src/agents/workspace.ts:135-163, 587-600`). The adapter writes
  only into workspace folders that already exist.
- Workspaces: `agents.entries.<id>.workspace` when set; otherwise the entry
  OpenClaw treats as owning the default workspace uses
  `agents.defaults.workspace` (else the default workspace), and any other
  entry uses `<agents.defaults.workspace>/<id>`, else
  `<state-dir>/workspace-<id>` (source `src/agents/agent-scope-config.ts:497-520`).
  "A sole agent uses this path directly. In a multi-agent fleet, agents without
  their own `workspace` use an agent-id subdirectory" (workspace and bootstrap
  page, read 2026-11-09, re-read 2026-11-28). The default workspace is `OPENCLAW_WORKSPACE_DIR`,
  else `<state-dir>/workspace` (source
  `src/agents/workspace-default-path.ts:8-25`). The adapter writes into
  `agents.defaults.workspace` (else `OPENCLAW_WORKSPACE_DIR`, else
  `~/.openclaw/workspace`), which a sole entry without its own `workspace`
  also uses, and into each other entry's workspace by those rules, when the
  folder exists inside the home directory and is reached without a link. A
  missing workspace is skipped silently; one outside home, behind a link, or
  that is a file is skipped with a warning, and so is a workspace whose
  `apothem` folder is another configured workspace (the rules file would be
  that workspace's own `AGENTS.md`). A rules file an earlier install wrote in a
  workspace the install no longer writes loses its managed block on the next
  install, update or uninstall (found through every install record still in
  effect); one reached through a link is left in place with a warning.
- Entry ids: OpenClaw normalizes an id before it builds
  `<agents.defaults.workspace>/<id>` and `workspace-<id>` paths: trimmed and
  lowercased when valid (`^[a-z0-9][a-z0-9_-]{0,63}$`, case-insensitive);
  otherwise characters outside `a-z0-9_-` become `-`, leading and trailing
  dashes go, and it is cut to 64 characters, falling back to `main` (source
  `packages/normalization-core/src/agent-id.ts:3-32`). The adapter normalizes
  the same way.
- Roster: `agents.entries` when that key is present, else the older
  `agents.list` array of objects carrying `id`; values that are not objects
  are not entries (source `src/agents/agent-roster.ts:78-125, 135-150`). The
  adapter reads both: `agents.entries` counts as present even when `null`
  (then empty), an `agents.list` item without `id` is `main`, and ids that
  normalize alike still count as separate entries when the sole entry or the
  `default: true` owner is decided. The id pattern is ASCII-only, as in
  JavaScript. In `agents.list`, any non-null object counts as an entry,
  arrays included (`entry !== null && typeof entry === "object"`).
- Environment: the adapter follows `OPENCLAW_WORKSPACE_DIR` as OpenClaw does
  (taken as given, no `~` expansion; a relative value is skipped with a note,
  since it depends on OpenClaw's working folder). It does not follow
  `OPENCLAW_STATE_DIR` or `OPENCLAW_PROFILE`, which move the state folder and
  the default workspace with it (`workspace-default-path.ts:8-25`); like the
  rest of the adapter, it assumes the default `~/.openclaw` state folder.
- Counting: OpenClaw trims trailing whitespace (`trimEnd`) before it counts a
  file; the adapter counts it, so its estimate errs on the side of refusing.
- Limits: 20,000 characters per file and 60,000 in total by default
  (`agents.defaults.bootstrapMaxChars`, `bootstrapTotalMaxChars`), `USER.md`
  4,000; extra files come after the six workspace files, and a file is skipped
  once less than 64 characters of the total remain (source
  `src/agents/embedded-agent-helpers/bootstrap.ts:11-15, 285-369`). An entry's
  own `bootstrapMaxChars` / `bootstrapTotalMaxChars` wins over the defaults
  (source `bootstrap.ts:41-71`; "Per-agent override:
  `agents.entries.*.bootstrapMaxChars`", workspace and bootstrap page, read
  2026-11-09, re-read 2026-11-28); a set value that is not a positive number gives the built-in
  default, not the `agents.defaults` value (`??` then the positive check), and
  a positive one is floored (`0.5` gives `0`). Lengths
  are JavaScript string lengths, UTF-16 code units, of the file as read (line
  endings kept, bytes that are not UTF-8 decoded to U+FFFD). An absent
  `AGENTS.md`, `SOUL.md`, `IDENTITY.md` or `BOOTSTRAP.md` is replaced by a `[MISSING] Expected
  at: <path>` marker that uses budget (`bootstrap.ts:319-327`). Hook paths are
  globs only when they contain `?`, `*`, `{` or `}`; square brackets stay
  literal (`workspace-bootstrap-policy.ts:53-55`). Only a missing `USER.md`
  or `MEMORY.md` gets no marker. The operator's own paths in
  the same hook entry load before Apothem's, which is appended last. The adapter does not write the rules file in a workspace where
  it would pass the per-file limit (OpenClaw keeps head and tail and drops the
  middle; for a file named `AGENTS.md`, this one included, it also keeps a
  digest of the policy lines, source `bootstrap.ts:124-179`) or the room the six files and the operator's extra files leave in the
  total, applying each entry's limits (the smallest when entries share a
  workspace) and counting UTF-16 units; it warns and takes out an earlier copy.
  When the file fits no workspace it registers nothing. With the default
  profile the file is about 7,000 characters, over half of them the
  disciplines. The size counted is the file as the install leaves it, operator text beside the block included. Operator
  glob patterns are brace-expanded (nested groups too, `{a..b}` ranges not),
  absolute or drive-relative ones are ignored (OpenClaw refuses paths outside
  the workspace), and the rest are matched with Python's glob, close to but
  not the same as OpenClaw's minimatch.
- TODO(clarify): whether sandboxed sessions (`workspaceAccess` `none` or `ro`,
  which copy the canonical files into the sandbox) see the extra file; not
  checked.
- Default-workspace owner: the one entry marked `default: true` unless
  `agents.ownership` is `"explicit"`, else a sole entry (source
  `agent-roster.ts:206-232`, used by `agent-scope-config.ts:497-520`). The
  adapter writes the default workspace for it and applies its own limits
  there.
- Margin: the budget check leaves out the `personalUser` handling of `USER.md`
  and files other hooks add on `agent:bootstrap`; it can only under-count
  those, so a rules file it accepts may still be cut when other hooks add
  large files.

## Browser and Computer Use

- Capability: `computer_use` = browser **built-in**, desktop **built-in**.
  The backing dimension for `rules/tool-use-discipline.md` §4 (the most
  direct tool first; desktop control only where nothing else reaches).
- Browser, built-in: OpenClaw runs a dedicated Chrome, Brave, Edge or Chromium profile that the agent controls, separate from `web_fetch` and `web_search`; the adapter configures none of them.
- Desktop, built-in: one `computer` tool sees and controls the Gateway's own desktop or a paired node's. It comes with the macOS app; on Windows and Linux it is the bundled `cua-computer` plugin, off until enabled.
- Evidence: <https://docs.openclaw.ai/tools/browser> (living docs, no-immutable-source exception), read 2026-12-22, and <https://docs.openclaw.ai/nodes/computer-use>, read 2026-12-27.

## Vendor Sources

Every URL below was re-read on 2026-11-28 (on `docs.openclaw.ai` and in the
repository's `docs/` tree at commit `a737f42590c1`) and compared on 2026-12-22
with the same tree at commit `db01929db97d` (v2026.12.17), as were the source
files listed. What changed is recorded in the snapshot notes of those dates.

Retrieved 2026-12-22 (new).

- <https://github.com/openclaw/openclaw/releases/tag/v2026.12.17> (the release compared; commit `db01929db97d`)
- <https://docs.openclaw.ai/tools/subagents/tool-policy> (`delegateToolsWithoutOwnAllowlist`)
- <https://github.com/openclaw/openclaw/pull/222417> (nested `AGENTS.md` files on the Codex runtime)
- <https://docs.openclaw.ai/plugins/codex-harness/configuration> (`AGENTS.override.md` on the Codex runtime)

Retrieved 2026-11-28 (new).

- <https://docs.openclaw.ai/tools/web-fetch> (the built-in `web_fetch` tool, on by default; `tools.web.fetch.enabled`)
- <https://docs.openclaw.ai/gateway/configuration/hot-reload> (`mcp` changes need no restart, except the MCP Apps listener settings)
- <https://docs.openclaw.ai/cli/mcp/registry> (the saved-server subcommands, split out of the `cli/mcp` page)
- Source: `openclaw/openclaw` commit `a737f42590c1` (`src/agents/workspace-file-read.ts`, `packages/normalization-core/src/agent-id.ts`, `src/agents/agent-roster.ts`, plus every file listed under the two source entries below)

Retrieved 2026-11-03.

- <https://docs.openclaw.ai/gateway/config-agents/entries-and-multi-agent> (`agents.entries`, keyed by agent id; per-agent `skills` and `subagents` keys)
- <https://docs.openclaw.ai/gateway/doctor/config-migrations> (Doctor converts a legacy `agents.list` roster to `agents.entries`)
- <https://docs.openclaw.ai/concepts/system-prompt> (workspace bootstrap injection and the execution folder's `AGENTS.md`)
- <https://docs.openclaw.ai/concepts/agent> (the injected bootstrap files)
- <https://docs.openclaw.ai/concepts/agent-workspace> (workspace location, seeding from templates, existing files kept)
- <https://docs.openclaw.ai/concepts/multi-agent> (one workspace per agent)
- <https://docs.openclaw.ai/concepts/context> (the injected workspace files it lists, five of the six)
- <https://docs.openclaw.ai/gateway/config-tools/sessions-and-subagents> (`agents.defaults.subagents`, the fallback for `allowAgents`)
- <https://docs.openclaw.ai/help/faq/where-things-live-on-disk> (`$OPENCLAW_STATE_DIR/openclaw.json` as the main config)
- <https://docs.openclaw.ai/reference/templates/AGENTS> (the seeded `AGENTS.md` and its instruction to record lessons)
- <https://docs.openclaw.ai/plugins/agent-guidance> (the bundled Agent Guidance plugin, off by default)
- <https://docs.openclaw.ai/tools/skills> (re-read: loading order, execution workspace skills, allowlists, `OPENCLAW_STATE_DIR`, frontmatter keys)
- <https://docs.openclaw.ai/cli/mcp> (re-read: the `openclaw mcp` subcommands and the `mcp.servers` block)
- <https://docs.openclaw.ai/gateway/config-agents/workspace-and-bootstrap> (re-read: `agents.defaults.workspace`, the bootstrap file limits, `skipBootstrap`; per-agent keys are now under `agents.entries`)
- <https://docs.openclaw.ai/tools/skills-config> (re-read: `skills.load.extraDirs` as a `string[]` at the lowest precedence; first read 2026-10-24)
- <https://docs.openclaw.ai/gateway/config-extensions> (re-read: `load.extraDirs` example and precedence; first read 2026-10-24)
- Source: `openclaw/openclaw` commit `716621b9f55b` (`src/config/zod-schema.agents.ts`, `src/config/zod-schema.agent-entry-base.ts`, `src/config/zod-schema.agent-defaults-base.ts`, `src/config/legacy.roster.ts`, `src/config/paths.ts`, `src/agents/workspace-bootstrap-policy.ts`, `src/agents/embedded-agent-helpers/bootstrap.ts`, `src/agents/workspace-file-read.ts`, `src/agents/workspace.ts`, `src/agents/agent-scope-config.ts`)

Retrieved 2026-11-08.

- <https://docs.openclaw.ai/gateway/config-agents/workspace-and-bootstrap> (re-read 2026-11-09: a sole agent uses `agents.defaults.workspace` directly; per-agent `bootstrapMaxChars` / `bootstrapTotalMaxChars` overrides)
- <https://docs.openclaw.ai/automation/hooks/configuration> (selection rules for `hooks.internal`; a first named entry narrows open-ended discovery)
- <https://docs.openclaw.ai/automation/hooks/bundled-hooks> (`#bootstrap-extra-files-config`: `paths` / `patterns` / `files`, workspace-relative paths, bootstrap basenames, limits and filtering)
- Source: `openclaw/openclaw` commit `89ba6b0f12ff` (`src/hooks/configured.ts`, `src/hooks/config.ts`, `src/hooks/policy.ts`, `src/hooks/bundled/bootstrap-extra-files/`, `src/agents/workspace-bootstrap-policy.ts`, `src/agents/workspace.ts`, `src/agents/agent-scope-config.ts`, `src/agents/workspace-default-path.ts`, `src/agents/embedded-agent-helpers/bootstrap.ts`, `src/hooks/installs.ts`)

Retrieved 2026-11-03.

- <https://docs.openclaw.ai/install> (install methods, among them the npm package `openclaw`, installed as `openclaw@latest`)

## Discovery Targets

- None. No capability cell for this harness is discovery-pending.

## Long Context and Compaction

- Status: profile-managed, as [the harness contract](../README.md#what-every-pin-shares) describes.
- Vendor compaction: automatic at 85% of the window, after a silent turn that saves notes to memory (on by default), and `/compact`. Evidence: <https://docs.openclaw.ai/concepts/compaction.md>, read 2026-12-25.
- Model, effort and planning controls: in `src/apothem/lib/harness_model_controls.py`. Evidence: <https://docs.openclaw.ai/tools/thinking>, <https://docs.openclaw.ai/tools/subagents>, <https://docs.openclaw.ai/tools/subagents/tool-reference> and <https://docs.openclaw.ai/concepts/models>, read 2026-12-26.

## Large-Codebase Practice Projection

- Layered context, LSP navigation and hook learning: the [shared state](../README.md#what-every-pin-shares).

## Plugin-alone Persistence

OpenClaw is a multi-channel messaging gateway with **no vendor plugin or
extension install surface** that Apothem ships. The adapter materializes
`~/.openclaw/openclaw.json` (JSON5) via its materializer and keeps non-native
cohorts under the Apothem support subtree (`~/.openclaw/.apothem/support/`). There is no
standalone-installable bundle; every artifact requires the full
`apothem install --harness open-claw` engine run.

| Artifact class | Persists standalone? | Mechanism / limit |
|---|---|---|
| Config / agents | No — requires `apothem install` | `~/.openclaw/openclaw.json` is materializer-rendered by the engine; nothing persists before that run. |
| Commands / Skills / Agents / Rules | No — requires `apothem install` | These land under `~/.openclaw/.apothem/support/` (support subtree) via the engine; the support skills directory is listed under `skills.load.extraDirs`, and OpenClaw `agents.defaults.skills` is a name-allowlist the adapter does not author. |
| Hooks / Settings | No — requires `apothem install` | The only hook setting is Apothem's path in the bundled `bootstrap-extra-files` entry, written by the engine with the workspace rules files. |
| MCP | No — operator-owned | OpenClaw MCP servers live in the `mcp.servers` config block (managed via the `openclaw mcp` CLI subcommands; `mcp.*` hot-applies, except the MCP Apps listener settings); the adapter authors no entries. |

OpenClaw documents plugins and the ClawHub registry, but Apothem ships no
OpenClaw plugin, so the CLI install is the sole persistence path.
