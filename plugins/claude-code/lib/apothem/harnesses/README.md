# harnesses

> **Role.** Per-harness adapter subpackages. Each adapter translates the shared `apothem` corpus into one AI tool's native configuration on disk. Harness identity, entry-point paths, target declarations, docs coverage, package-data expectations, and capability support live in `apothem.lib.harness_registry`; `pyproject.toml` mirrors the same entry-point set.

## The `HarnessAdapter` protocol

`HarnessAdapter` is defined in the foundation layer at [`lib/harness_protocol.py`](../lib/harness_protocol.py) and re-exported by `__init__.py`, so `from apothem.harnesses import HarnessAdapter` stays the public import path every concrete adapter satisfies. The lifecycle contract is intentionally small; registry metadata carries the public identity, docs, capability, package-data, and target-path obligations:

| Member | Contract |
|--------|----------|
| `name` | Canonical kebab-case harness identifier (e.g. `'claude-code'`). |
| `output_path` | Absolute path to the target configuration file. |
| `install(profile)` | Materialize the harness configuration from the shared profile dict and return a structured materialization run when the adapter writes through the shared driver. |
| `update(profile)` | Re-materialize the harness configuration from an updated profile dict and return the same structured run surface. |
| `uninstall()` | Remove what the install ledger shows Apothem wrote: strip Apothem's block, keys and hook entries from an operator-owned file, and remove a file Apothem placed in a folder only while it still has its recorded SHA-256 digest. Return a structured materialization run whose warnings and errors the CLI reports. |
| `uninstall_paths()` | Optional. The files an uninstall cleans when they are not all at `output_path`; the uninstall question names each one (Hermes). |
| `is_installed()` | Return `True` if the harness configuration file exists on disk. |
| `verify()` | Return `True` if the installed harness configuration is valid. |

## Adapter subpackage shape

