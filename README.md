<p align="center">
  <a href="https://github.com/ahmed-g-gad/apothem/blob/main/assets/DESIGN-SYSTEM.md">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ahmed-g-gad/apothem/main/assets/logo-dark.svg">
      <img src="https://raw.githubusercontent.com/ahmed-g-gad/apothem/main/assets/logo.svg" alt="Apothem — a hexagon with its apothem distance marked in emerald" width="140" height="140">
    </picture>
  </a>
</p>

<h1 align="center">Apothem</h1>

<p align="center">
  <em>one profile, every harness</em>
</p>

<p align="center">
  <a href="https://github.com/ahmed-g-gad/apothem/releases"><img alt="Release" src="https://img.shields.io/endpoint?url=https%3A%2F%2Fapothem.ahmedgad.com%2Fbadges%2Frelease.json"></a>
  <a href="https://github.com/ahmed-g-gad/apothem/actions/workflows/ci.yml"><img alt="Build" src="https://github.com/ahmed-g-gad/apothem/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/ahmed-g-gad/apothem/blob/main/LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-0F172A"></a>
  <a href="https://www.npmjs.com/package/@ahmed-g-gad/apothem"><img alt="npm version" src="https://img.shields.io/npm/v/%40ahmed-g-gad%2Fapothem?color=10B981&label=npm"></a>
  <a href="https://github.com/ahmed-g-gad/apothem/blob/main/pyproject.toml"><img alt="Coverage gate ≥80%" src="https://img.shields.io/badge/coverage%20gate-%E2%89%A580%25-2563EB"></a>
  <a href="https://securityscorecards.dev/viewer/?uri=github.com/Ahmed-G-Gad/apothem"><img alt="OpenSSF Scorecard" src="https://api.securityscorecards.dev/projects/github.com/Ahmed-G-Gad/apothem/badge"></a>
  <a href="https://www.bestpractices.dev/projects/16427"><img alt="OpenSSF Best Practices" src="https://www.bestpractices.dev/projects/16427/badge"></a>
  <a href="https://github.com/ahmed-g-gad/apothem/issues"><img alt="Feedback: GitHub issues" src="https://img.shields.io/badge/feedback-GitHub%20issues-7C3AED"></a>
  <a href="https://apothem.ahmedgad.com/"><img alt="Documentation" src="https://img.shields.io/badge/docs-Fumadocs-0F172A"></a>
  <a href="https://www.npmjs.com/package/@ahmed-g-gad/apothem"><img alt="npm downloads" src="https://img.shields.io/npm/dm/%40ahmed-g-gad%2Fapothem?color=10B981&label=downloads"></a>
</p>

<p align="center">
  <a href="https://github.com/ahmed-g-gad/apothem#why-apothem">Why Apothem</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/ahmed-g-gad/apothem#quick-start">Quick Start</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/ahmed-g-gad/apothem#install">Install</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/ahmed-g-gad/apothem#supported-harnesses">Supported harnesses</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/ahmed-g-gad/apothem#updating">Updating</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/ahmed-g-gad/apothem#uninstalling">Uninstalling</a>
  &nbsp;·&nbsp;
  <a href="https://apothem.ahmedgad.com/">Documentation</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/ahmed-g-gad/apothem/blob/main/CHANGELOG.md">Changelog</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/ahmed-g-gad/apothem/blob/main/CONTRIBUTING.md">Contributing</a>
  &nbsp;·&nbsp;
  <a href="https://apothem.ahmedgad.com/docs/community/">Community</a>
</p>

---

<p align="center">
  <a href="https://apothem.ahmedgad.com/docs/architecture/">
    <img alt="Apothem project preview with the hexagon apothem mark and product summary" src="https://raw.githubusercontent.com/ahmed-g-gad/apothem/main/assets/social-preview.svg" width="900">
  </a>
</p>

