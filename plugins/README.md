# Plugin distribution surfaces

One subdirectory per plugin package. None is
authoritative source: they are distribution wrappers around the engine and
catalog in [`src/apothem/`](../src/apothem/). Edit the source, not these trees.

| Directory | Host | Manifest | Assembly |
|-----------|------|----------|----------|
| [`apothem/`](apothem/) | Codex, Grok Build | `plugin.json` (root), with a `.codex-plugin/plugin.json` compatibility fallback; `.cursor-plugin/plugin.json` for Grok Build | Hand-authored. Codex plugins can bundle skills, an `mcp.json`, hooks, and assets, and Codex documents no custom-agents component for plugins; this directory is a thin bootstrap of one skill plus its manifests. |
| [`claude-code/`](claude-code/) | Claude Code, Claude Cowork; Copilot CLI reads this format too, but `apothem install` is the route there | `.claude-plugin/plugin.json` | **Generated.** Run `python scripts/dev/assemble_plugin_tree.py`; never edit by hand. |
| [`claude-directory/`](claude-directory/) | Claude's plugin directory | `.claude-plugin/plugin.json` | **Generated** by the same script, from the lists in [`scripts/dev/directory_edition.py`](../scripts/dev/directory_edition.py). |

## Why `claude-code/` is committed rather than built at release

The repository root is not a shippable plugin package. Cowork caps a plugin
package at 5,000 files and this repository carries over 9,000 — `site/` and
`tests/` alone are about 70% of it, and neither is plugin content. Plugin packages
have no exclusion mechanism (no `.pluginignore`, no `exclude` manifest field),
so the only way to ship a package that fits is to give the plugin a root holding
plugin content and nothing else.

A git-source marketplace resolves a plugin's `source` against a clone of the
repository, so that root has to exist in the repository at the ref being
installed. Building it at release time would leave `main` unable to serve the
marketplace. Hence: assembled by
[`scripts/dev/assemble_plugin_tree.py`](../scripts/dev/assemble_plugin_tree.py)
from `apothem.lib.plugin_tree`, committed, and held to the generator by a CI
drift gate plus `tests/unit/test_plugin_tree.py`.

Claude Code itself never surfaced the problem: it clones a marketplace locally
and applies no file cap, so `"source": "./"` installed there and failed only in
Cowork.

## Why `claude-directory/` is a folder of its own

Claude's plugin directory takes hooks, scripts and tool grants beyond reading and
searching only from an organization it has verified, and its policy refuses some
subjects: making video and audio, moving chat Projects, and reading the memory
Claude keeps. This edition leaves those out, together with the engine that sets up
other tools, and holds everything else, each file derived from its one source. Both
packages are named `apothem`. Only `claude-code/` is in this repository's
marketplace.

The directory ties a listing to its folder, so do not rename `claude-directory/`.
To leave something out, name it with its reason in `LEFT_OUT`;
[`check_directory_rules.py`](../scripts/dev/check_directory_rules.py) fails when the
result breaks a limit or a rule of the directory.

## Working in this folder

Never hand-edit `claude-code/` or `claude-directory/`. The first holds a full copy
of the engine under `lib/apothem/`. After changing any file under `src/apothem/`,
code included, regenerate and commit the result in the same change-set:

```bash
python scripts/dev/assemble_plugin_tree.py
```

The manifest `version` comes from `pyproject.toml`. Claude Code keeps an
installed plugin on its cached copy until that string changes, so any change to
`claude-code/` after a release must ship under a new version:
[`scripts/release/check_plugin_version_bump.py`](../scripts/release/check_plugin_version_bump.py)
fails CI when the package differs from the last release tag under the same
version, and
[`scripts/release/bump_version.py`](../scripts/release/bump_version.py) moves
every version anchor at once.

Verify before handoff — the first command fails on drift or a broken
directory rule, the others on a malformed manifest:

```bash
python scripts/dev/assemble_plugin_tree.py --check
```

```bash
claude plugin validate plugins/claude-code
claude plugin validate plugins/claude-directory
```
