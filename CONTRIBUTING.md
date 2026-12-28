# Contributing to Apothem

Contributions of every size are welcome: a rule, a hook, a harness adapter, a clearer page, a
test. Before a larger change, open an issue or a
[discussion](https://github.com/ahmed-g-gad/apothem/discussions).

Everyone who takes part follows the [Code of Conduct](./CODE_OF_CONDUCT.md). Report a conduct
concern, or a vulnerability, in private through the channel in [`SECURITY.md`](./SECURITY.md),
never in a public issue.

## Development environment setup

You need **Python 3.10 or newer**.

```bash
git clone https://github.com/<your-username>/apothem.git    # your fork
cd apothem
git remote add upstream https://github.com/ahmed-g-gad/apothem.git

python -m venv .venv
source .venv/bin/activate          # Linux, macOS
# .venv\Scripts\Activate.ps1       # Windows PowerShell

pip install -e ".[dev]" pre-commit    # or: uv pip install -e ".[dev]" pre-commit

pre-commit install --hook-type pre-commit --hook-type commit-msg
```

The second hook type checks your commit messages; a plain `pre-commit install` leaves it out.

Check that the tools work:

```bash
python -m pytest --collect-only -q | tail -1
python -m apothem.conformity.gate --all .
pre-commit run markdownlint --all-files
```

### Routine verification

Run these before you open a pull request:

| Command | Without `make` | Checks |
| ------- | -------------- | ------ |
| `make lint` | `python -m ruff check .`<br>`python -m ruff format --check .`<br>`python -m mypy` | Lint, format and types |
| `make validate` | `python -m apothem.conformity.gate --all --strict` | Every standalone conformity check |
| `make validate-ecosystem` | `python scripts/dev/validate_ecosystem.py` | Frontmatter, registries and cross-references |
| `make test` | `python -m pytest` | The full test suite |

CI runs the same checks. For one conformity check, use
`python -m apothem.conformity.gate --check <name>`; `--list` prints the names.

### Tests and the real home

Never run Apothem's installers or adapters against your real home folder from a test, a script
or an assistant. Do one of these instead:

- Put the code in a pytest test under [`tests/`](./tests/). `tests/conftest.py` points the
  home, the install ledger and the backup folder at temporary folders.
- In a script, point `HOME`, `USERPROFILE` and every Apothem folder at a new temporary folder
  **before** you import Apothem.

While pytest runs, Apothem also refuses to write to its own folders and the harness folders in
the account's real home, and raises `RealHomeWriteError`. That does not cover folders moved by
`CODEX_HOME`, `CLAUDE_CONFIG_DIR`, `HERMES_HOME`, `LOCALAPPDATA` or `XDG_CONFIG_HOME`, the hook
state folder, programs that are not Python (the shell installers, `pwsh`, `git`), or anything outside pytest.

New code that changes files in those folders outside `atomic_io` and the install driver's
target check MUST call `refuse_real_home_write` first. [`tests/README.md`](./tests/README.md)
has the details.

### Pre-commit hooks

Every `git commit` runs the hooks in `.pre-commit-config.yaml`:

- **File hygiene**: whitespace, final newline, line endings, YAML, JSON and TOML syntax, merge
  markers, and files over 500 KB.
- **Python**: `ruff` (with `--fix`), `ruff-format` and `mypy`, at the versions `pyproject.toml`
  pins. The pins, the hook versions and the CI locks move together; see
  [Bumping ruff](scripts/ci/README.md#bumping-ruff) and
  [Bumping mypy](scripts/ci/README.md#bumping-mypy).
- **Other files**: `markdownlint`, `yamllint` and `actionlint`.
- **Secrets**: `gitleaks`.
- **Conformity**: `conformity-corpus-perwrite` runs the per-write checks over the tracked files.
  A blocking finding stops the commit; an advisory one is only shown.
- **Commit message**: `conventional-pre-commit`.

To run them all by hand, for example after `pre-commit autoupdate`:

```bash
pre-commit run --all-files
```

### Line endings

Every text file is committed and checked out with LF, except `*.bat` and `*.cmd`, which are
committed with CRLF because `cmd.exe` can miss a label in a batch file with LF endings. This holds
on Windows whatever `core.autocrlf` says, so there is nothing to set.

Three files name the CRLF set. Change them together, or `tests/unit/test_crlf_set_sync.py`
fails:

- `.gitattributes`: the `*.bat` and `*.cmd` lines, which set `-text`.
- `.editorconfig`: the `[*.{bat,cmd}]` section.
- `.pre-commit-config.yaml`: the `exclude` of the first `mixed-line-ending` hook and the `files` of
  the second.

In `.gitattributes`, a line that sets `text` or `eol` also carries `eol=lf`. Claude's plugin directory
reports a line that does not, and `gitattributes-presence-grep` checks it.

### Comments and docstrings

Apothem follows the rule it ships,
[`code-craft-comments.md`](./src/apothem/rules/code-craft-comments.md). That rule says what the
documentation of a file and of each function holds. Here is the form it takes in this repository:

| Where | Form |
| ----- | ---- |
| Python function or method | A summary line, then prose, then `Args:`, `Returns:` or `Yields:`, `Raises:` and `Example:`, in that order. Types stay in the signature. |
| Python class or record | An `Attributes:` list, or a comment above each field. Constructor parameters go on the class. |
| Python constant | A comment above it, starting with `#` or `#:`. A comment above a group covers the group. |
| Python test | The name says the behavior. Add a docstring when the name cannot give the reason or the setup. |
| Shell script | A header with purpose, usage and environment variables. Above a function: `name ARG`, then what it prints, sets and returns. |
| PowerShell script | The same header. Above a function: its name, then the same facts. |
| JavaScript and TypeScript | A `//` header. `/** … */` above an export, `//` inside. |
| Workflow or other YAML | A header that says what starts it and what it does. A comment beside a value whose reason is not plain. |

In Python prose, write a parameter as `*name*`, code as ` ``name`` `, and another unit as
`` :func:`name` ``.

- **Every public function with parameters has an `Args:` section that names each one.** Exempt are
  a property, a function whose body is one `return`, and a click command, whose docstring is its
  help text.
- **Some docstrings are program output.** The docstring of a click command, of a conformity
  validator, of an audit scanner and of most scripts under `scripts/` is what `--help` prints. An
  edit there changes what a user reads, so check the help afterwards.
- **`tests/unit/test_docstrings.py` holds this for `src/apothem/` and `scripts/`.** It runs each
  `>>>` example, and fails when a public unit lacks a section that applies to it or when an `Args:`
  section and the signature disagree.
- **`docstring-sections-grep` lists public units with a missing part.** Run it alone with
  `python -m apothem.conformity.docstring_sections_grep .`.

## Where things live

**Edit `src/apothem/`.** Everything Apothem ships is written there once and converted for each
tool at install time. Several folders at the repository root look like sources but are packaging.

| Path | Holds |
| ---- | ----- |
| `src/apothem/commands/`, `agents/`, `rules/`, `output-styles/` | One Markdown file per command, helper, rule or output style |
| `src/apothem/skills/` | One folder per skill, with a `SKILL.md` |
| `src/apothem/hooks/`, `statuslines/` | Hook scripts and their messages; the statusline |
| `src/apothem/templates/` | Plan and ledger templates |
| `src/apothem/schemas/` | Schemas and their data files |
| `src/apothem/harnesses/` | One package per harness adapter, with its output templates in `<name>/templates/` |
| `src/apothem/cli/`, `conformity/`, `lib/` | The command line, the conformity gate and the shared code |

The [developer guide](https://apothem.ahmedgad.com/docs/developer-guide/) has the steps for each
kind of change, and each folder's `README.md` says how to work in it.

### Three instruction files that say the same

[`AGENTS.md`](AGENTS.md) holds the instructions for coding assistants that work on this
repository. [`CLAUDE.md`](CLAUDE.md) and
[`.github/copilot-instructions.md`](.github/copilot-instructions.md) mirror it. `CLAUDE.md` loads
`AGENTS.md` and repeats only the shared claims, in short. When you change a
shared discipline, such as plans locality, licensing, naming or session closure, update all three
in the same change.

### Packaging: do not change behavior here

| Surface | Role |
| ------- | ---- |
| `.claude-plugin/marketplace.json` | Claude Code marketplace entry. Its `source` is `plugins/claude-code/`; the repository root is not a plugin. |
| `plugins/claude-code/` | The Claude Code plugin, manifest included. Generated; see below. |
| `plugins/claude-directory/` | The smaller, text-only edition for Claude's plugin directory. Generated by the same script. |
| `plugins/apothem/` | The plugin for Codex and Grok Build: `plugin.json`, a `.codex-plugin/plugin.json` fallback, Grok Build's `.cursor-plugin/plugin.json`, and one hand-written skill in `skills/apothem/` |
| `.agents/plugins/marketplace.json` | The marketplace entry for `plugins/apothem/` |
| `gemini-extension.json`, `commands/apothem.toml` | Gemini CLI extension manifest, and its one command, which runs `apothem` |
| `qwen-extension.json`, `qwen-commands/` | Qwen Code extension manifest, and its one command, which runs `apothem` |
| `vscode-extension/` | VS Code-family extension |
| `bin/apothem.mjs` | The npm launcher. It finds Python and runs `python -m apothem`; see `bin/README.md`. |

### Root items we keep

Keep each of these where it is, for the reason given.

| Item | Why it stays |
| ---- | ------------ |
| `gemini-extension.json`, `commands/` | Gemini CLI installs the repository as the extension and reads both from its root. |
| `qwen-extension.json`, `qwen-commands/` | Qwen Code does the same. Its manifest names `qwen-commands/`, because `commands/` holds the Gemini TOML form. |
| `.claude-plugin/`, `.agents/`, `.cursor-plugin/`, `.grok-plugin/`, `plugins/` | The marketplace files point at `plugins/` by a path from the root. |
| `.apothem/` | Project memory, open items and handoff notes that a later session resumes from. Release archives leave it out. |
| `vscode-extension/` | It is published on its own, with its own manifest, readme and license. The release and publish workflows name this path. |
| `tools/` | Lockfiles for the npm tools CI installs. Dependabot cannot update them under `.github/`; the workflows and `dependabot.yml` name this path. See `tools/README.md`. |
| `.clusterfuzzlite/` | ClusterFuzzLite looks for its build files in this folder. |
| `PSScriptAnalyzerSettings.psd1` | The PowerShell lint settings, shared by CI and editors. |

`dist/` is not in the repository: a local package build makes it, git ignores it, and you can
delete it. `tests/unit/test_repo_root_entries.py` lists every item allowed at the root.

## Regenerate after you change `src/apothem/`

Some committed files are made from `src/apothem/`, and CI fails when one is out of date.
Regenerate them in the same pull request, from the repository root. Step 1 follows any change
there, because the plugin carries a copy of the package. Add steps 2 and 3 when you add, rename
or remove a command, helper or skill, or change what the command line or an install prints or
writes.

```bash
# 1. The Claude Code plugin
python scripts/dev/assemble_plugin_tree.py

# 2. The generated reference pages (npm ci is needed once)
npm ci --prefix site
node site/scripts/update-reference-inventory.mjs

# 3. The expected output that the behavior tests compare with
python scripts/dev/regen-behavior-goldens.py

# 4. Check
python -m apothem.conformity.gate --all .
make test
```

`python scripts/dev/assemble_plugin_tree.py --check` tests step 1 without writing.

Step 3 writes the same bytes on every system. It stops without writing, and names the problem,
when the result would depend on your machine:

- Python was started with `-OO` or `-v`, or with `PYTHONOPTIMIZE=2` or `PYTHONVERBOSE`.
- Your Click or Rich version is outside what `pyproject.toml` allows.
- A folder that the installer copies holds files git ignores, such as a `.DS_Store`, an editor
  backup, or a folder left with only `__pycache__` after a branch switch. Without git or a
  `.git` folder this check is skipped with a warning.

## Issue filing

Search the existing issues first, closed ones too. Then pick a
[template](./.github/ISSUE_TEMPLATE/) (bug report, feature request, documentation or question)
and fill in every field.

## Pull request submission

1. Fork the repository on GitHub.
2. Create a branch from the latest `main`. Name it `type/short-description`, with a
   [commit type](#commit-messages) and a kebab-case description, such as
   `fix/hook-timeout-windows`.
3. Make your change, with its tests. Keep to **one logical change per pull request**.
4. Commit with [sign-off](#sign-off-dco).
5. Rebase on the current `main`, push to your fork, and open a pull request against `main`:

   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

GitHub fills in the [template](./.github/PULL_REQUEST_TEMPLATE.md). The description must say:

- **What** the change does, in one or two sentences.
- **Why**, with a link to the issue (`Fixes #123`).
- **Verification**: the commands you ran and how each came out.

### Tests for new functionality

A pull request that adds functionality MUST add tests for it in the same pull request, and a bug
fix MUST add a regression test that fails without the fix. Put them under [`tests/`](./tests/)
beside the tests for the same area, and list the cases under **Test plan** in the description. If
a change cannot be tested automatically, say so there and list the manual steps you used. Never
lower the coverage floors in `pyproject.toml` to make a change pass.

## Commit messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```text
type(scope): subject

Why the change is needed. Wrap at about 72 characters.

Signed-off-by: Your Name <you@example.com>
```

Write the subject in the imperative (`add hook timeout guard`, not `added`) and keep it within 72
characters. Use the body for the reason; the diff shows the change. The commit-message hook
rejects any type not listed here:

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

## Code review

- **Checks**: every CI check must pass.
- **Review**: a maintainer from [`.github/CODEOWNERS`](./.github/CODEOWNERS) reviews every pull
  request. GitHub itself requires 0 approvals while the project has one maintainer, because
  authors cannot approve their own pull request.
  [Branch protection](https://apothem.ahmedgad.com/docs/security/branch-protection-ruleset/)
  lists the live settings.
- **Merge**: pull requests are squashed, and the title becomes the commit subject. The title plus
  ` (#<number>)` must fit in 72 characters, which the PR Title check enforces. Shorten a
  Dependabot title that is too long before you merge.

Reviewers aim to answer within **5 business days**. After that, feel free to ping the pull
request.

## Sign-off (DCO)

Every commit needs a `Signed-off-by` line, which states that you agree to the
[Developer Certificate of Origin](https://developercertificate.org/). `-s` adds it:

```bash
git commit -s -m "feat(rules): add performance budget for hooks"
```

No local hook checks it. The [`DCO` workflow](./.github/workflows/dco.yml) fails a pull request
to `main` with a commit that lacks it. To add it later:

```bash
git commit --amend --signoff     # the last commit
git rebase --signoff HEAD~N      # the last N commits
```

## License

Apothem is released under the [MIT License](./LICENSE), copyright Ahmed G. Gad. By contributing,
you agree that your work is licensed under the same terms and that you have the right to grant
that.

## Getting help

- Questions: [GitHub Discussions](https://github.com/ahmed-g-gad/apothem/discussions)
- Bugs and feature requests: [issues](https://github.com/ahmed-g-gad/apothem/issues)
- Vulnerabilities: [`SECURITY.md`](./SECURITY.md)