Each harness subpackage carries the same core module set: `<adapter>/__init__.py` (the adapter class), `<adapter>/install.py`, `<adapter>/uninstall.py`, `<adapter>/update.py`, and `<adapter>/verify.py`. Adapters that render a native configuration file also carry `<adapter>/materializer.py`. Every subpackage also ships two declarative companions — `capabilities.yml` (the adapter's per-cohort capability matrix, cross-checked by the registry-capability-consistency validator) and `STANDARD-CONVENTION-PIN.md` (the pinned upstream-convention reference the adapter honors) — and, where the harness materializes native config from fixed files, a `templates/` directory. Template-propagation and conversion behavior is declared in `lib/propagation-manifest.yaml`. Two adapters carry a module beyond that set. `qwen_code/context_setting.py` puts back a `context.fileName` value an earlier install wrote over, when a backup proves it; `qwen_code/install.py` and `qwen_code/uninstall.py` call it. `open_claw/rules_file.py` writes the Apothem rules file, `apothem/AGENTS.md`, into each OpenClaw workspace the install finds and registers it with OpenClaw's `bootstrap-extra-files` hook; `open_claw/install.py` and `open_claw/uninstall.py` call it. The adapter subpackages have no README of their own, so this section is their file index. The install driver every adapter delegates to is the [`_shared/`](_shared/) package, which has its own README.

## The twenty harnesses

| Harness | Native config target | Shape |
|---------|----------------------|-------|
| `claude_code` | In `$CLAUDE_CONFIG_DIR` (default `~/.claude/`): `settings.json`, `CLAUDE.md` (one managed block), `rules/`, plus `.apothem/support/{templates,hooks,conformity,schemas,statuslines}/` | Native Claude Code adapter. `plugin.py` writes the Apothem plugin (skills, commands as skills, agents, output styles) into the install's data home and registers it as a local plugin marketplace, so `apothem install` and a plugin manager install give Claude Code the same `/apothem:<name>` surface. |
| `antigravity` | `~/.gemini/GEMINI.md` plus `~/.gemini/config/plugins/apothem/` | Antigravity plugin adapter; the plugin folder is shared by the CLI, App and IDE (no materializer). |
| `cline` | `~/.cline/rules/apothem-rules.md` (under `CLINE_DIR` when set), `~/.agents/skills/`, `~/.config/apothem/{rules,templates,agents}/` | User-scope manifest adapter; one always-active global rules file; skills (commands wrapped as skills) in the shared user-level folder; agents as reference files under `~/.config/apothem/agents/`; no hooks. |
| `codex` | `~/.codex/AGENTS.md`, `~/.codex/hooks.json`, `~/.codex/hooks/`, `~/.codex/agents/*.toml`, `~/.agents/skills/`, `~/.config/apothem/{rules,templates}/` | Native Codex adapter; does not write `config.toml`. |
| `deepseek_harness` | `$DSH_HOME/AGENTS.md` (default `~/.dsh/AGENTS.md`), `$DSH_HOME/.apothem/support/{agents,hooks}/`, `~/.agents/skills/`, `~/.config/apothem/{rules,templates}/` | User-scope manifest adapter for a developer preview; skills (commands wrapped as skills) in the shared user-level folder; helper definitions and hook scripts as reference material, because DeepSeek Harness defines subagents, commands and hooks in plugin code; does not write `cordis.patch.yml`. |
| `gemini_cli` | `<project>/GEMINI.md` plus `<project>/.gemini/{commands,skills,agents}/` and `<project>/.gemini/.apothem/support/` | Project-scope manifest adapter with TOML command conversion. |
| `github_copilot` | `<project>/.github/copilot-instructions.md`, `<project>/.github/agents/`, `<project>/.github/hooks/apothem.json`, `<project>/.apothem/support/github-copilot/hooks/`, `~/.agents/skills/`, `~/.config/apothem/{rules,templates}/` | Project-scope manifest adapter; agents as Copilot custom agents (`.agent.md`) in the project; skills (commands wrapped as skills) in the shared user-level folder. |
| `grok_build` | `<project>/.cursor/rules/apothem-rules.mdc`, `<project>/.cursor/agents/`, `<project>/.grok/agents/`, `<project>/.cursor/hooks.json`, `<project>/.apothem/support/grok-build/hooks/`, `~/.agents/skills/`, `~/.config/apothem/{rules,templates}/` | Project-scope manifest adapter; one rules file and one hook file that the Grok Build desktop and terminal apps both read; agents as subagents in each app's project folder; skills (commands wrapped as skills) in the shared user-level folder. |
| `hermes` | In `$HERMES_HOME` (default `~/.hermes/`, on Windows `%LOCALAPPDATA%\hermes`): `config.yaml` plus `.apothem/support/` | Materializer (native MCP via `mcp_servers`; support skills listed under `skills.external_dirs`, the disciplines skill under `skills.auto_load`); support cohorts under `.apothem/support/`. |
| `kimi_code` | `<project>/AGENTS.md`, `<project>/.kimi-code/skills/`, `<project>/.kimi-code/agents/`, plus `<project>/.kimi-code/.apothem/support/` | Project-scope manifest adapter; native skills (commands wrapped as skills); agents as Kimi Code sub-agents in the project; native agent memory. |
| `muse_code` | `<project>/.agents/AGENTS.md`, `~/.agents/skills/`, `~/.config/apothem/{rules,templates}/` | Project-scope manifest adapter; the managed block goes in `.agents/AGENTS.md`, which Muse Code reads when the project has no `AGENTS.md` or `CLAUDE.md` (the install warns when one hides the block); skills (commands wrapped as skills) in the shared user-level folder; no agents, hooks or MCP. |
| `open_claw` | `~/.openclaw/openclaw.json`, `<workspace>/apothem/AGENTS.md` in each OpenClaw workspace the install finds, plus `~/.openclaw/.apothem/support/` | Materializer (support skills listed under `skills.load.extraDirs`; the workspace rules file registered under `hooks.internal.entries.bootstrap-extra-files`; no allowlist or MCP keys authored); support cohorts under `~/.openclaw/.apothem/support/`. |
| `opencode` | `~/.config/opencode/opencode.json`, `commands/`, `skills/`, `agents/`, `.apothem/support/` | Materializer plus native commands, skills, and agents. |
| `qwen_code` | `~/.qwen/settings.json`, `~/.qwen/QWEN.md`, `commands/`, `skills/`, `agents/`, `.apothem/support/` | Materializer plus native hooks, commands, skills, agents, context anchor, and support cohorts. |
| `windsurf` | `<project>/.devin/rules/apothem-rules.md`, `<project>/.devin/agents/`, `<project>/.devin/config.local.json`, `<project>/.apothem/support/windsurf/hooks/`, `~/.agents/skills/`, `~/.config/apothem/{rules,templates}/` | Project-scope manifest adapter (Devin Desktop preferred surface; `.windsurf/rules/` fallback); nine agents as Devin Local subagents in the project (the three that need web tools are held back); skills (commands wrapped as skills) in the shared user-level folder. |
| `codebuddy` | `<project>/.codebuddy/rules/apothem-rules.md`, `<project>/.codebuddy/agents/`, `<project>/.codebuddy/settings.local.json`, `<project>/.apothem/support/hooks/`, `~/.codebuddy/skills/`, `~/.config/apothem/{rules,templates}/` | Project-scope manifest adapter; agents as CodeBuddy subagents in the project; skills (commands wrapped as skills) in CodeBuddy's own user-level folder. |
| `kiro` | `<project>/.kiro/steering/apothem-rules.md`, `<project>/.kiro/agents/`, `<project>/.kiro/hooks/apothem.json`, `<project>/.apothem/support/kiro/hooks/`, `~/.kiro/skills/`, `~/.config/apothem/{rules,templates}/` | Project-scope manifest adapter; agents as Kiro custom agents (Markdown, IDE 1.0 and CLI V3) in the project; skills (commands wrapped as skills) in Kiro's own user-level folder. |
| `trae` | `<project>/.trae/rules/apothem-rules.md`, `<project>/.trae/agents/`, `~/.trae/skills/`, `~/.config/apothem/{rules,templates}/` | Project-scope manifest adapter; agents as Trae subagents in the project; skills (commands wrapped as skills) in Trae's own user-level folder. |
| `zed` | `<project>/.rules`, `~/.agents/skills/`, `~/.config/apothem/{rules,templates}/` | Project-scope manifest adapter; flat project-root file; skills (commands wrapped as skills) in the shared user-level folder. |
| `glm` | `<project>/.apothem/providers/glm.toml` | Project-scope provider adapter (GLM / Z.ai model backend; TOML config only). |

## What every pin shares

A `STANDARD-CONVENTION-PIN.md` links here instead of repeating these statements. A pin whose harness differs states its own.

- **Long context (`Status: profile-managed`).** A full `/plan-execute` run stays continuous because its state is in `.apothem/plans/`: the session is compacted or restarted at a phase boundary, and the next one restores from those files (`rules/context-management.md`). Compaction itself stays with the harness: where the vendor documents an automatic one the pin names it, and Apothem never changes its setting. The pin claims no context size.
- **Layered context.** `capabilities.yml` declares it under `layered_context_surface`. The pin claims no vendor hierarchy beyond the files the adapter documents.
- **LSP symbol navigation.** `tracked-gap` until a plugin or tool surface the vendor documents is pinned.
- **Hook learning.** A finding that recurs becomes a change to a rule, skill, hook or page through the cycle of `rules/persistent-conventions-vigilance.md`. A hook that passes stays silent.

## Recommended-option marker

Apothem marks the option it recommends with the literal ` (Recommended)` at the end of the option label (`rules/interactive-questions-canonical-shapes.md` §2.1). No adapter claims a built-in widget for it.

| Harness | Marker |
|---------|--------|
| `glm` | Not applicable: a model backend shows no options. |
| Every other harness | Plain text; the adapter writes the label as authored. |

## Conventions

- Adapters consume their propagation contract from `lib/propagation-manifest.yaml` when they copy or convert shared cohorts.
- Every adapter has an entry in `lib/harness-presence.yaml` naming how `install` finds its tool (command on `PATH`, then its own configuration folder), each value copied from the adapter's `STANDARD-CONVENTION-PIN.md`; `tests/unit/test_harness_presence_data.py` fails when the entry is missing or names something the pin does not.
- Registry rows are the source of truth for the exact twenty public IDs, package keys, adapter entry points, docs pages, test fixtures, package-data keys, target declarations, and capability states.
- The `~/.gemini/` user-scope home namespace belongs to the `antigravity` adapter; the `gemini_cli` adapter is project-scope and writes only under the user-supplied `--project <path>` root, so the two never collide on the shared Gemini home.
- Project-scope adapters (`gemini_cli`, `github_copilot`, `grok_build`, `kimi_code`, `muse_code`, `windsurf`, `codebuddy`, `kiro`, `trae`, `zed`, `glm`) opt in via `requires_project = True`; `output_path` is a display-only sentinel and the concrete target resolves per-invocation through `resolve_output_path(project)`. The CLI rejects any lifecycle invocation that omits `--project <path>`, and `is_installed` / `verify` return `False` when no project is supplied.
- The shared install driver validates every manifest source and target before writing, reports created/updated/unchanged/skipped/warning/error outcomes, supports dry-run, and projects unsupported or discovery-pending registry capability cells as warnings.
- Existing matching targets are backed up before replacement. Shared discovery directories are merged child-by-child so unrelated user-authored entries survive Apothem updates, and unchanged generated content is left untouched.
- `~/.claude/CLAUDE.md` stays operator-owned. The `claude_code` adapter writes one sentinel-delimited Apothem block into it (the profile projection plus a section naming the support files) and preserves every line outside the sentinels; the rest of the governance reaches that harness through the propagated `rules/` tree and the `SessionStart` hook.
- Rule activation is read from two source fields, `alwaysApply` and `pathFilter`. Five rules are always-on (the four core rules and the rule index); every other rule carries a path filter. `claude_code` writes `pathFilter` as `paths:` (a list of `**` alone would scope nothing, so no rule uses one) and drops the `## Bindings` section from each rule copy; `antigravity` maps the fields to `trigger: always_on` or `glob`; `opencode` lists the always-on rules in `instructions`. The copy-only adapters load no rule at launch, so the rule index and the sentence that points at it are how a session finds a rule.
- An operator-owned `write_text` manifest entry that targets a plain-text file (not `.json`, `.yaml`, or `.yml`) is deleted on uninstall only when Apothem created it and it still has the SHA-256 the install record holds, or the text of the current template. Such a template MUST carry no `${...}` path token; `tests/unit/test_plain_template_removal.py` checks it.
- No install writes a command or skill under a name the harness uses for its own command or skill. `lib/harness_builtin_names.py` lists those names per harness, each list with the vendor pages it was read from; every manifest entry whose source is `commands/` or `skills/` leaves out the names `apothem.lib.harness_builtin_names.reserved_names` returns, in the install, the dry-run preview, `verify` and the user-level report. A user-level folder several installs write leaves out the names of every one of those harnesses, so each writes the same folders. Namespaced plugin and extension forms (the Claude Code plugin's `/apothem:<name>`) are not affected.
- What a harness calls its effort, planning, model-choice and subagent-model controls is one row in `lib/harness_model_controls.py`, with the page and the day it was read; the pin names the evidence. The managed profile block shows the row, and `tests/unit/test_harness_model_controls.py` holds the model-routing docs page to it.
- An install or update removes each command, skill, subagent, rule or support file the last install recorded and this one does not write, and an uninstall removes it too, each only while it still is what the record says Apothem wrote; a file of the same name that the record does not list, or that the user changed, stays (`_shared/install_driver_retire.py`).
- The `codex` adapter resolves the harness home through the `CODEX_HOME` environment variable, defaulting to the user-scope root when the variable is unset.
- The `claude_code` and `hermes` adapters resolve theirs through `CLAUDE_CONFIG_DIR` (`lib/claude_config_dir.py`) and `HERMES_HOME` (`lib/hermes_home.py`, with a default per platform). Every install names the folder and what set it. `claude_code` leaves an install in another folder in place and names it in an advisory. An install refuses a root that is the home, a folder above it or a drive root (`refuse_wide_root`), and both adapters warn about a relative value.
- A manifest target spelled `${USER_HOME}/...` is a user-level folder: it sits in the user home whatever the install root is. `codex`, `cline` and the rules-file adapters (`github_copilot`, `grok_build`, `muse_code`, `windsurf`, `zed`, `codebuddy`, `kiro`, `trae`) write their skills and the rules and templates corpus there (`cline` also writes `~/.config/apothem/agents/`), ahead of their own instruction file, so a failure writing the home aborts the install before the project changes. Every install that names a folder writes the same bytes, and the install ledger counts the installs that hold it: an uninstall removes a folder only when no other install still lists it.

## Related

- [`_shared/`](_shared/) — the shared install driver package every adapter's `install.py` delegates to, with the merge, backup, rollback and retention code behind it.
- [`lib/harness_materializer.py`](../lib/harness_materializer.py) — shared building blocks for the single-file materializers.
- [`lib/harness_protocol.py`](../lib/harness_protocol.py) — the `HarnessAdapter` Protocol contract, defined in the foundation layer and re-exported here.
- [`lib/harness_registry.py`](../lib/harness_registry.py) — central exact-twenty registry and adapter contract metadata.
- [`lib/propagation-manifest.yaml`](../lib/propagation-manifest.yaml) — the propagation contract consumed by manifest-driven adapters.
