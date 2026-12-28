---
name: pull-requests-and-ci
description: Why pull requests here fail CI, which generators to run first, size limits, and how merges behave
metadata:
  type: project
---

# Pull requests and CI

## Before the first push

- **Generated files.** After an edit under `src/apothem/`, run in this order: `scripts/dev/generate_skill_index.py`,
  `scripts/dev/sync_eval_rule_cases.py`, `scripts/dev/sync_anchor_disciplines.py`,
  `scripts/dev/assemble_plugin_tree.py` (then `--check`), `node site/scripts/update-reference-inventory.mjs`,
  `scripts/dev/regen-behavior-goldens.py`, `scripts/dev/regen-golden-plans.py`. Set `PYTHONPATH=src`.
- **Not covered by pytest or the conformity gate:** `python scripts/dev/validate_ecosystem.py --content-root
  src/apothem` and `python scripts/dev/check_readme_file_coverage.py --strict`. A new shipped file must be named in
  its folder's `README.md`.
- **Lint with the pinned `ruff`** from `pyproject.toml`. CI also runs
  `ruff check --select C901 --config "lint.mccabe.max-complexity=15" src/apothem/cli src/apothem/harnesses/_shared`,
  which is tighter than the repository bound.
- **Limits:** `install_driver_*` modules 700 lines, the `install_driver.py` facade 320 lines, a rule 24,000 bytes
  after conversion for Antigravity. `scripts/installer/install.sh` must fit in one 131,072-byte argument. Two open pull
  requests can each fit and overflow together.
- **`gitattributes_presence_grep` and other standalone checks** run only with
  `python -m apothem.conformity.gate --all --strict .`, not with the per-file gate.
- **New regular expressions:** time each one on repeated ambiguous input. CodeQL fails on exponential backtracking.
- **Imports inside functions count** in the import-cycle test. Reach a sibling through the `install_driver` facade.

## Documentation

- Every merge that touches `CHANGELOG.md` makes the next such pull request fail `reference-sync`, because the 12
  changelog pages are generated. Merge `main`, run the inventory script again and commit. With several agents, let
  one of them write the changelog entry at the end.
- An English page edit leaves 11 translations stale. CI does not report it: run
  `node site/scripts/translation-sources.mjs` (from `site/`: `node scripts/translation-sources.mjs --stamp <page>`).
- On a translated page, a link to another page keeps the English address and `#anchor`; a same-page anchor uses the
  translated heading. `scripts/dev/check_site_anchor_links.py` and `scripts/dev/check_built_docs_links.py` check it.
- General documentation prose must not name a tool brand; `plain-language-grep` allows it only on that tool's page,
  the README and the technical routes. Fenced code is exempt, inline code is not.
- A built page is `site/dist/<locale>/docs/<path>.html`. The `index.html` in the folder of the same name is a
  redirect stub, so a text search there finds nothing.

## Commits and titles

- The squash subject is the pull request title plus ` (#N)`, at most 72 characters. Keep titles to 64.
- Every commit needs `Signed-off-by`, merge commits included: `git merge --signoff --no-edit origin/main`. After a
  conflict, commit with `-s` and remove the `# Conflicts:` lines. A CRLF message file makes the check fail.
- An edit of a released `CHANGELOG.md` section needs a trailer `Changelog-Released-Edit: <version> <reason>` in the
  last paragraph of a commit message, beside `Signed-off-by`. A squash merge has to keep it.
- Because merges are squashed, prove that a branch landed by comparing trees, not with `git branch --merged`.

## Merging

- Auto-merge waits only for the required checks. Read the other checks before you arm it. Read the stored state from
  GitHub before you report it.
- `main` does not require an up-to-date branch. Two lockfile pull requests can pass alone and break together, so
  test them combined.
- Search open and recent pull requests by file before you start a fix or a translation round. Duplicates happened.
- Merging a change to `.github/dependabot.yml`, or closing its pull requests, makes Dependabot open new ones within
  minutes. Dependabot cannot open pull requests for npm manifests under `.github/`, so tool lockfiles stay in
  `tools/`.
- The build lockfile `scripts/release/requirements-build-linux.txt` is audited too. A new advisory there fails every
  pull request at once.

## Run times

`CI` and `CI Matrix` on `main`, successful push runs: about 1,010 job-minutes together and 69 minutes until both
ended (two runs of 26 December 2026). Compare a later change with these numbers.

## Known runner trouble

Find the cause first; re-run a job once at most, and only when the log shows runner trouble.

- The Windows `test_hook_contract.py` time budget, and any Windows job near its time limit with steady progress.
- `node.exe` cold start on Windows. CI warms it with `node -e 0` before pytest.
- Short jobs that end as cancelled with every step green, while the log shows StepSecurity timeouts.
- Re-running an old run cancels the newer CI run of the same branch.
