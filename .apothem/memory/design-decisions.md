---
name: design-decisions
description: Choices the maintainer has made about adapters, installers and behavior; do not reopen them without new facts
metadata:
  type: project
---

# Design decisions

- **Harness adapters.** An adapter is removed only when its vendor retires the tool. Grok Build keeps the `.cursor/`
  paths its vendor uses. GLM installs only when it is named. An install skips a harness whose tool is absent.
- **Built-in commands.** An Apothem command, `/plan` included, never replaces a harness's own command. It may wrap it.
- **OpenCode 1 and 2** (2026-12-26). One configuration in the version 1 shape serves both lines, because version 2
  translates it. Switch to version 2 output when the vendor sets a removal date for the translation, or when the
  `opencode-ai` package moves to version 2.
- **OpenClaw rules** (2026-11-07). The install writes an Apothem-owned file named `AGENTS.md` in each agent workspace
  and registers it through the `bootstrap-extra-files` hook. It never edits the agent's own `AGENTS.md`.
- **Publisher.** Listings, manifests and pages name Ahmed G. Gad. Apothem is only the product name. `PLUGIN_AUTHOR`
  in `src/apothem/lib/plugin_tree.py` is the source.
- **Installer trust.** Installers require a tag signed with the maintainer's key and a cosign certificate whose source
  commit equals the tag's commit.
- **Install records.** A record counts only when its folder exists and holds Apothem files. Uninstall acts only on
  the folder it is given, which may be one that has since been deleted.
- **No notes about earlier versions** (2026-12-27). Text, redirects, changelog lines and harness pins state what holds
  now. General text on how to update, roll back and uninstall stays.
- **Defaults.** Learning from past sessions is off. Software-only tools stay. The assistant restates the request.
  An install turns off AI credit lines where the harness has such a setting. On Windows without Git Bash, the plugin
  lets tool calls continue.
- **Merging.** `main` does not require an up-to-date branch; the maintainer chose speed.
