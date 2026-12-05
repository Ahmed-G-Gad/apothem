<!-- SPDX-License-Identifier: MIT -->

# Contributing to Apothem

Welcome, and thank you for considering a contribution to **Apothem** — a host-agnostic AI-harness configuration manager that materializes one shared profile into each supported AI tool's native configuration directory via per-harness adapters under `src/apothem/harnesses/<harness>/` (for example, the Claude Code adapter materializes into `~/.claude/`). The project ships rules, skills, commands, hooks, and tooling that shape how every supported AI tool operates across every host that adopts the configuration. Every well-scoped contribution — a sharper rule, a tighter hook, a clearer doc, a regression-catching test — compounds across every session that loads this configuration. Contributions of all sizes are welcome.

## Code of Conduct

This project commits to inclusive, respectful participation. All contributors, maintainers, and reviewers are expected to follow the [`CODE_OF_CONDUCT.md`](./CODE_OF_CONDUCT.md) at the repository root. Conduct concerns are reported to the security contact named in [`SECURITY.md`](./SECURITY.md), which provides a private channel separate from the public issue tracker.

## Development Environment Setup

The project targets **Python 3.10 or newer**. Dependencies and tooling are declared in `pyproject.toml`.

### One-time setup

```bash
# Clone your fork
git clone https://github.com/<your-username>/apothem.git
cd apothem

# Create and activate a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate          # POSIX
# .venv\Scripts\Activate.ps1       # Windows PowerShell

# Install the package with dev dependencies (ruff + mypy + pytest + pytest-cov + pytest-xdist)
pip install -e ".[dev]"
# or, with uv (faster):
uv pip install -e ".[dev]"


# Enable the ratified pre-commit hooks
pre-commit install
```

After install, verify the toolchain resolves:

```bash
python -c "import xdist"                       # parallel pytest plugin available
pytest -n auto --collect-only -q | tail -1     # the full pytest suite collects cleanly (no '-n auto' parse error)
pre-commit run markdownlint --all-files                         # markdownlint-cli runs via pre-commit, not the pip dev extra
python -m apothem.conformity.gate --all .    # exits 0 across the ecosystem
```

### Routine verification

Run these locally before opening a pull request:

```bash
# Lint + format + type-check (Ruff + mypy)
make lint

# Conformity validators (every standalone validator via the orchestrator)
make validate

# Structural ecosystem sweep (frontmatter / registry / coherence checks)
make validate-ecosystem

# Full test suite
make test
```

CI runs the equivalent commands directly (Ruff, mypy, pytest, the ecosystem sweep, and the conformity gate) rather than through `make`; running the targets locally catches the common failures before a reviewer is involved. The orchestrator at `src/apothem/conformity/gate.py` is the canonical entry point for both `make validate` and the local pre-commit hooks below — list the registered validators with `python -m apothem.conformity.gate --list` or invoke a single one with `python -m apothem.conformity.gate --check <name>`.

### Tests and the real home

An agent or a probe must never run Apothem's installers or adapters against the real home. Run behaviour inside a pytest test under [`tests/`](./tests/), where `tests/conftest.py` points the home, the install ledger and the backup root at temporary folders, or in a script that points `HOME`, `USERPROFILE` and every Apothem root at a new temporary folder before it imports Apothem.

Apothem backs this up for pytest runs: while `PYTEST_CURRENT_TEST` is set and not empty, or `PYTEST_VERSION` holds the running pytest's version (pytest sets it, to its own version, for the whole session, collection included; in a process that has not imported pytest the installed pytest's version counts, so a pin that a shell or a CI job exports and that differs from it, such as `9.1` for `9.1.0`, does not count, and one equal to it does), `apothem.lib.home_write_guard` refuses a write, removal or lock file in the account's real `.apothem`, `.config/apothem` and the tool folders the harness registry names there (`.claude`, `.codex`, `.agents` and the rest), and the files outside them the propagation manifest changes (`.antigravity/profile.yaml`), and raises `RealHomeWriteError`. The account home comes from the operating system, not from `HOME`. Dry runs, previews and reads still work; the one status check that records a finished uninstall in the ledger is a write, so it is refused quietly and reported. It does not cover folders moved by `CODEX_HOME`, `CLAUDE_CONFIG_DIR` or `XDG_CONFIG_HOME`, the hook state folder, programs that are not Python (the shell installers, `pwsh`, `git`), or anything run outside pytest, which is why the rule above still applies. New code that changes files in those folders outside `atomic_io` and the install driver's target check MUST call `refuse_real_home_write` first. [`tests/README.md`](./tests/README.md) has the details.

