# Apothem — Codex and Grok Build plugin

This directory is the **Codex plugin distribution surface** for Apothem,
installed through Codex's native marketplace:

```text
codex plugin marketplace add ahmed-g-gad/apothem --sparse .agents/plugins --sparse plugins/apothem
codex plugin add apothem@apothem
```

The two `--sparse` paths fetch only the marketplace listing and the plugin,
not the whole repository; a full clone can run past Codex's 30-second clone
limit on a slow disk, such as a Windows drive under WSL.

Grok Build reads the same folder. Its desktop app finds it through
[`.cursor-plugin/marketplace.json`](../../.cursor-plugin/marketplace.json) at the
repository root, and its terminal app through
[`.grok-plugin/marketplace.json`](../../.grok-plugin/marketplace.json). The plugin needs no settings. Ask the agent to install, check,
update or remove Apothem, and its skill runs the matching command.

It is a hand-authored bootstrap, not authoritative source. What lives here:

| Path | Holds |
| ---- | ----- |
| `plugin.json` | The Codex plugin manifest, at the location Codex documents for a new package: a root `plugin.json` that declares the Agent Plugins 1.0.0 schema and carries the name, version, description, author, homepage, repository, license, and keywords. It names no skills path, because Codex discovers `skills/` from the plugin root. Its `version` is held in lockstep with `apothem.__version__` by `tests/unit/test_manifest_version_sync.py`. |
| `.codex-plugin/plugin.json` | The compatibility fallback, for Codex builds that read only this older manifest location. Codex documents it as still supported, with the root manifest canonical for identity; the fallback supplies only OpenAI-specific settings, and only when the root manifest has no `extensions.com.openai` object. It keeps the `skills` path the older layout needs, and its `interface` block gives Codex the plugin card: the display name `Apothem`, a short description, the developer, the website, the brand color and the logo. Its `version` is held in lockstep with the root manifest by the same test. |
| `.cursor-plugin/plugin.json` | The Grok Build manifest: name, version, description, author, logo and the skills folder. The same test keeps its `version` in step. |
| `assets/logo.png` | The 512 px plugin logo named by `interface.logo`, `interface.composerIcon` and Grok Build's `logo`: the Apothem mark on an opaque dark tile, so it reads on light and dark themes. `scripts/dev/rebuild-assets-resvg.py` renders it from `assets/src/apple-touch.svg`; do not edit it by hand. |
| `skills/apothem/SKILL.md` | The Apothem entry skill both tools load. |
| `README.md` | This file. |

The marketplace entry that points Codex at this directory is
[`.agents/plugins/marketplace.json`](../../.agents/plugins/marketplace.json).

## Manifest rules

`tests/unit/test_codex_plugin_manifest.py` checks each rule below.

- The root `plugin.json` MUST stay inside the schema's property set
  (`$schema`, `name`, `version`, `description`, `author`, `homepage`,
  `repository`, `license`, `keywords`, `extensions`). The schema sets
  `additionalProperties: false`, so a `skills` key there is invalid.
- The root `plugin.json` MUST NOT gain an `extensions.com.openai` object while
  the fallback stays: that object replaces the whole fallback overlay, and the
  two are not merged. Retire the fallback and this rule together.
- Neither manifest MAY declare custom agents. Codex documents no agents
  component for plugins, and the upstream request to add one is still open.
  Apothem agents reach Codex as `~/.codex/agents/*.toml` through
  `apothem install --harness codex`.
- The marketplace entry MUST carry a `policy` block. Codex tells authors to
  always include `policy.installation` (`AVAILABLE`, `INSTALLED_BY_DEFAULT`, or
  `NOT_AVAILABLE`) and `policy.authentication` (`ON_INSTALL` or `ON_USE`) on each
  entry. The entry sets the defaults Codex documents for a new entry,
  `AVAILABLE` and `ON_INSTALL`.
- The fallback's `interface` block MUST name `Apothem` as its display name,
  and its `logo` and `composerIcon` paths MUST start with `./` and resolve to a
  PNG inside this directory. Its `shortDescription` MUST stay within 30
  characters and its `longDescription` within 4,000, and `capabilities` MUST be
  present, `[]` when there is none: OpenAI's directory asks for all three.
- The fallback MUST set `requires_local_executor` to `true` at the top level,
  because the skill runs a command on the user's computer.
- This bundle ships a skill and its logo and nothing else. Codex plugins can
  also carry an `mcp.json` and hooks; a plugin that carries lifecycle hooks is not
  eligible for the public plugin directory, and installing it does not trust its
  hooks.

<!-- TODO(clarify): The Codex changelog gives no release for when a root
plugin.json became readable, so the fallback is kept on the strength of "still
supported" rather than a known minimum Codex version. Name that version, then
decide whether to retire .codex-plugin/plugin.json. -->

**Do not edit behavior here.** Everything Apothem ships is authored once under
[`src/apothem/`](../../src/apothem) and converted to each tool's native surface
at install / materialize time — see the Repository Layout section of the
[contributor guide](../../CONTRIBUTING.md). To change what a shipped skill does,
edit its source under `src/apothem/skills/`. The `apothem` entry skill has no
source there: `skills/apothem/SKILL.md` is hand-authored and is edited directly
in this directory.
