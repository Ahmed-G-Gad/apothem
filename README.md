<!-- SPDX-License-Identifier: MIT -->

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
  <a href="https://github.com/ahmed-g-gad/apothem#install">Install</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/ahmed-g-gad/apothem#quick-start">Quick Start</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/ahmed-g-gad/apothem#how-it-works">How it works</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/ahmed-g-gad/apothem#supported-harnesses">Supported harnesses</a>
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

**Apothem** authors one shared profile — rules, skills, subagents, slash-commands, hooks, output-styles, statuslines, templates, conformity validators, schemas, per-harness instruction templates, and the Claude Code settings template — and materializes it into the native configuration of seventeen supported harnesses through per-harness adapters. Each harness receives the primitives it can load, translated into its native form or placed under an Apothem support folder; the [harness registry](https://apothem.ahmedgad.com/docs/reference/harness-registry/) shows which cohorts reach which harness. The profile also carries MCP server definitions, which Apothem writes into the native configuration of Hermes, OpenCode, and Qwen Code only ([MCP servers](https://apothem.ahmedgad.com/docs/reference/mcp/)). Edit the profile once; one command re-materializes each harness you install. One source of truth, seventeen destinations, zero hand-maintained drift — with a mechanized conformity gate keeping every materialized surface in line.

<details>
<summary><b>Table of contents</b></summary>

- [Why Apothem](#why-apothem)
- [Features](#features)
- [How Apothem compares](#how-apothem-compares)
- [Quick Start](#quick-start)
- [Install](#install)
- [How it works](#how-it-works)
- [Supported harnesses](#supported-harnesses)
- [Updating](#updating)
- [Uninstalling](#uninstalling)
- [Website](#website)
- [Release posture](#release-posture)
- [Contributing](#contributing)
- [Community](#community)
- [License & Authors](#license--authors)

</details>

## Why Apothem

Supported harnesses proliferate; each one parks its configuration in a different directory, reads a different schema, and accepts a different vocabulary for the same primitives. Operators who use more than one tool today maintain parallel copies of nearly-identical configuration by hand, with all the divergence, dead-link, and "fix-in-one-place-missed-in-ten" pathologies that implies.

Apothem cuts the drift at the root, and goes wider than file-copying or rules-only sync:

- **One profile, seventeen destinations.** Author your rules, skills, subagents, slash-commands, hooks, output-styles, statuslines, templates, conformity validators, schemas, per-harness instruction templates, and the Claude Code settings template once. One command installs each harness with the primitives it can load.
- **A wide synced unit, not rules alone.** Each primitive a harness can load is translated into that harness's native schema, or placed under an Apothem support folder where the harness has no matching primitive — never flattened to a lowest common denominator. The [harness registry](https://apothem.ahmedgad.com/docs/reference/harness-registry/) lists what reaches each harness.
- **A mechanized governance gate.** `python -m apothem.conformity.gate` runs multi-bar pre-emission checks — authorship headers, naming, code-craft, hedging, binding reciprocity — so every materialized surface stays conformant.
- **Deterministic pipelines.** A review pipeline (`/plan-spec → /plan-generate → /plan-review → /plan-design → /plan-execute`, where `/plan-design` runs only for architecture-bearing suites), a thirteen-stage `/research` pipeline, and an eleven-command audit fortress apply to every change to the profile itself.
- **Reversible, verified lifecycle.** The matching uninstall removes only the files Apothem wrote, backs them up first, and lists any file of yours it kept; when it cannot finish, it says why and exits non-zero, so a second run can finish; `apothem verify --harness <name> --profile <path>` answers "is the profile faithfully installed here?" in plain text, or as a structured JSON drift report with `--json`; without `--profile` it checks that the managed files are present and valid.
- **Durable memory + opt-in learning.** A persistent memory tier and an opt-in continuous-learning loop carry confirmed conventions forward across sessions.
- **Work that survives session, account, and machine boundaries.** Long-running work externalizes its full state to a project-local `.apothem/plans/` suite — a resumption contract plus a cold-start protocol. Because the state lives in your project's files, not locked inside one cloud chat history, a fresh session on any account or machine pointed at the project picks the work back up in place. See [Resumable planning](https://apothem.ahmedgad.com/docs/concepts/resumable-planning/).

## Features

| | Capability | What it gives you |
|---|---|---|
| 🎯 | **One profile → seventeen native configs** | Author once; install one harness at a time or all at once with `--harness all`. Each harness receives the primitives it can load, translated into its own native schema or placed under an Apothem support folder — no lowest-common-denominator flattening. |
| 🧩 | **A wide synced unit** | Rules · skills · subagents · slash-commands · hooks · output-styles · statuslines · templates · conformity validators · schemas · per-harness instruction templates · Claude Code settings template are authored together in one profile — not rules alone — and each reaches the harnesses that can load it. |
| 🛡️ | **Mechanized governance gate** | `python -m apothem.conformity.gate` runs multi-bar pre-emission checks — authorship headers, naming, code-craft, hedging, binding reciprocity — across every materialized surface; a behavior-diff golden corpus regression-locks each adapter's output, so any unintended change to what a harness receives is caught. |
| 🧭 | **Deterministic pipelines** | A staged `/plan` review pipeline and a thirteen-stage `/research` pipeline apply the same discipline to every change to the profile itself. |
| 🏰 | **Eleven-command audit fortress** | Security · code · accessibility · performance · dependency · supply-chain · threat-model · architecture · code-review · docs-review · UX audits on demand. |
| 🧠 | **Durable memory + opt-in learning** | A persistent memory tier and an opt-in continuous-learning loop carry confirmed conventions forward across sessions. |
| 👁️ | **Preview before write** | `apothem diff --harness <name>` shows every pending change to a harness's native config before anything lands — inspect the full diff, then install. |
| 🔍 | **Verifiable state** | `apothem verify --harness <name>` reports drift between source profile and harness destination when you pass `--profile <path>` — structured JSON with `--format json` for CI. |
| ↩️ | **Reversible lifecycle** | Every install has a matching uninstall that removes only the files Apothem wrote — timestamped backups at `~/.apothem/backups/`, a warning for each file of yours it keeps, the reason and a non-zero exit when it cannot finish, confirmation-gated removal (`--yes` for batch). |
| 🗂️ | **Multi-scope adapters** | User-scope and project-scope targets; `--project .` directs project-scope harnesses such as Cursor, GitHub Copilot, Kiro, and Windsurf. |
| 🔐 | **Supply-chain hardened releases** | SLSA-3 build provenance · Sigstore signatures · CycloneDX SBOM · npm provenance · OpenSSF Scorecard tracked. |
| 📦 | **Self-contained runtime** | Runs from a checkout on system Python 3.10+ with vendored dependencies — only `click` and `rich` need to be importable. |

## How Apothem compares

Other tools solve adjacent slices of this problem. File-based config managers like **chezmoi** and **GNU Stow** place or template files but never translate one source into each harness's *native* configuration schema. Cross-tool rule-sync CLIs like **rulesync** do generate per-tool native files across many tools — a broader tool count than Apothem's seventeen, and a comparably wide synced unit. Apothem's distinction is the **governance and lifecycle discipline shipped around the sync** — a mechanized conformity gate, deterministic pipelines, an audit fortress, and a reversible verified lifecycle:

| Capability | Apothem | File config managers<br>(chezmoi, Stow) | Cross-tool rule sync<br>(rulesync) | Per-tool native config |
|---|:---:|:---:|:---:|:---:|
| One source → many tools' native schemas | ✅ seventeen harness adapters | ❌ copy / symlink, no translation | ✅ | ❌ single tool |
| Synced unit | rules, skills, subagents, slash-commands, hooks, output-styles, statuslines, templates, conformity validators, schemas, per-harness instruction templates, and the Claude Code settings template | arbitrary files | rules · ignore · MCP · commands · subagents · skills · hooks · permissions | — |
| Mechanized governance gate | ✅ `python -m apothem.conformity.gate` | ❌ | ❌ | ❌ |
| Deterministic `/plan` + thirteen-stage `/research` pipelines | ✅ | ❌ | ❌ | ❌ |
| Eleven-command audit fortress | ✅ security · perf · a11y · supply-chain · … | ❌ | ❌ | ❌ |
| Durable memory + opt-in learning loop | ✅ | ❌ | ❌ | ❌ |
| Reversible, verified lifecycle | ✅ backup + `apothem verify` + an uninstall that removes only Apothem's files | varies | varies | — |

Where a peer is stronger, it is named: **rulesync** reaches more tools and carries a comparably wide synced unit, and several sync tools materialize native schemas. Apothem trades raw tool count for the governance, audit, and lifecycle discipline shipped around the sync — a conformity gate, deterministic `/plan` and `/research` pipelines, an eleven-command audit fortress, durable memory, and a reversible verified lifecycle — that a rule-sync tool does not carry.

## Quick Start

### Fastest start

**Prerequisite:** [Node.js](https://nodejs.org/) and system Python 3.10 or newer
on your `PATH`, with the `click` and `rich` Python packages importable
(`python3 -m pip install click rich`; the engine names the exact versions if
either is missing). Then two commands take you from nothing to a verified install:

```shell
# 1 — create a profile (if needed), preview, and install one harness — one guided step
npx @ahmed-g-gad/apothem quickstart --harness claude-code --yes

# 2 — confirm the configuration landed correctly
npx @ahmed-g-gad/apothem verify --harness claude-code
```

Swap `claude-code` for the tool you use in both commands
(`npx @ahmed-g-gad/apothem harnesses list` prints every name). Leave
`--harness` off and `quickstart` asks; `--harness all` configures every
supported tool and is never the default.

That is the whole path: `quickstart` scaffolds a shared profile when none
exists, installs, and names the next commands. With `--harness all` it first
previews every file it will write; `verify` confirms the installed files are present and valid (add
`--profile PATH` to also check them against the profile). What
follows is the longer tour — the same one command explained in full, then the
explicit step-by-step alternative.

### Other ways to install

Apothem installs several ways — full detail (including the VS Code and Gemini CLI
extensions and the Codex plugin) under [Install](#install):

```text
# 1 — Claude Code plugin (inside Claude Code)
/plugin marketplace add ahmed-g-gad/apothem
/plugin install apothem@apothem

# 2 — npx (any machine with Node and Python 3.10+)
npx @ahmed-g-gad/apothem install --harness claude-code

# 3 — one-shot installer (resolves and verifies the latest signed release tag;
#     import the maintainer signing key once first, as SECURITY.md shows)
curl -fsSL https://github.com/ahmed-g-gad.gpg | gpg --import    # POSIX, once
curl -fsSL https://apothem.ahmedgad.com/install.sh | sh    # POSIX
& "$env:ProgramFiles\Git\bin\bash.exe" -c 'curl -fsSL https://github.com/ahmed-g-gad.gpg | gpg --import'    # Windows, once
irm https://apothem.ahmedgad.com/install.ps1 | iex         # Windows

# 3b — prefer to inspect the bootstrap script first? download, review, run —
#      the fetched source is signature-verified either way
curl -fsSL -o install.sh https://apothem.ahmedgad.com/install.sh && sh install.sh
irm https://apothem.ahmedgad.com/install.ps1 -OutFile install.ps1; pwsh -NoProfile -File install.ps1
```

The `quickstart` command walks the whole canonical path in one guided step:

```shell
npx @ahmed-g-gad/apothem quickstart
```

It asks which harness to install (unless you pass `--harness`) and ensures a
profile (scaffolding one with a personalize nudge if it is missing). With
`--harness all`, it previews the writes grouped by project root versus your home
directory and asks before writing outside the project. It then installs with the
grouped capability-note output,
and ends by naming the next commands. `--yes` runs it non-interactively and then
needs `--harness`; `--format json` emits one structured summary.

Prefer the explicit steps? Run them directly. The `--project` flag is required
when `all` includes project-scope adapters such as Cursor, GitHub Copilot,
Kiro, and Windsurf.

```shell
npx @ahmed-g-gad/apothem profile init
npx @ahmed-g-gad/apothem install --harness all --project .
npx @ahmed-g-gad/apothem verify --harness all --project .
```

`profile init` writes a scaffold with placeholder identity fields and prints a
personalize nudge — replace `Example User` and the placeholder email and GitHub
handle (edit the profile, or run `apothem profile set identity.name "Your
Name"`) before you install. If a still-placeholder identity reaches `install` or
`update`, the command prints one advisory note and proceeds: Apothem never
fabricates an identity, and never blocks on a placeholder one. `install
--harness all` also previews the files it will write — grouped by project root
versus your home directory — and asks before writing outside the project.

Lifecycle commands exit 0 on success and print a structured JSON summary with
`--format json`. `install`, `update`, `migrate-workspace` and `backups prune`
also take `--dry-run`, which reports what would change and changes nothing.
Narrower scopes (`--harness claude-code`, `--harness cursor`, etc.) target a
single harness when you need it; project-scope harnesses still require
`--project PATH`.

## Install

Every install path runs the same self-contained engine: the source tree
carries its vendored dependencies and runs from a checkout on system Python
3.10 or newer (see
[the self-contained runtime](https://apothem.ahmedgad.com/docs/architecture/self-contained-runtime/)).
Two prerequisites are shared by every path — **system Python 3.10 or newer** on
`PATH`, with the `click` and `rich` packages importable under it; the npm shim,
the VS Code-family extension, the Gemini CLI and Qwen Code extensions, and the
Codex plugin additionally need **Node.js 18 or newer** to run `npx`.

Eight install channels are available. Pick by how you already work; each
channel's own subsection below gives its prerequisites, one copy-ready command,
and a verification step.

| # | Channel | Delivers | Prerequisites |
|---|---|---|---|
| 1 | [Claude Code plugin](#1--claude-code-plugin) | Full harness in Claude Code | Claude Code · Python 3.10+ |
| 2 | [npm shim (`npx`)](#2--npm-shim-npx) | Full harness, any tool | Node 18+ · Python 3.10+ |
| 3 | [One-shot installers](#3--one-shot-installers) | Full harness + an `apothem` command | Python 3.10+ (`git` and `gpg` for a network install) |
| 4 | [VS Code family extension](#4--vs-code-family-extension) | Full harness from the editor | VS Code · Node 18+ · Python 3.10+ |
| 5 | [Gemini CLI extension](#5--gemini-cli-extension) (legacy; new users pick Antigravity) | Bootstrap that runs the engine | Gemini CLI · Node 18+ · Python 3.10+ |
| 6 | [Qwen Code extension](#6--qwen-code-extension) | Bootstrap that runs the engine | Qwen Code · Node 18+ · Python 3.10+ |
| 7 | [Codex plugin](#7--codex-plugin) | Bootstrap that runs the engine | Codex · Node 18+ · Python 3.10+ |
| 8 | [Direct engine (`python -m apothem`)](#8--direct-engine-python--m-apothem) | Full harness from a checkout | Python 3.10+ (`click`, `rich`) |

The npm shim (2), the one-shot installers (3), and the direct engine (8) run
the full install for any harness. The Gemini CLI and Qwen Code extensions and
the Codex plugin (5–7) install a small bootstrap that shells out to the engine
(`npx @ahmed-g-gad/apothem install`) to materialize the full harness — they are
the entry point, not the full delivery on their own.

Every path is idempotent: re-running is safe and converges to the same state.

### 1 — Claude Code plugin

**Prerequisites:** Claude Code, and system Python 3.10+ on `PATH`.

Inside Claude Code:

```text
/plugin marketplace add ahmed-g-gad/apothem
/plugin install apothem@apothem
```

**Verify:** run `/plugin` inside Claude Code and check that **apothem** shows
as installed, or run `/help` and confirm the Apothem commands are listed. The
plugin does not write the files that `apothem verify --harness claude-code`
checks. That command checks only an install made with the npm shim, an
installer or the engine.

### 2 — npm shim (`npx`)

**Prerequisites:** Node.js 18+ (for `npx`) and system Python 3.10+ on `PATH`.
The shim locates the interpreter and forwards every CLI command to the bundled
engine.

```shell
npx @ahmed-g-gad/apothem install --harness claude-code
```

It also runs straight from the repository:

```shell
npx github:ahmed-g-gad/apothem install --harness claude-code
```

**Verify:**

```shell
npx @ahmed-g-gad/apothem --version
npx @ahmed-g-gad/apothem verify --harness claude-code
```

### 3 — One-shot installers

**Prerequisites:** system Python 3.10+ on `PATH` (the installer offers to add
the `click` / `rich` prerequisites for you). For a network install: `git`,
to find the latest release, and `gpg`, to check the signed release tag (Git for
Windows ships both). [cosign](https://docs.sigstore.dev/cosign/system_config/installation/)
is optional: with it, the installer also checks the signed release archive.

The one-shot installer resolves the latest release, checks it, places the
Apothem source tree, runs the engine directly from it, and materializes your
harness configuration. The verified install is the default and recommended
path.

**Import the maintainer signing key once.** Every network install checks the
release tag's signature against it, with or without cosign, and stops if the
key is not in your keyring.
Import it, then check that the fingerprint reads
`5C89 98F9 F241 7204 45D3  F28B 7039 6FED 9C63 4163`, as
[SECURITY.md](SECURITY.md#maintainer-signing-key) publishes it:

```shell
curl -fsSL https://github.com/ahmed-g-gad.gpg | gpg --import
gpg --fingerprint 70396FED9C634163
```

On Windows, `git verify-tag` reads the keyring of the `gpg` that ships with
Git for Windows, so run the same commands through Git's own `bash`:

```powershell
& "$env:ProgramFiles\Git\bin\bash.exe" -c 'curl -fsSL https://github.com/ahmed-g-gad.gpg | gpg --import && gpg --fingerprint 70396FED9C634163'
```

A host without `gpg` can use `APOTHEM_VERIFY=checksum` together with
`APOTHEM_ALLOW_UNVERIFIED=1`, but that mode does not verify the release; it is
described below.

| One-shot installer | Command (latest signed tag, verified) |
|---|---|
| **POSIX** (macOS / Linux / WSL) | `curl -fsSL https://apothem.ahmedgad.com/install.sh \| sh` |
| **Windows** (PowerShell) | `irm https://apothem.ahmedgad.com/install.ps1 \| iex` |

The same scripts ship in a checkout under
[`scripts/installer/`](scripts/installer/) — `install`, `uninstall`, and
`update` in `.sh`, `.ps1`, and `.bat` forms — so you can run them directly
after cloning:

```shell
APOTHEM_HARNESS=claude-code sh scripts/installer/install.sh                                 # POSIX
$env:APOTHEM_HARNESS = 'claude-code'; pwsh -NoProfile -File scripts/installer/install.ps1   # Windows
```

The installers take four flags: `--dry-run` shows what the install would
change and changes nothing, `--yes` skips the questions (and installs missing
`click` and `rich` with pip without asking), and `--clean` (or `--fresh`) backs
up and removes `~/.claude`, `~/.codex`, `~/.agents` and `~/.config/apothem`
before a fresh install, whichever harness you install. `--allow-downgrade`
installs a release older than the one at `APOTHEM_HOME`, which is refused
otherwise.
`install.ps1` spells them `-DryRun`, `-Yes`, `-Clean`, `-Fresh` and
`-AllowDowngrade`. See
[Installer flags](https://apothem.ahmedgad.com/docs/install/#installer-flags).

A piped one-liner never uses a local tree: `curl ... | sh` and `irm ... | iex`
ignore the folder you run them from and its parent folders, and fetch and
verify the release. The installer uses a local tree only when you run the
checkout's own `scripts/installer/install.sh` (or `install.ps1`) by its path,
from any folder (for example `sh ~/src/apothem/scripts/installer/install.sh`),
or when `APOTHEM_SOURCE` names that tree. The installers, updaters and
uninstallers, the `apothem` shims, the npm launcher, the hooks and the
conformity gate's validator processes keep the current folder off Python's
module search path. A `python -m apothem` command you type yourself does not:
`-m` reads modules from the current folder first.
Empty and relative entries in your own `PYTHONPATH` are not passed on to the
engine by any launcher (the installers, updaters, uninstallers, the POSIX and
Windows `apothem` shims, and the npm launcher). A kept entry must be a full
path: on Windows a drive path such as `C:\lib` or a network path, elsewhere a
path that starts with `/`. A rooted `\lib` or a drive-relative `C:lib` is
dropped. The sh scripts ask the Python they run which form it reads, and the
`apothem` shim they write keeps that form. A Windows Python (the usual one
under Git Bash) gets the engine paths in Windows form, joined with `;`, and
keeps only the drive and network paths of your `PYTHONPATH`. A POSIX Python,
including Cygwin's and MSYS2's own `python3`, gets POSIX paths joined with `:`
and keeps only entries that start with `/`. The installers' `git` commands
that do not work on a clone do not read a repository in the current folder.

**Trust model (verified by default).** With no `APOTHEM_REF` set, the
installer resolves the highest `vMAJOR.MINOR.PATCH` release — never the moving
`main` branch — and checks it before any configuration is materialized. With
`cosign` on `PATH`, it downloads the release archive and installs it only after
two checks pass. The release tag must carry a valid signature from the
maintainer key in SECURITY.md, and the signed tag must be the one named for
that release (a signed tag for another release, re-pointed at this name, is
refused). cosign must then confirm that Apothem's release workflow signed the
release's `SHA256SUMS`, and, through its `--certificate-github-workflow-sha`
check, that the certificate it verified was issued to a run on the commit the
tag points at. The archive's SHA-256 must then match. Without cosign, or when
`APOTHEM_HOME` already holds a git clone, it checks the tag alone with
`git verify-tag`. Either way a tag signed by any other key is refused, and a
failed check aborts the install before any configuration is written and before
`APOTHEM_HOME` changes. When `APOTHEM_HOME` is a git clone, the installer
fetches the new tag and checks it before checking it out, so a failed check
leaves the clone as it was, and a clone with changes to tracked files stops the
update with a message to commit or stash them, instead of losing them. A
`.git` file (a linked worktree) counts as a clone. With a non-release ref such
as `main`, a clone follows origin's copy of that branch. To pin a specific
release explicitly:

```bash title="Pinned, verified install (POSIX)"
APOTHEM_REF=vMAJOR.MINOR.PATCH sh -c "$(curl -fsSL https://apothem.ahmedgad.com/install.sh)"
```

```powershell title="Pinned, verified install (Windows)"
$env:APOTHEM_REF = 'vMAJOR.MINOR.PATCH'; irm https://apothem.ahmedgad.com/install.ps1 | iex
```

Replace `vMAJOR.MINOR.PATCH` with the release tag you want from the
[releases page](https://github.com/ahmed-g-gad/apothem/releases).

Explicit overrides relax the default. `APOTHEM_ALLOW_UNVERIFIED=1` downgrades a
failed tag check on the clone path from a fatal abort to a warning and
proceeds, for air-gapped or local use, or to install a release that predates
tag signing. It never relaxes the cosign path, and it never relaxes the check
that the signed tag is the one named for the release. Because it lets an
unsigned tag, or one signed by another key, through, that check protects only
tags that carry the maintainer key's signature.
`APOTHEM_REF=main` checks out the moving branch without verification only
together with `APOTHEM_ALLOW_UNVERIFIED=1`; with `APOTHEM_REF=main` alone the
installer aborts before materializing, because a branch is not a signed release
tag. The `APOTHEM_SOURCE`
local-checkout path fetches nothing, so it skips tag resolution and
verification and runs the checkout you point it at.

Set `APOTHEM_VERIFY` to choose the check yourself: `release` requires both the
tag check and the cosign check, `signature` requires the tag check, and
`checksum` installs the release archive after its SHA-256 check alone.
Checksum mode does not verify the release. SHA256SUMS comes from the same
release as the archive, so a match only shows the download isn't damaged;
anyone who can change the release's files can change both. It therefore runs
only with `APOTHEM_ALLOW_UNVERIFIED=1` also set, and warns before it
downloads anything.

**What happens to `APOTHEM_HOME`.** Unless `APOTHEM_HOME` is a git clone that is
updated in place, the installer builds and checks the new source in a folder
beside `APOTHEM_HOME`, and swaps it in only when every check has passed; if a
step fails or you stop the run with Ctrl+C or a termination signal, the earlier
install is put back unchanged. A forced kill or a power loss can leave folders
beside `APOTHEM_HOME`; the next fetched install names them, stops before it
changes anything, and deletes nothing. Each run of the install, update or
uninstall script holds the lock `<APOTHEM_HOME>.lock`, and a second run stops.
An earlier Apothem install keeps everything that is not part of its source tree:
backups, state, plans, memory and the other data the engine keeps there. A
folder that holds only that engine data (`backups`, `state`, `plans`, `memory`,
`contexts`, `learning`, `providers`) is updated without `--yes`. If
`APOTHEM_HOME` holds a folder that is not an Apothem install, the installer
refuses to touch it unless you pass `--yes` (`-Yes` on PowerShell); with `--yes`
it moves the whole folder, unchanged, into a new folder,
`<APOTHEM_HOME>.before-apothem-<time>`, and installs fresh. `--yes` can also
replace a git clone with a release archive, but not while the clone holds local
work: changes, stashes, unpushed commits, or untracked files in its source tree.
Commit and push that work, or move it elsewhere, then re-run. When it does
replace a clone, the clone's own tree (its history and source) moves into a new
folder, `<APOTHEM_HOME>.before-apothem-<time>`, under its own name instead of
being deleted, and the installer says where. A git clone of anything other than
Apothem counts as a folder with no Apothem install. Before it fetches into an
existing clone, the installer stops when the clone hides changes from git (files
marked assume-unchanged or skip-worktree), when the clone's work tree is
somewhere other than `APOTHEM_HOME`, when the clone holds a submodule or a git
repository that git does not track (outside the engine's own data folders, such
as `backups`), when `.git/info/attributes` names a filter
or diff driver (`filter=` or `diff=`), when it or a config file is not a plain
file, when the clone borrows objects from another repository, when a
`.gitattributes` file in the work tree is untracked, changed, names such a
driver or has a committed copy git cannot read, when files under `src`
(spelled in any case) are untracked, or when the clone's own git
config (`.git/config`, and `.git/config.worktree` when the clone has one) holds
a setting other than the ones `git clone` and `git init` write there for a full
clone, branch settings (a branch's `remote` and `pushremote` must be `origin`),
`user.name`, `user.email`, `maintenance.auto`, `maintenance.strategy`,
`pull.rebase` and `pull.ff`; the
[troubleshooting page](https://apothem.ahmedgad.com/docs/install/troubleshooting/)
lists them. The clone's git hooks never run during an update, and the update
removes the Python cache folders under `src` before the engine runs from the
clone. `APOTHEM_HOME` must be a folder only you can write. If `APOTHEM_HOME`
is a symbolic link (on Windows, a symbolic link or a junction), the installer
refuses and asks you to point `APOTHEM_HOME` at the folder the link leads to;
the exception is an existing clone, which is updated in place. On Linux and
macOS, a file or folder to carry over whose name has a space or another special
character stops the install; move it out of `APOTHEM_HOME` first. The installer
ignores `GIT_DIR` and the other `GIT_*` variables that redirect git, point it
at another config file (`GIT_CONFIG`, `GIT_CONFIG_GLOBAL` and
`GIT_CONFIG_SYSTEM`; `GIT_CONFIG_NOSYSTEM` stays as you set it) or make it
read attributes from another tree (`GIT_ATTR_SOURCE`), reads no attributes
file outside the clone (it empties `core.attributesFile` and sets
`GIT_ATTR_NOSYSTEM`), trusts the
`git`, `gpg` and `cosign` that `PATH` finds and your own global git config, and
refuses an `APOTHEM_REPO` that starts with `-`. `--dry-run` fetches and checks
the source in a temporary folder and leaves `APOTHEM_HOME` as it is. It makes
the same checks as a real run, except that it does not fetch into an existing
clone, and so does not check it for changes to tracked files.

**Requirements.** A system Python 3.10 or newer must be on PATH, and the
`click` and `rich` packages must be importable under that interpreter; the
installer checks for each, names anything missing, and offers to install the
missing prerequisites for you — with your confirmation, or automatically under
`--yes` (`-Yes` on PowerShell) or `APOTHEM_AUTO_INSTALL_DEPS=1`. Every other
runtime dependency is vendored into the source tree. Apart from that opt-in
prerequisite install, the installer never modifies your Python environment.

**What it does.** Prerequisite-check (Python ≥ 3.10, `click`, `rich`) →
locate the source (your own checkout, when you run the script by path from
inside it or set `APOTHEM_SOURCE`; otherwise resolve the latest signed tag.
With `cosign` on `PATH`, download the release archive; without it, or when
`APOTHEM_HOME` is already a clone, clone or update the repository at the tag)
→ verify the tag signature, and with `cosign` the archive too (fail-closed) → create a starter profile from the example when
none exists → run the engine's `install --harness <name>` from that
source → verify → place an `apothem` command on PATH → print the next-step
banner, all in one run. Re-running is idempotent: an existing clone is fetched,
its new tag is checked, and only then is the clone checked out to the resolved
tag, and the harness is re-materialized.

**The `apothem` command.** After a successful install, the installer writes an
`apothem` shim that forwards to the bundled engine (with its vendored
dependencies) — POSIX into `$HOME/.local/bin`, Windows into
`%LOCALAPPDATA%\Microsoft\WindowsApps` (a user directory already on the default
Windows PATH). The installer never edits your PATH. Once the directory is on
PATH you run `apothem <command>` directly, with no manual `PYTHONPATH`. If the
directory is not on PATH (or the shim was not placed), the banner prints how
to add it. It prints the shim's full path so you can run it before the PATH
change, or, when there is no shim, a command that starts the engine with the
current folder kept off `sys.path`. Copy the command from the banner. It never
advertises a bare `apothem` command the run did not resolve.

**Configuration (environment variables).** Both installers read the same names:

| Variable | Default | Purpose |
|---|---|---|
| `APOTHEM_HOME` | `$HOME/.apothem` | Install destination for the source tree |
| `APOTHEM_REPO` | `https://github.com/ahmed-g-gad/apothem` | Git remote to clone; a value that starts with `-` is refused |
| `APOTHEM_REF` | *(latest signed tag)* | Git ref to check out; unset resolves the latest release tag, or set a tag to pin / `main` for the moving branch |
| `APOTHEM_ALLOW_UNVERIFIED` | *(unset)* | Set to `1` to downgrade a failed tag check on the clone path to a warning and proceed, and to allow `APOTHEM_VERIFY=checksum`; the `release` path never downgrades, and neither does the check that the signed tag is the one named for the release |
| `APOTHEM_ALLOW_DOWNGRADE` | *(unset)* | Set to `1` to install a release older than the one at `APOTHEM_HOME`. Without it, the installer refuses. Same as `--allow-downgrade` / `-AllowDowngrade` |
| `APOTHEM_VERIFY` | `auto` | `auto` uses `release` when `cosign` is on `PATH` and `APOTHEM_HOME` is not a git clone, `signature` otherwise; `release` installs the platform archive after the tag carries the maintainer key's signature, cosign confirms the release workflow signed `SHA256SUMS` in a run on the tag's commit, and the archive's SHA-256 matches; `signature` checks the release tag against the pinned maintainer key; `checksum` installs the archive after the SHA-256 check alone and needs `APOTHEM_ALLOW_UNVERIFIED=1`. Checksum mode does not verify the release. SHA256SUMS comes from the same release as the archive, so a match only shows the download isn't damaged; anyone who can change the release's files can change both. |
| `APOTHEM_ALLOW_DOWNGRADE` | *(unset)* | Set to `1` to install a release older than the one in `APOTHEM_HOME`. Without it the installer refuses (same as `--allow-downgrade`) |
| `APOTHEM_RELEASE_BASE` | `${APOTHEM_REPO}/releases/download` | Download base for the `release` and `checksum` modes |
| `APOTHEM_SOURCE` | *(unset)* | Explicit local source tree to use instead of cloning (skips tag resolution and verification) |
| `APOTHEM_HARNESS` | `claude-code` | Harness to materialize |
| `APOTHEM_PROFILE` | `$HOME/.config/apothem/profile.yaml` | Shared profile path |
| `APOTHEM_BIN_DIR` | POSIX `$HOME/.local/bin`, Windows `%LOCALAPPDATA%\Microsoft\WindowsApps` | Directory the `apothem` shim is written into |
| `APOTHEM_SKIP_VERIFY` | *(unset)* | Set to `1` to skip post-install verification |
| `APOTHEM_AUTO_INSTALL_DEPS` | *(unset)* | Set to `1` to install the missing `click` / `rich` prerequisites automatically, without prompting |
| `NO_COLOR` | *(unset)* | Set to any value to turn off coloured output. Colour is also off whenever the output is not a terminal (a pipe, a file, a CI log) |

**Updating.** Re-run the installer, or run `scripts/installer/update.sh` /
`scripts/installer/update.ps1` to re-check-out the latest signed tag (verified)
and re-materialize.

**Uninstalling.** `scripts/installer/uninstall.sh` /
`scripts/installer/uninstall.ps1` removes the materialized harness
configuration (it prompts unless `--yes` / `-Yes`); pass `--remove-source` /
`-RemoveSource` to also remove the managed clone at `APOTHEM_HOME`.

**Verify:**

```shell
apothem verify --harness claude-code

# or, before the shim is on PATH, by the shim's full path:
~/.local/bin/apothem verify --harness claude-code
```

### 4 — VS Code family extension

**Prerequisites:** VS Code, Node.js 18+, and system Python 3.10+ on `PATH`.

The **Apothem for VS Code** extension is on the
[Visual Studio Marketplace](https://marketplace.visualstudio.com/items?itemName=ahmed-g-gad.apothem-vscode)
as `ahmed-g-gad.apothem-vscode`. Install it from the Extensions view, or run:

```shell
code --install-extension ahmed-g-gad.apothem-vscode
```

It also installs from an `apothem.vsix` package: run
`code --install-extension apothem.vsix`, or use the editor's *Install from
VSIX…* command. The release workflow signs the package and attaches it to each
GitHub Release. Releases published before the workflow packaged the extension
carry none; when the latest one lacks it, build the package from a checkout
with the vsce release locked in `tools/vsce/`, as the release workflow does.
That vsce needs Node.js 22 or later:

```shell
npm ci --prefix tools/vsce --ignore-scripts
cd vscode-extension && ../tools/vsce/node_modules/.bin/vsce package --no-dependencies --out apothem.vsix
```

One extension covers VS Code and GitHub Copilot. A copy installed from an
earlier `apothem.vsix` carries the identifier `ahmed-g-gad.apothem`; uninstall it
(`code --uninstall-extension ahmed-g-gad.apothem`) so the two copies do not both
register the same commands. Its commands (`Apothem:
Install`, `Verify`, `Update`, `Uninstall`, `Doctor`) run the same engine
through the configured runner (`npx @ahmed-g-gad/apothem@<extension version>`
by default). Source lives under [`vscode-extension/`](vscode-extension/).

**Verify:** run the **Apothem: Verify** command from the editor's command
palette, or from a terminal in the workspace folder (use `cursor` or
`windsurf` in place of `github-copilot` in those editors):

```shell
npx @ahmed-g-gad/apothem verify --harness github-copilot --project .
```

### 5 — Gemini CLI extension

**Prerequisites:** Gemini CLI, Node.js 18+, and system Python 3.10+ on `PATH`.

> **Legacy:** Gemini CLI gets fixes, not new features. Google moved free
> accounts and the Google AI Pro and Ultra subscriptions to Antigravity CLI on
> 2026-06-18; Gemini Code Assist Standard or Enterprise accounts and paid API
> keys keep Gemini CLI. New users pick the
> [Antigravity adapter](https://apothem.ahmedgad.com/docs/harnesses/antigravity/)
> instead: `npx @ahmed-g-gad/apothem install --harness antigravity`.

Install Apothem as a Gemini CLI extension straight from the repository:

```shell
gemini extensions install https://github.com/ahmed-g-gad/apothem
```

This extension is a bootstrap, not the full install on its own: it loads an
Apothem context file and adds a `/apothem` command that shells out to the
engine (`npx @ahmed-g-gad/apothem`). Materialize the full harness by running
the install through it:

```shell
npx @ahmed-g-gad/apothem install --harness gemini-cli --project .
```

**Verify:**

```shell
npx @ahmed-g-gad/apothem verify --harness gemini-cli --project .
```

### 6 — Qwen Code extension

**Prerequisites:** Qwen Code, Node.js 18+, and system Python 3.10+ on `PATH`.

Install Apothem as a Qwen Code extension straight from the repository:

```shell
qwen extensions install ahmed-g-gad/apothem
```

The repository is also a Claude Code plugin marketplace, so Qwen Code asks
which plugin to install; choose `apothem`. To install without the prompt, for
example in a script, name the plugin and accept the install notice up front:
`qwen extensions install ahmed-g-gad/apothem:apothem --consent`.

Like the Gemini CLI extension, this is a bootstrap: it loads an Apothem context
file (`QWEN.md`) and shells out to the engine; materialize the full harness by
running the install through it. Qwen Code also installs Gemini CLI extensions
and Claude Code marketplace plugins directly, so those entries work as well.

```shell
npx @ahmed-g-gad/apothem install --harness qwen-code
```

**Verify:**

```shell
npx @ahmed-g-gad/apothem verify --harness qwen-code
```

### 7 — Codex plugin

**Prerequisites:** Codex, Node.js 18+, and system Python 3.10+ on `PATH`.

Add the repository as a Codex plugin marketplace, then install the plugin:

```shell
codex plugin marketplace add ahmed-g-gad/apothem --sparse .agents/plugins --sparse plugins/apothem
codex plugin add apothem@apothem
```

The two `--sparse` paths fetch only the marketplace listing and the plugin,
not the whole repository; a full clone can run past Codex's 30-second clone
limit on a slow disk, such as a Windows drive under WSL.

Like the Gemini CLI and Qwen Code extensions, this is a bootstrap that shells
out to the engine; materialize the full harness by running the install through
it:

```shell
npx @ahmed-g-gad/apothem install --harness codex
```

**Verify:**

```shell
npx @ahmed-g-gad/apothem verify --harness codex
```

### 8 — Direct engine (`python -m apothem`)

**Prerequisites:** system Python 3.10+ with the `click` and `rich` packages
importable; a checkout of the repository. No Node.js required.

Run the engine straight from a clone. The entry point puts the vendored
dependencies (`src/apothem/_vendor`) on `sys.path`, so with `click` and `rich`
importable, `PYTHONPATH=src` is the whole setup. Without them the engine stops
with an error that names the exact `pip` command for your interpreter. `python
-m` reads modules from the current folder first, so run these commands from the
checkout root or another folder you trust:

```shell
git clone https://github.com/ahmed-g-gad/apothem
cd apothem
PYTHONPATH=src python -m apothem install --harness claude-code
```

**Verify:**

```shell
PYTHONPATH=src python -m apothem verify --harness claude-code
```

### Every other tool (OpenCode and adapter-only harnesses)

Some tools — OpenCode among them — expose no separate plugin or extension
registry for a configuration manager; their native surface is their own config
directory. Apothem syncs those directly through the npm shim (channel 2), the
one-shot installers (channel 3), or the direct engine (channel 8):

```shell
npx @ahmed-g-gad/apothem install --harness opencode
```

Swap `--harness opencode` for any supported tool — add `--project PATH` for
project-scope tools such as Cursor and Windsurf — or `--harness all` to sync
every one at once.

Detailed install walkthroughs live on the project website at [apothem.ahmedgad.com/docs/install/](https://apothem.ahmedgad.com/docs/install/).

## How it works

Apothem decouples *what* you want every supported tool to do (your shared profile) from *where* each tool reads its configuration (seventeen different filesystem destinations with seventeen different schemas).

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-10-15 %%
%% provenance: README.md §How it works — apothem's seventeen-harness materialization fan-out %%
%% cross-reference: src/apothem/lib/harness_registry_data.py (the authoritative adapter registry) %%
graph LR
    P["shared profile<br/>rules · skills · subagents · slash-commands · hooks<br/>output-styles · statuslines · templates · conformity validators<br/>schemas · per-harness instruction templates · Claude Code settings template"]
    A["apothem<br/>core CLI"]
    P --> A
    A --> AG["~/.gemini/GEMINI.md + ~/.gemini/config/plugins/apothem<br/>Antigravity"]
    A --> CC["~/.claude/<br/>Claude Code"]
    A --> CB["project .codebuddy/rules + .codebuddy/agents + ~/.codebuddy/skills + ~/.config/apothem<br/>CodeBuddy"]
    A --> CO["~/.codex + ~/.agents/skills + ~/.config/apothem<br/>Codex"]
    A --> CU["project .cursor/rules + .cursor/agents + ~/.agents/skills + ~/.config/apothem<br/>Cursor"]
    A --> GE["project GEMINI.md + .gemini<br/>Gemini CLI"]
    A --> GC["project .github/copilot-instructions.md + .github/agents + ~/.agents/skills + ~/.config/apothem<br/>GitHub Copilot"]
    A --> HE["~/.hermes/<br/>Hermes"]
    A --> KI["project .kiro/steering + .kiro/agents + ~/.kiro/skills + ~/.config/apothem<br/>Kiro"]
    A --> OW["~/.openclaw/<br/>Open-Claw"]
    A --> OC["~/.config/opencode/<br/>OpenCode"]
    A --> QW["~/.qwen/<br/>Qwen Code"]
    A --> TR["project .trae/rules + .trae/agents + ~/.trae/skills + ~/.config/apothem<br/>Trae"]
    A --> WI["project .devin/rules (.windsurf/rules fallback) + .devin/agents + ~/.agents/skills + ~/.config/apothem<br/>Windsurf (Devin Desktop)"]
    A --> ZE["project .rules + ~/.agents/skills + ~/.config/apothem<br/>Zed"]
    A --> KM["project AGENTS.md + .kimi-code/skills + .kimi-code/agents<br/>Kimi Code"]
    A --> GL["project .apothem/providers/glm.toml<br/>GLM (Z.ai)"]
```

Where this README is shown without diagram support, such as on the npm
package page, the diagram above appears as code; the
[architecture overview](https://apothem.ahmedgad.com/docs/architecture/) draws
the overall flow.

Each harness has its own per-harness adapter that:

- **Maps** profile elements (rules, skills, helpers, hooks) onto harness-native primitives where they exist and Apothem-owned support paths where they do not.
- **Translates** between the shared schema and the harness's expected filesystem layout.
- **Reverses** on uninstall — removes only the files Apothem wrote, backs them up first, lists any file of yours it kept, and says why when it cannot finish, so a second run can finish.
- **Verifies** at install time, update time, and on demand.

Read the [architecture overview](https://apothem.ahmedgad.com/docs/architecture/) for the deep walkthrough.

### The operating loop: plan → harden → ship

Beyond syncing config, Apothem ships a disciplined loop for the changes you make *to* the profile itself. The planning pipeline (`/plan`) carries a change from a spec through generation, review, and execution; the hardening pipeline (`/fortress`) takes that executed work and drives it to a release-gated state; and the release gate closes the loop.

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-08-14 %%
%% provenance: README.md §The operating loop — CLAUDE.md "Operating Loop & Synthesis Posture" %%
%% cross-reference: CLAUDE.md "Operating Loop & Synthesis Posture"; src/apothem/commands/plan.md + src/apothem/commands/fortress.md %%
flowchart LR
    PL["/plan<br/>spec · generate · review · execute"] --> FO["/fortress<br/>detect · remediate · re-audit · gate"]
    FO --> SH["ship<br/>release gate"]
```

Where the diagram above appears as code, the paragraph before it describes the
same loop; the [pipeline overview](https://apothem.ahmedgad.com/docs/pipeline/)
covers each stage.

For a non-trivial mission, an opt-in `/workflow` capability dispatches genuinely-independent critique-synthesis workers that keep the main conversation lean — each finding is verified before it survives, and beyond-mission fixes are disclosed. It is **default-off**: a clean install never auto-invokes it; you turn it on when you want it.

> **Asset palette.** Apothem's mark is a regular flat-top hexagon — the polygon whose apothem the project is named for — anchored by a slate center node and an emerald terminus node. The full design rationale, including the per-harness brand-color palette and accessibility posture, is published at [Brand](https://apothem.ahmedgad.com/docs/brand/).

## Supported harnesses

The seventeen adapters, their install scope (**User** = your home configuration directory; **Project** = the current project directory), and their materialization roots:

| Harness | Scope | Materialization root |
|---|---|---|
| Antigravity | User | `~/.gemini/GEMINI.md` + `~/.gemini/config/plugins/apothem/` |
| Claude Code | User | `~/.claude/` + `~/.claude/.apothem/support/{templates,hooks,conformity,schemas,statuslines}/` |
| CodeBuddy | Project | `<project>/.codebuddy/rules/apothem-rules.md` + `<project>/.codebuddy/agents/` + `<project>/.codebuddy/settings.local.json` + `<project>/.apothem/support/hooks/` + `~/.codebuddy/skills/` + `~/.config/apothem/{rules,templates}/` |
| Codex | User | `~/.codex/` + `~/.agents/skills/` + `~/.config/apothem/{rules,templates}/` |
| Cursor | Project | `<project>/.cursor/rules/` + `<project>/.cursor/agents/` + `<project>/.cursor/hooks.json` + `<project>/.apothem/support/cursor/hooks/` + `~/.agents/skills/` + `~/.config/apothem/{rules,templates}/` |
| Gemini CLI (legacy; new users pick Antigravity) | Project | `<project>/GEMINI.md` + `<project>/.gemini/` |
| GitHub Copilot | Project | `<project>/.github/copilot-instructions.md` + `<project>/.github/agents/` + `<project>/.github/hooks/apothem.json` + `<project>/.apothem/support/github-copilot/hooks/` + `~/.agents/skills/` + `~/.config/apothem/{rules,templates}/` |
| Hermes | User | `~/.hermes/` |
| Kimi Code | Project | `<project>/AGENTS.md` + `<project>/.kimi-code/skills/` + `<project>/.kimi-code/agents/` + `<project>/.kimi-code/.apothem/support/` |
| Kiro | Project | `<project>/.kiro/steering/apothem-rules.md` + `<project>/.kiro/agents/` + `<project>/.kiro/hooks/apothem.json` + `<project>/.apothem/support/kiro/hooks/` + `~/.kiro/skills/` + `~/.config/apothem/{rules,templates}/` |
| Open-Claw | User | `~/.openclaw/` + `<workspace>/apothem/AGENTS.md` in each workspace |
| OpenCode | User | `~/.config/opencode/` |
| Qwen Code | User | `~/.qwen/` |
| Trae | Project | `<project>/.trae/rules/apothem-rules.md` + `<project>/.trae/agents/` + `~/.trae/skills/` + `~/.config/apothem/{rules,templates}/` |
| Windsurf | Project | `<project>/.devin/rules/apothem-rules.md` (Devin Desktop; `.windsurf/rules/` fallback) + `<project>/.devin/agents/` + `<project>/.devin/config.local.json` + `<project>/.apothem/support/windsurf/hooks/` + `~/.agents/skills/` + `~/.config/apothem/{rules,templates}/` |
| Zed | Project | `<project>/.rules` + `~/.agents/skills/` + `~/.config/apothem/{rules,templates}/` |
| GLM (Z.ai) | Project | `<project>/.apothem/providers/glm.toml` |

Seven of the project-scope adapters (CodeBuddy, Cursor, GitHub Copilot, Kiro, Trae, Windsurf, and Zed) also write Apothem's skills, and the rules and templates they cite, to shared folders in your home directory, so no skill or shared rule file is copied into your repository. Inside the project each writes its own rules or instruction file and, by default, the `.apothem/` folder, plus the hook and subagent files described below for the adapters that get them.
CodeBuddy, Cursor, GitHub Copilot, Kiro and Windsurf also get hook entries in one file inside the project (`.codebuddy/settings.local.json`, `.cursor/hooks.json`, `.github/hooks/apothem.json`, `.kiro/hooks/apothem.json` and `.devin/config.local.json`); the hook scripts those entries run sit under `.apothem/support/`.
CodeBuddy, Cursor, GitHub Copilot, Kiro, Trae and Windsurf also receive Apothem's helpers as subagent files inside the project, in `.codebuddy/agents/`, `.cursor/agents/`, `.github/agents/`, `.kiro/agents/`, `.trae/agents/` and `.devin/agents/` (Windsurf holds back the three helpers that need web tools), and Kimi Code receives them in `.kimi-code/agents/`. The home folders are shared: one copy serves every project, every install that names a folder writes the same files, and `apothem uninstall` keeps a folder while another install still uses it.

Adapters live at [`src/apothem/harnesses/`](https://github.com/ahmed-g-gad/apothem/tree/main/src/apothem/harnesses). Authoring a new adapter? See the [new-harness-adapter authoring runbook](https://apothem.ahmedgad.com/docs/runbooks/new-harness-adapter-authoring/).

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

```shell
# Check out the latest signed release tag (verified) and re-materialize:
sh scripts/installer/update.sh                  # POSIX
pwsh -NoProfile -File scripts/installer/update.ps1   # Windows

# Or re-materialize a specific harness from the current source:
npx @ahmed-g-gad/apothem update --harness all --project . --dry-run
npx @ahmed-g-gad/apothem update --harness all --project .
apothem update --harness cursor --project .
```

The update script checks out the latest signed release tag in the git clone
at `APOTHEM_HOME`, verifies its signature against the maintainer key, and
re-runs materialization. An install made from a release archive has no clone,
so update it by re-running the installer with cosign and `gpg` on `PATH`.
`apothem update` re-materializes harness configuration from
the current shared profile; it is not a CLI self-updater, and the current
command surface does not include `update --self`, `update --check`, or
`update --apply`.

To run updates on a schedule, add the update script (`scripts/installer/update.sh`
on macOS and Linux, `scripts/installer/update.ps1` on Windows) to your own
scheduler, such as `cron`, a `systemd` timer, `launchd` or Task Scheduler. The
[Updating](https://apothem.ahmedgad.com/docs/install/updating/) guide covers
what each run does.

Updates do not silently discard operator edits: matching managed targets are
backed up before replacement, shared directories are merged child-by-child, and
unchanged generated content is left untouched. The earlier releases the
changelog names did remove those folders.

## Uninstalling

Remove the harness configuration first, while the `apothem` command is still
there. Project-scope harnesses need the project folder, so a removal of every
harness names it (on the other install channels, run it as
`npx @ahmed-g-gad/apothem uninstall`):

```shell
apothem uninstall --harness all --project .
```

Then run the uninstall script from the checkout. It removes one harness
(`--harness` / `-Harness`, else `APOTHEM_HARNESS`, else `claude-code`) and the
`apothem` command the installer added. The script takes no project folder, so
give it a user-scope harness:

```shell
sh scripts/installer/uninstall.sh --harness claude-code                    # POSIX
pwsh -NoProfile -File scripts/installer/uninstall.ps1 -Harness claude-code   # Windows
```

`apothem uninstall` and the script ask before removing anything unless you pass
`--yes` (`-Yes` for the PowerShell script). Install and update backups land at
`~/.apothem/backups/YYYYMMDDTHHMMSSZ/`.

To remove the bundled source tree as well, pass `--remove-source` (POSIX) or
`-RemoveSource` (Windows); the managed clone at `APOTHEM_HOME` is removed after
a confirmation prompt. An explicit `APOTHEM_SOURCE` (your own checkout) is never
deleted.

## Website

The Apothem project website at [**apothem.ahmedgad.com**](https://apothem.ahmedgad.com/) is the canonical operator guide. It keeps installation choices, harness walkthroughs, CLI reference, architecture notes, pipeline documentation, brand assets, security posture, and release runbooks in the site instead of expanding the root README into a full documentation portal.

| Section | What you'll find |
|---|---|
| [Home](https://apothem.ahmedgad.com/) | Product summary, harness overview, feature pillars, and start links |
| [Get started](https://apothem.ahmedgad.com/docs/install/) | Installation, quick start, harness setup, updating, uninstalling, concepts, troubleshooting, FAQ, glossary |
| [Documentation](https://apothem.ahmedgad.com/docs/usage/) | Day-to-day workflows — writing rules, authoring plans, using helpers, hook development, running the conformity gate, worked examples |
| [Harnesses](https://apothem.ahmedgad.com/docs/harnesses/) | Per-harness pages for all seventeen supported adapters (see the Supported harnesses table above for the full list) |
| [CLI & reference](https://apothem.ahmedgad.com/docs/reference/) | Every subcommand · per-artifact-class reference · frontmatter / artifact / settings schemas · registries · conventions |
| [Architecture](https://apothem.ahmedgad.com/docs/architecture/) | Adapter contract, profile schema, source layout, installation workflow, helpers, concepts, positioning, directory tree |
| [Pipelines & audits](https://apothem.ahmedgad.com/docs/pipeline/) | The architecture-aware `/plan` pipeline and the eleven-command audit fortress, plus the fifteen-bar pre-emission gate |
| [Project](https://apothem.ahmedgad.com/docs/security/) | Security posture (Scorecard, webhooks, branch protection, binary-artifacts sweep), brand assets, operational runbooks, engineering policies |
| [Community](https://apothem.ahmedgad.com/docs/community/) | Roadmap, discussions, code of conduct, contributing guide, changelog |

## Release posture

The current public release line is documented in
[`CHANGELOG.md`](https://github.com/ahmed-g-gad/apothem/blob/main/CHANGELOG.md);
the README stays focused on what the tool does, how to install it, and where to
find deeper documentation.

Release artifacts are tied to the signed release tag and include an sdist and
wheel, platform runtime archives, SHA-256 checksums, Sigstore cosign
signatures, SLSA-3 build provenance, and a CycloneDX SBOM as verification
evidence. The npm package is published with npm provenance.

## Contributing

Contributions are welcomed. The short version:

1. Read [`CONTRIBUTING.md`](https://github.com/ahmed-g-gad/apothem/blob/main/CONTRIBUTING.md).
2. Open a discussion or issue describing your proposed change before sinking time into a PR.
3. Follow the codebase's established conventions — every change ships with tests, docs, a CHANGELOG entry, and passes CI in the same PR.
4. New harness adapters follow the [adapter authoring runbook](https://apothem.ahmedgad.com/docs/runbooks/new-harness-adapter-authoring/).

Reporting a security vulnerability? See [`SECURITY.md`](https://github.com/ahmed-g-gad/apothem/blob/main/SECURITY.md) for the coordinated-disclosure protocol.

## Community

| Channel | Purpose |
|---|---|
| [GitHub Discussions](https://github.com/ahmed-g-gad/apothem/discussions) | Open-ended questions, workflow patterns, proposal socialization |
| [GitHub Issues](https://github.com/ahmed-g-gad/apothem/issues) | Defects, concrete feature requests, anchored clarification questions |
| [Security](https://github.com/ahmed-g-gad/apothem/security) | Private Vulnerability Reporting (see [`SECURITY.md`](https://github.com/ahmed-g-gad/apothem/blob/main/SECURITY.md)) |
| [Project website](https://apothem.ahmedgad.com/) | The landing page and the documentation, grouped as Get started, Platform, Reference, Operate, Learn and Project |

Full channel-routing guidance at [`SUPPORT.md`](https://github.com/ahmed-g-gad/apothem/blob/main/SUPPORT.md).

## License & Authors

[MIT](https://github.com/ahmed-g-gad/apothem/blob/main/LICENSE) © [Ahmed G. Gad](https://ahmedgad.com).

The canonical contributor list is at [`AUTHORS`](https://github.com/ahmed-g-gad/apothem/blob/main/AUTHORS). Third-party licenses are cataloged at [`LICENSES/`](https://github.com/ahmed-g-gad/apothem/tree/main/LICENSES) under the [REUSE](https://reuse.software/) specification.

Apothem stands on the harness ecosystem's open foundation: every supported harness is an independent project authored and maintained by its respective creators. The adapter layer translates between schemas; the harnesses themselves are credit to their authors.

Product names, logos and brand colors of the supported harnesses are trademarks of their respective owners. Apothem uses the names only to identify the tools it configures. Apothem is an independent project and is not affiliated with, sponsored by or endorsed by any of them.
