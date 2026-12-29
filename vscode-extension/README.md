# Apothem for VS Code

Install and manage the **Apothem** shared profile for **VS Code** and
**GitHub Copilot** from your editor.
One profile is written into the editor's own configuration files
(`.github/copilot-instructions.md` and the other files Apothem manages).

This extension is a thin convenience layer: every command runs the Apothem
engine itself and never duplicates engine logic. By default that is the engine
release pinned to this extension's version; set your own runner (see
[Requirements](#requirements)) to use a different one.

## Commands

Open the Command Palette (`Ctrl+Shift+P` / `Cmd+Shift+P`) and run:

| Command | Action |
|---|---|
| **Apothem: Install in this workspace** | Materialize the shared profile into this workspace |
| **Apothem: Verify** | Check the installed configuration against the profile |
| **Apothem: Update** | Refresh the workspace to the current profile |
| **Apothem: Uninstall** | Remove the materialized configuration |
| **Apothem: Doctor** | Diagnose the environment and report a next step |

Install, Verify, Update and Uninstall ask which harness to act on. The list
starts with this editor's own harness (GitHub Copilot in VS Code, Grok Build, or
`windsurf` in Devin Desktop and Windsurf); **Other harness…** takes any harness
name, and **all** acts on every supported harness, including files in your home
directory. Each command runs as a task in the terminal panel, with the workspace
folder as `--project`.

## Requirements

The extension drives the Apothem engine through the npm shim by default
(`npx @ahmed-g-gad/apothem@3.0.0`). The shim needs Node.js 18 or later and
Python 3.10 or later on the `PATH`, and Python must be able to import the
`click` and `rich` packages. To run from a
local checkout instead, set **`apothem.runner`** in your user Settings (for
example, `python -m apothem`). The setting is machine-scoped: a workspace's
`.vscode/settings.json` cannot change it. The runner is split on spaces into a
program and its arguments, and every argument is passed quoted, never as shell
text.

The extension is disabled in Restricted Mode and runs only in a trusted
workspace.

## Links

- Documentation: <https://apothem.ahmedgad.com/>
- Source and issues: <https://github.com/ahmed-g-gad/apothem>

The extension is published on the Visual Studio Marketplace as
`ahmed-g-gad.apothem-vscode`. In VS Code, install it from the Extensions view, or
run `code --install-extension ahmed-g-gad.apothem-vscode`. Devin Desktop and other
editors with an extension gallery of their own do not list it there; use the file below.

It is also distributed as the signed `apothem.vsix` that the release workflow
attaches to each new GitHub Release (or built from a checkout with the vsce locked in
`tools/vsce/`, which needs Node.js 22 or later: run
`npm ci --prefix tools/vsce --ignore-scripts` at the repository root, then
`../tools/vsce/node_modules/.bin/vsce package --no-dependencies --out apothem.vsix` in this
folder) — install with
`code --install-extension apothem.vsix`, or the editor's *Install from VSIX…*
command. It installs across the VS Code family and manages the
GitHub Copilot instruction surface.