**Apothem keeps one copy of the rules, skills, commands and hooks you give your coding assistants, and writes it into the configuration of every one you use.** You edit one profile. One command updates each tool, in the format that tool reads. It supports twenty tools, called *harnesses* here: Claude Code, Codex, GitHub Copilot, Gemini CLI, OpenCode and [fifteen more](#supported-harnesses).

## Why Apothem

**It fits you if** you use two or more of these tools, or one tool on several machines, and want the same setup everywhere without copying files by hand. **You do not need it** for one tool and a few rules: that tool's own configuration file is enough.

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-12-22 %%
%% provenance: README.md §Why Apothem — one profile written to each tool's own files %%
%% cross-reference: src/apothem/lib/harness_registry_data.py (the authoritative adapter registry) %%
graph LR
    P["your profile<br/>~/.config/apothem/profile.yaml"] --> A["apothem install"]
    S["Apothem's rules, skills, subagents,<br/>commands, hooks and templates"] --> A
    A --> C["~/.claude/<br/>Claude Code"]
    A --> X["~/.codex/<br/>Codex"]
    A --> G["project .github/<br/>GitHub Copilot"]
    A --> M["… seventeen more"]
```

If you see code above instead of a diagram, the [architecture overview](https://apothem.ahmedgad.com/docs/architecture/) draws the same flow.

- **Each tool gets its own format.** Rules, skills, subagents, commands, hooks, output styles, status lines and templates are converted to what the tool reads, or put in an Apothem folder when it has no matching feature. The [harness registry](https://apothem.ahmedgad.com/docs/reference/harness-registry/) shows what reaches which tool. MCP servers from your profile go into the configuration of Hermes, OpenCode and Qwen Code only ([MCP servers](https://apothem.ahmedgad.com/docs/reference/mcp/)).
- **You can look first, and undo.** `apothem diff --harness <name>` shows every pending change. Files are backed up to `~/.apothem/backups/` before they are replaced, `apothem rollback` restores them, and `apothem uninstall` removes only what Apothem wrote.
- **You can prove it is right.** `apothem verify --harness <name>` checks that the files are in place and valid. Add `--profile <path>` to check that they still match your profile, and `--json` for a script.
- **For any field, not only software.** The rules and the planning and research commands serve a study, a manuscript, a course, a design or an event as well as a code base: a plan's steps, checks and evidence follow the kind of work. Tools for one field, such as a lab instrument or a court database, come from other plugins and MCP servers beside Apothem.
- **Commands for larger work.** `/plan` takes a task from a written spec to checked code, `/research` takes a question to a reviewed paper, and `/audit` runs nine reviews, from security to accessibility. `/elevate --scope security` finds, fixes and re-checks. Plans are files in your project (`.apothem/plans/`), so [another session or account can continue them](https://apothem.ahmedgad.com/docs/concepts/resumable-planning/), and so can another machine once you copy that folder there.
- **A model and effort level for each task.** Name the model you want for quick, everyday and hard work in your profile, and Apothem picks one, and an effort level, per task. The rule is on by default and keeps the tool's own model until you name yours; see [Model routing](https://apothem.ahmedgad.com/docs/reference/model-routing/).
- **Your standing instructions everywhere.** Save the text you keep in a chat app once, and each tool gets it in the file it reads, fitted to that tool (Muse Code is told where your file is); see [Personal instructions](https://apothem.ahmedgad.com/docs/reference/personal-instructions/).
- **Memory between sessions.** Confirmed conventions are kept in files. The loop that learns new ones is off until you turn it on.
- **Releases you can check.** Releases come with a signed tag, Sigstore signatures, SHA-256 checksums, SLSA-3 build provenance and a CycloneDX SBOM. The npm package carries npm provenance.

**How it compares.** File managers such as chezmoi and GNU Stow place or template files but do not translate one source into each tool's own format. [rulesync](https://github.com/dyoshikawa/rulesync) does, and reaches more tools. Choose Apothem for what comes with the sync: a checked, reversible install, the planning, research and audit commands, and a [conformity gate](https://apothem.ahmedgad.com/docs/usage/conformity-gate/) that tests the files themselves. See the [full comparison](https://apothem.ahmedgad.com/docs/comparison/).

## Quick Start

You need [Node.js](https://nodejs.org/) 18 or newer, and Python 3.10 or newer with the `click` and `rich` packages (`python3 -m pip install click rich`).

```shell
npx @ahmed-g-gad/apothem quickstart --harness claude-code --yes
npx @ahmed-g-gad/apothem verify --harness claude-code
```

The first line creates a profile if you have none and installs one harness. The second confirms that it worked. Then:

1. **Use your own tool.** Replace `claude-code` with a name from the [table below](#supported-harnesses). For a tool with the scope *Project*, run both lines in your project folder and add `--project .`. Without `--harness` and `--yes`, `quickstart` asks which tool you want; `--harness all` sets up every supported tool it finds.
2. **Make the profile yours.** It starts with a placeholder name and email. Run `npx @ahmed-g-gad/apothem profile edit`, then `npx @ahmed-g-gad/apothem update --harness claude-code`.

Apothem writes a tool's configuration only when it finds that tool on your machine; `--include-absent` turns the check off. Add `--dry-run` to `install` or `update` to see what would change.

## Install

`npx` is one of eight ways to install. All need Python 3.10 or newer and, except for the Claude Code plugin, the `click` and `rich` packages. Running one again is safe. The [installation page](https://apothem.ahmedgad.com/docs/install/) helps you choose, and covers prerequisites, [installer flags](https://apothem.ahmedgad.com/docs/install/#installer-flags), choosing a release and what to do when an install fails.

### 1 — Claude Code plugin

Inside Claude Code. Run `/plugin` to check that **apothem** is listed; `apothem verify` does not cover the plugin.

```text
/plugin marketplace add ahmed-g-gad/apothem
/plugin install apothem@apothem
```

The plugin loads no rules at launch and writes no permissions or `CLAUDE.md` block; [`apothem install` does all three](https://apothem.ahmedgad.com/docs/harnesses/claude-code/#what-each-install-path-writes). Use one of the two, not both.

### 2 — npx

Any harness, with no `apothem` command to keep up to date. Needs Node.js 18+. Put `npx @ahmed-g-gad/apothem` where the documentation says `apothem`.

```shell
npx @ahmed-g-gad/apothem --version
npx @ahmed-g-gad/apothem install --harness opencode

# the repository's current code instead of the published release
npx github:ahmed-g-gad/apothem install --harness claude-code
```

### 3 — One-shot installers

An `apothem` command from a release whose signature is checked. Needs `git` and `gpg`. Import the maintainer's key once, and check that its fingerprint reads `5C89 98F9 F241 7204 45D3  F28B 7039 6FED 9C63 4163`, as [SECURITY.md](https://github.com/ahmed-g-gad/apothem/blob/main/SECURITY.md#maintainer-signing-key) publishes it. The installer stops when a check fails.

```shell
# macOS, Linux, WSL
curl -fsSL https://github.com/ahmed-g-gad.gpg | gpg --import
gpg --fingerprint 70396FED9C634163
curl -fsSL https://apothem.ahmedgad.com/install.sh | sh
```

```powershell
# Windows PowerShell; git uses the gpg that ships with Git for Windows
& "$env:ProgramFiles\Git\bin\bash.exe" -c 'curl -fsSL https://github.com/ahmed-g-gad.gpg | gpg --import'
& "$env:ProgramFiles\Git\bin\bash.exe" -c 'gpg --fingerprint 70396FED9C634163'
irm https://apothem.ahmedgad.com/install.ps1 | iex
```

It installs Claude Code's configuration unless you set `APOTHEM_HARNESS`. Check it with `apothem verify --harness claude-code`.

### 4 — VS Code extension

One extension covers the editors of the VS Code family. Needs Node.js 18+.

```shell
code --install-extension ahmed-g-gad.apothem-vscode

# or from the file attached to each GitHub Release
code --install-extension apothem.vsix
```

Then run **Apothem: Install in this workspace** and **Apothem: Verify** from the command palette.

### 5 — Gemini CLI extension

The extension is an entry point; the second line writes the full configuration. Needs Node.js 18+. Gemini CLI support gets fixes only: if you are new, use [Antigravity](https://apothem.ahmedgad.com/docs/harnesses/antigravity/).

```shell
gemini extensions install https://github.com/ahmed-g-gad/apothem
npx @ahmed-g-gad/apothem install --harness gemini-cli --project .
npx @ahmed-g-gad/apothem verify --harness gemini-cli --project .
```

### 6 — Qwen Code extension

As with 5, run all three. When Qwen Code asks which plugin to install, choose `apothem`.

```shell
qwen extensions install ahmed-g-gad/apothem
npx @ahmed-g-gad/apothem install --harness qwen-code
npx @ahmed-g-gad/apothem verify --harness qwen-code
```

### 7 — Codex plugin

As with 5, run them all.

```shell
codex plugin marketplace add ahmed-g-gad/apothem --sparse .agents/plugins --sparse plugins/apothem
codex plugin add apothem@apothem
npx @ahmed-g-gad/apothem install --harness codex
npx @ahmed-g-gad/apothem verify --harness codex
```

### 8 — From a checkout

No Node.js needed. Run these from the checkout: `python -m` loads modules from the current folder first.

```shell
git clone https://github.com/ahmed-g-gad/apothem
cd apothem
PYTHONPATH=src python -m apothem install --harness claude-code
PYTHONPATH=src python -m apothem verify --harness claude-code
```

## Supported harnesses

*Home* installs into the tool's folder in your home, or the folder a variable such as `CLAUDE_CONFIG_DIR` names, and covers every project. *Project* installs into one project and needs `--project PATH`. Each name links to a page that lists the files Apothem writes.

| Harness | `--harness` name | Scope |
|---|---|---|
| [Antigravity](https://apothem.ahmedgad.com/docs/harnesses/antigravity/) | `antigravity` | Home |
| [Claude Code](https://apothem.ahmedgad.com/docs/harnesses/claude-code/) | `claude-code` | Home |
| [Cline](https://apothem.ahmedgad.com/docs/harnesses/cline/) | `cline` | Home |
| [CodeBuddy](https://apothem.ahmedgad.com/docs/harnesses/codebuddy/) | `codebuddy` | Project + shared |
| [Codex](https://apothem.ahmedgad.com/docs/harnesses/codex/) | `codex` | Home |
| [DeepSeek Harness](https://apothem.ahmedgad.com/docs/harnesses/deepseek-harness/) (developer preview) | `deepseek-harness` | Home |
| [Gemini CLI](https://apothem.ahmedgad.com/docs/harnesses/gemini-cli/) (legacy; new users pick Antigravity) | `gemini-cli` | Project |
| [GitHub Copilot](https://apothem.ahmedgad.com/docs/harnesses/github-copilot/) | `github-copilot` | Project + shared |
| [GLM (Z.ai)](https://apothem.ahmedgad.com/docs/harnesses/glm/) (a model provider; `--harness all` skips it) | `glm` | Project |
| [Grok Build](https://apothem.ahmedgad.com/docs/harnesses/grok-build/) | `grok-build` | Project + shared |
| [Hermes](https://apothem.ahmedgad.com/docs/harnesses/hermes/) | `hermes` | Home |
| [Kimi Code](https://apothem.ahmedgad.com/docs/harnesses/kimi-code/) | `kimi-code` | Project |
| [Kiro](https://apothem.ahmedgad.com/docs/harnesses/kiro/) | `kiro` | Project + shared |
| [Muse Code](https://apothem.ahmedgad.com/docs/harnesses/muse-code/) | `muse-code` | Project + shared |
| [Open-Claw](https://apothem.ahmedgad.com/docs/harnesses/open-claw/) | `open-claw` | Home |
| [OpenCode](https://apothem.ahmedgad.com/docs/harnesses/opencode/) | `opencode` | Home |
| [Qwen Code](https://apothem.ahmedgad.com/docs/harnesses/qwen-code/) | `qwen-code` | Home |
| [Trae](https://apothem.ahmedgad.com/docs/harnesses/trae/) | `trae` | Project + shared |
| [Windsurf](https://apothem.ahmedgad.com/docs/harnesses/windsurf/) (Devin Desktop) | `windsurf` | Project + shared |
| [Zed](https://apothem.ahmedgad.com/docs/harnesses/zed/) | `zed` | Project + shared |

*Shared* means that the skills, and the rules and templates they cite, go into folders in your home directory instead of your repository. One copy serves every project, and `apothem uninstall` keeps a folder while another install still uses it.

## Updating

> [!WARNING]
> **Updating from an earlier release? Save your backups first.** In earlier
> releases (the changelog names them), every `apothem install` and
> `apothem update` removed some folders that hold your own files (your
> Claude Code slash commands and hook scripts, Codex `.rules` files, and
> others), after copying them to `~/.apothem/backups/`. Most of those
> releases keep only the newest 10 backup sets per harness. Before you run
> Apothem again, copy `~/.apothem/backups/` somewhere else. The
> [changelog](https://apothem.ahmedgad.com/docs/changelog/#data-loss-in-earlier-releases-recover-your-files)
> lists every affected folder and the recovery steps.

First get the new release, the way you installed:

| You installed with | Do this |
|---|---|
| Claude Code plugin | Run `/plugin marketplace update apothem`, then update **apothem** in `/plugin` |
| npx | Nothing: it runs the published release |
| One-shot installer | Run the installer again |
| VS Code extension | Nothing: the editor updates it, unless you installed `apothem.vsix` by hand |
| Gemini CLI or Qwen Code extension, Codex plugin | Update it in that tool |
| Checkout | `git pull` |

Then refresh each tool's files, as you do after every profile change. With `all`, this also sets up a supported tool that you added since.

If Claude Code runs the plugin, do not use `all`: it would add a second copy of Apothem to Claude Code. Name each of your other tools instead, or stop here if you have none.

```shell
npx @ahmed-g-gad/apothem update --harness all --project . --dry-run
npx @ahmed-g-gad/apothem update --harness all --project .
```

[Updating](https://apothem.ahmedgad.com/docs/install/updating/) has the details. To update on a schedule, run these steps from cron, a systemd timer, launchd or Task Scheduler. After a one-shot install you can schedule `~/.apothem/scripts/installer/update.sh` (macOS, Linux) or `update.ps1` (Windows) instead, if that folder [is a git clone](https://apothem.ahmedgad.com/docs/install/updating/#update-an-installer-setup).

## Uninstalling

Remove the tools' configuration first, while you can still run Apothem:

```shell
npx @ahmed-g-gad/apothem uninstall --harness all --project .
```

It asks before it removes anything (`--yes` skips the question), removes only what Apothem wrote, and names each file it keeps. If it cannot finish, it says why and exits with a non-zero code; fix that and run it again. Your profile stays. [Uninstalling](https://apothem.ahmedgad.com/docs/install/uninstalling/) shows how to remove Apothem itself for each install method.

## Documentation

Everything is at [**apothem.ahmedgad.com**](https://apothem.ahmedgad.com/):

| Section | What you find there |
|---|---|
| [Get started](https://apothem.ahmedgad.com/docs/install/) | Install, quick start, updating, uninstalling, [troubleshooting](https://apothem.ahmedgad.com/docs/install/troubleshooting/) |
| [Daily use](https://apothem.ahmedgad.com/docs/usage/) | Writing rules, plans and hooks |
| [Commands for larger work](https://apothem.ahmedgad.com/docs/pipeline/) | The `/plan`, `/research` and audit commands |
| [CLI](https://apothem.ahmedgad.com/docs/cli-reference/) and [reference](https://apothem.ahmedgad.com/docs/reference/) | Every command, option, exit code and [profile field](https://apothem.ahmedgad.com/docs/reference/profile-fields/) |
| [Architecture](https://apothem.ahmedgad.com/docs/architecture/) | How the adapters and the self-contained runtime work |
| [Security](https://apothem.ahmedgad.com/docs/security/) | How releases are built, signed and checked |
| [Changelog](https://github.com/ahmed-g-gad/apothem/blob/main/CHANGELOG.md) | What changed in each release |

## Contributing

Open an issue or a discussion before you start a larger change, then follow [`CONTRIBUTING.md`](https://github.com/ahmed-g-gad/apothem/blob/main/CONTRIBUTING.md): each pull request carries its tests, documentation and changelog entry. To support another tool, use the [adapter guide](https://apothem.ahmedgad.com/docs/runbooks/new-harness-adapter-authoring/).

- Questions and ideas: [GitHub Discussions](https://github.com/ahmed-g-gad/apothem/discussions)
- Bugs and feature requests: [GitHub Issues](https://github.com/ahmed-g-gad/apothem/issues)
- Security problems: report them privately, as [`SECURITY.md`](https://github.com/ahmed-g-gad/apothem/blob/main/SECURITY.md) describes
- Not sure where to ask: [`SUPPORT.md`](https://github.com/ahmed-g-gad/apothem/blob/main/SUPPORT.md)

## License & Authors

[MIT](https://github.com/ahmed-g-gad/apothem/blob/main/LICENSE) © [Ahmed G. Gad](https://ahmedgad.com).

The canonical contributor list is at [`AUTHORS`](https://github.com/ahmed-g-gad/apothem/blob/main/AUTHORS). Third-party licenses are cataloged at [`LICENSES/`](https://github.com/ahmed-g-gad/apothem/tree/main/LICENSES) under the [REUSE](https://reuse.software/) specification.

Every supported harness is an independent project, built and maintained by its own authors, who deserve the credit for it.

Product names, logos and brand colors of the supported harnesses are trademarks of their respective owners. Apothem uses the names only to identify the tools it configures. Apothem is an independent project and is not affiliated with, sponsored by or endorsed by any of them.