### Pre-commit hooks

Pre-commit installation is part of the **One-time setup** above (the `pre-commit install` line). With the hooks installed, every `git commit` runs the ratified hook set from `.pre-commit-config.yaml`:

- **Generic hygiene** — `trailing-whitespace`, `end-of-file-fixer`, `check-yaml`, `check-json`, `check-toml`, `check-added-large-files`, `check-merge-conflict`, `mixed-line-ending` (normalizes to LF, except the CRLF files listed under [Line endings](#line-endings)).
- **Python** — `ruff` (lint, `--fix`) and `ruff-format`, then `mypy`. The hooks run the same ruff and mypy versions as `pip install -e ".[dev]"` and CI, and the mypy hook pins the dev lock's versions of the libraries it lists: the exact pins in `pyproject.toml`, the hook revs and the CI locks move together (see [Bumping ruff](scripts/ci/README.md#bumping-ruff) and [Bumping mypy](scripts/ci/README.md#bumping-mypy)).
- **Markdown / YAML** — `markdownlint` and `yamllint`.
- **Secrets** — `gitleaks`.
- **Commit message** — `conventional-pre-commit` (commit-msg stage, enforcing Conventional Commits).
- **Conformity corpus** — `conformity-corpus-perwrite`, the single per-Write matcher-corpus runner that fires the mechanical conformity bars over the git-tracked tree under `--strict` (a blocking finding fails the commit; advisory matchers report but do not gate).
- **GitHub Actions** — `actionlint`.

To run every hook against the entire working tree on demand (useful before opening a pull request, or after pulling new hooks via `pre-commit autoupdate`):

```bash
pre-commit run --all-files
```

### Line endings

The repository normalizes line endings to **LF** in the index for every text file via `.gitattributes` (`* text=auto eol=lf` plus per-extension reinforcement on shell scripts, Python, Markdown, YAML, and so on). `shellcheck` reads the working-tree bytes directly and surfaces SC1017 literal-CR errors when those bytes are CRLF; consequently the working tree must also be LF for the gate at `src/apothem/rules/code-craft-shell.md` M13.7 to pass clean.

Windows batch and PowerShell script files are the one working-tree exception. `.gitattributes` checks out `*.ps1`, `*.bat`, and `*.cmd` with CRLF (`text eol=crlf`), whatever `core.autocrlf` is set to; their index copies stay LF. PowerShell data and module files (`*.psd1`, `*.psm1`) are not in this set and stay LF. Three files name this CRLF set, and a change to it must update all three together (`tests/unit/test_crlf_set_sync.py` fails when they disagree):

- `.gitattributes`: the `text eol=crlf` lines.
- `.editorconfig`: the `[*.{ps1,bat,cmd}]` section with `end_of_line = crlf`.
- `.pre-commit-config.yaml`: the `mixed-line-ending` hook's `exclude: '\.(bat|cmd|ps1)$'`, so the hook does not rewrite those files to LF.

**Windows contributors:** before cloning, set the local Git config so the working tree honors the LF index without per-checkout CRLF conversion:

```bash
git config --global core.autocrlf input
# Then clone normally.
```

If you cloned with `core.autocrlf=true` already in effect (the Git-for-Windows default), flush the working tree to LF after toggling the config:

```bash
git config core.autocrlf input
git rm --cached -r .
git reset --hard
```

The `core.autocrlf=input` setting keeps committed files LF-only while leaving locally-edited files untouched on commit, which is the contract the rest of the toolchain expects.

## Repository Layout — Where Things Live

The most common onboarding trap: several **root-level** directories look like
the authoritative source cohorts, but they are thin **distribution wrappers**
generated or maintained for each tool's native plugin/extension format. The
single source of truth a contributor edits lives under `src/apothem/`.

### Authoritative cohorts — edit these

Everything Apothem ships is authored once under `src/apothem/` and converted to
each tool's native surface at install/materialize time:

| Path | Holds |
| ---- | ----- |
| `src/apothem/commands/` | Slash-command definitions (`.md`) |
| `src/apothem/agents/` | Sub-agent definitions (`.md`) |
| `src/apothem/skills/` | Skills, one folder per skill with a `SKILL.md` entry point |
| `src/apothem/rules/` | Behavioral instruction files (`.md`) |
| `src/apothem/hooks/` | Shared hook scripts and message contexts |
| `src/apothem/output-styles/` | Output-style definitions |
| `src/apothem/statuslines/` | Statusline definitions |
| `src/apothem/templates/` | Plan-suite and ledger templates |
| `src/apothem/harnesses/<name>/templates/` | Per-harness output templates |
| `src/apothem/cli/` | Click CLI (`install`, `uninstall`, `update`, `verify`, …) |
| `src/apothem/harnesses/` | One sub-package per harness adapter |
| `src/apothem/conformity/` | Pre-emission conformity validators |
| `src/apothem/schemas/` | Schemas and fixture files |

If you are changing what a command, agent, skill, rule, or hook *does*, the file
you edit is under `src/apothem/` — never under a root-level wrapper.

### AI-instruction surfaces — keep the three in lockstep

Three root-level files carry the repo-internal agent-instruction canon and must
stay semantically equivalent: [`AGENTS.md`](AGENTS.md) is the canonical voice,
and [`CLAUDE.md`](CLAUDE.md) (Claude Code) and
[`.github/copilot-instructions.md`](.github/copilot-instructions.md) (GitHub
Copilot) mirror it. When you change a shared discipline — plans locality,
authorship headers, naming, session closure, the operating loop, the synthesis
posture — update all three in the same change-set. Editing one and leaving the
others stale reintroduces the fix-in-one-place-missed-in-many drift Apothem
exists to eliminate.

### Distribution surfaces — generated/wrapper, do not edit logic here

The following root-level surfaces exist so each tool can discover and install
Apothem through its own native plugin/extension mechanism. They package or point
at the authoritative cohorts; they do not contain the logic you edit:

| Surface | Role |
| ------- | ---- |
| `.claude-plugin/marketplace.json` | Claude Code plugin-marketplace entry; its plugin `source` is `plugins/claude-code/`. The repository root is not a plugin and carries no `plugin.json`. |
| `plugins/claude-code/` | The Claude Code plugin package, manifest included — generated from the source cohorts (see the regeneration checklist below) |
| `commands/apothem.toml` | A single passthrough slash-command that shells out to the engine, for the tool whose native commands are TOML files |
| `plugins/apothem/` | The bundled plugin tree for the tool that consumes a local plugin source (carries the root `plugin.json`, a `.codex-plugin/plugin.json` compatibility fallback, and one hand-authored entry skill under `skills/apothem/`) |
| `.agents/plugins/marketplace.json` | The plugin-marketplace entry that points at `plugins/apothem/` |
| `gemini-extension.json` | Gemini CLI extension manifest |
| `qwen-extension.json` | Qwen Code extension manifest |
| `qwen-commands/` | A single passthrough slash-command (`apothem.md`) that shells out to the engine, loaded by `qwen-extension.json` |
| `vscode-extension/` | VS Code-family extension package (`package.json`, `extension.js`, icon) |
| `bin/apothem.mjs` | The npm shim — a Node launcher that locates Python and runs `python -m apothem` (see `bin/README.md`) |

Treat these as packaging. A change to behavior belongs in `src/apothem/`; the
distribution surfaces are then refreshed per the checklist below.

## Editing a Cohort → Regenerate Manifests

When you **add, rename, or remove** a command, agent, or skill under
`src/apothem/`, the generated distribution surfaces must be regenerated **in the
same change-set**, then the gates must pass. Run these from the repository root:

```bash
# 1. Regenerate the Claude Code plugin package (plugins/claude-code/,
#    manifest included) from apothem.lib.plugin_tree.
python scripts/dev/assemble_plugin_tree.py

# 2. Regenerate the docs reference inventory (source-generated reference pages).
#    The generator imports Markdown packages from site/node_modules, so install
#    them once first; without them it stops and names this command.
npm ci --prefix site
node site/scripts/update-reference-inventory.mjs

# 3. Regenerate the behavior-diff golden corpus.
python scripts/dev/regen-behavior-goldens.py

# 4. Run the conformity gate and the test suite.
python -m apothem.conformity.gate --all .
make test
```

In step 1, `apothem.lib.plugin_tree` is the canonical generator, and
`python scripts/dev/assemble_plugin_tree.py --check` (run in CI) fails if the
committed `plugins/claude-code/` tree, its `.claude-plugin/plugin.json`
included, drifts from its output. Steps 2 and 3 are run by `node` and the dev script
respectively. The behavior-diff and docs-drift gates run in CI and will block a
PR whose generated surfaces drifted from the source cohorts.

Step 3 writes the same bytes on Windows and Linux, so a regeneration
changes only the goldens your edit affects. It stops without writing anything
when the capture would depend on your machine: an interpreter started with
`-OO` or `-v` (or `PYTHONOPTIMIZE=2` / `PYTHONVERBOSE`), a Click or Rich version
outside the `pyproject.toml` requirement, or entries git ignores in the
`src/apothem/` directories the installer copies (a `.DS_Store`, an editor
backup, a directory left holding only `__pycache__` after a branch switch). It
names each problem; fix it and run the step again. When git is not on `PATH`,
or the tree has no `.git`, it skips the ignored-entry check with a warning.

## Issue Filing

Before opening a new issue, search the existing issues — including closed ones — to confirm the topic is not already tracked. Templates live under [`.github/ISSUE_TEMPLATE/`](./.github/ISSUE_TEMPLATE/) and cover four classes:

- **Bug report** — unexpected behavior, regression, or incorrect output.
- **Feature request** — new capability, rule, skill, command, or hook.
- **Documentation** — gaps, errors, or improvements in the docs.
- **Question** — usage, configuration, or support questions.

Pick the closest template and fill every prompted field; the template structure is what reviewers rely on to triage quickly.

**Security issues do not belong in the public issue tracker.** Report vulnerabilities through the private channel documented in [`SECURITY.md`](./SECURITY.md).

## Pull Request Submission

The project uses a **fork-and-PR** workflow against the `main` branch.

1. Fork the repository on GitHub.
2. Create a feature branch on your fork (see *Branching strategy* below).
3. Make your changes; commit with sign-off (see *Sign-off / DCO* below).
4. Push the branch to your fork and open a pull request against `main`.

**One logical change per PR.** A PR that bundles a refactor, a feature, and a doc update is harder to review and harder to revert. Split unrelated work into separate PRs.

The PR description must include:

- **What** the change does, in one or two sentences.
- **Why** the change is being made — link the originating issue (`Fixes #123`, `Closes #456`).
- **Verification** — exactly which commands you ran locally and what their outcomes were.

The canonical PR shape is captured in [`.github/PULL_REQUEST_TEMPLATE.md`](./.github/PULL_REQUEST_TEMPLATE.md); GitHub will populate it automatically when you open the PR.

### Tests for new functionality

A pull request that adds functionality MUST add tests for it in the same pull request, and a bug fix MUST add a regression test that fails without the fix. Put the tests under [`tests/`](./tests/) beside the existing tests for the same area, and describe the cases they cover under **Test plan** in the pull request description. A change that cannot be tested automatically says so in the Test plan and lists the manual steps used instead. The coverage floors in `pyproject.toml` are never lowered to make a change pass.

## Branching Strategy

- Branch off the latest `main`.
- Name branches `type/short-description`, where `type` is a Conventional Commits type and the description is kebab-case: `fix/hook-timeout-windows`, `feat/add-ratify-skill`, `docs/contributing-guide`.
- Before opening the PR, rebase on top of the current `main` so your history is linear and conflicts are resolved on your branch rather than during merge.

```bash
git fetch origin
git rebase origin/main
```

Avoid long-lived branches — short feedback cycles produce better reviews.

## Commit Message Convention

Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/):

```text
type(scope): subject

Optional body explaining the why behind the change.
Wrap the body at ~72 characters per line.

Signed-off-by: Your Name <you@example.com>
```

Recognized types:

| Type       | Use for                                                      |
| ---------- | ------------------------------------------------------------ |
| `feat`     | New user-facing capability                                   |
| `fix`      | Bug fix                                                      |
| `docs`     | Documentation-only changes                                   |
| `chore`    | Tooling, build, dependency updates with no behavioral impact |
| `refactor` | Internal restructuring with no behavioral change             |
| `test`     | Adding or refining tests                                     |
| `ci`       | CI workflow and pipeline changes                             |
| `perf`     | Performance improvements with no behavioral change           |
| `build`    | Build system, packaging, or distribution changes             |
| `style`    | Formatting-only changes with no logic impact                 |
| `revert`   | Reverting a previous commit                                  |
| `release`  | Release mechanics (version bump, changelog roll)             |

This set matches the `conventional-pre-commit` commit-msg hook in
`.pre-commit-config.yaml`, which rejects any commit message whose type is not
listed above.

Keep the **subject line under 72 characters**, in the imperative mood (`add hook timeout guard`, not `added` or `adds`). Use the body to explain the *why* — the *what* should already be visible in the diff.

## Code-Review Expectations

Every PR requires:

- **Review by a maintainer** listed in [`.github/CODEOWNERS`](./.github/CODEOWNERS). Branch protection on `main` requires 0 approving reviews while the project has one maintainer, because GitHub does not let a pull request author approve their own pull request. The [Branch protection](https://apothem.ahmedgad.com/docs/security/branch-protection-ruleset/) page records the live settings.
- **All CI checks passing** — the ecosystem-validation sweep, the test suite, and any pre-commit hooks wired into CI.
- **Squash-merge** is the default strategy; the squashed commit message is derived from the PR title and description, so make those publish-quality. The repository's squash default takes the PR title, and the PR Title check requires the title plus ` (#<number>)` to fit 72 characters; retitle a Dependabot pull request whose title is longer before merging it.

Reviewers aim to respond within **5 business days**. If a PR is blocked on a review longer than that, a polite ping on the PR is welcome.

## Sign-off / DCO

Every commit must carry a `Signed-off-by` trailer per the [Developer Certificate of Origin](https://developercertificate.org/):

```text
Signed-off-by: Your Name <you@example.com>
```

Use the `-s` flag to add the trailer automatically:

```bash
git commit -s -m "feat(rules): add performance budget for hooks"
```

Enforcement happens at pull-request time: the `DCO` workflow ([`.github/workflows/dco.yml`](./.github/workflows/dco.yml)) runs on every PR targeting `main` and fails when any commit in the PR range lacks a `Signed-off-by: Name <email>` trailer. No local pre-commit hook checks the trailer, so add it yourself at commit time with `-s`. If the workflow flags a missing trailer, repair the branch with:

```bash
git commit --amend --signoff     # last commit only
git rebase --signoff HEAD~N      # the last N commits
```

## License Acknowledgement

This project is released under the [MIT License](./LICENSE) with copyright held by Ahmed G. Gad. By submitting a contribution, you agree that your work is licensed under the same MIT terms and that you have the right to make that grant — which is precisely what the DCO sign-off attests.

## Getting Help

- **Discussion and questions** — open a thread under [GitHub Discussions](https://github.com/ahmed-g-gad/apothem/discussions).
- **Bug reports and feature requests** — file an issue using the templates in [`.github/ISSUE_TEMPLATE/`](./.github/ISSUE_TEMPLATE/).
- **Security disclosures** — follow the private reporting process in [`SECURITY.md`](./SECURITY.md).

Welcome aboard.
