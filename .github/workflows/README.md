# CI Workflows

GitHub Actions workflow definitions for the `apothem` repository. Each `.yml`
file here is a self-contained workflow; its own top-of-file comment header is
the authoritative description of what it does and why. This README is the folder
index — it maps each workflow to its triggers and one-line purpose, and records
the conventions every file in this folder follows. A subfolder `README.md` does
not override the repository's branded root `README.md` on GitHub; only a
top-level `.github/README.md` would, and none exists.

## Workflows

| Workflow | Triggers | Purpose |
|----------|----------|---------|
| `ci.yml` | push (main), PR (main), dispatch | Twelve canonical check classes — lint, format-check, type-check, test matrix, coverage (the jobs `coverage shard 1 of 2` and `coverage shard 2 of 2` run in parallel, each on the half of the suite that `pytest --shard=K/2` keeps, measure all of `src/apothem`, and upload their coverage data as `coverage-data-1` and `coverage-data-2`; they start beside the `quality` cells rather than after them; the `coverage` job, the required check, combines the data, keeps the engine folders listed in `[tool.coverage.run] source` in `pyproject.toml`, holds them to their 80% floor, uploads the XML and HTML reports, and fails unless both shards passed), security-scan, supply-chain-scan, docs-build (the site's unit tests, the build, and `scripts/dev/check_built_docs_links.py` on the export: a translated page's links open the language's own page when the site could use it, and every `#fragment` lands), example-run, release-preflight, metrics (runs no tests: after both coverage shards pass, it combines their data over every package, holds the engine, conformity and audit packages each to its own floor, and uploads the `metrics.json` artifact; when a shard fails, GitHub skips it), and home-isolation (runs no tests: the coverage shards run with `HOME`, `USERPROFILE` and the four XDG base directories on empty folders and each uploads a list of what appeared in them, as `home-writes-1` and `home-writes-2`; the job fails and prints the paths if either list names one, and fails when a list is missing or a shard did not pass; it is not a required check). Release-preflight also runs `scripts/dev/validate_harness_convention_pins.py`, so a stale pin blocks the merge, and `claude plugin validate --strict` on the committed plugin (with the plugin directory's checks) and on the marketplace file, with the Claude Code version `tools/channel-smoke/` pins. |
| `ci-matrix.yml` | push (main), PR (main), dispatch | The macOS cells of the 3-OS × 6-Python `pytest` matrix, each running the whole suite via the in-repo reusable setup workflow, which installs the hash-locked `scripts/ci/requirements-ci-dev.txt`. The matrix is declared in full with its Ubuntu and Windows cells excluded, because `ci.yml`'s `quality` job runs the same suite on them from the same lock, for every change that starts this workflow. `tests/scripts/test_ci_matrix_split.py` fails when an excluded cell does not run there. |
| `ci-docs-stub.yml` | PR (main) | Documentation-only PR stub that reports the required `quality` / `coverage` contexts green; self-gates and fails if a gated code/config surface is present. The self-gate is `scripts/assert-docs-only.sh` in this folder: it lists the PR's changed files and exits non-zero when one is under a gated path, which `tests/scripts/test_required_check_coverage.py` keeps in step with `ci.yml`'s trigger `paths`. |
| `npm-shim.yml` | push (main), PR (main), dispatch | npm shim runtime-floor gate — runs `bin/apothem.mjs` on Node 18, 20, 22, 24 and 26 with Python 3.10: the missing-prerequisite error, `--version`, an isolated dry-run install, and the packed tarball through `npx`. |
| `clean-install-gate.yml` | push (main), PR (main), dispatch | Clean-machine install gate — one-shot installer shell-compat across documented shells, plus a hermetic clean-runner install and built-wheel smoke. |
| `installer-lint.yml` | PR (main), dispatch | Runs the Static Site build's two installer lint commands on `scripts/installer/` for every PR: `shellcheck --severity=error` on the `.sh` scripts and `Invoke-ScriptAnalyzer` with `PSScriptAnalyzerSettings.psd1` on the `.ps1` scripts. A finding fails the PR instead of stopping the Pages deploy after merge. `tests/integration/test_installer_lint_workflow.py` keeps the two workflows' commands identical. |
| `installer-real-cosign.yml` | PR (main; paths: `scripts/installer/**`, `tests/integration/test_release_bundle_real_cosign.py`, `tests/_shared/release_fixture.py`, `tests/fixtures/release-v1.5.0/**`, `pyproject.toml`, `scripts/ci/requirements-ci-dev.txt`, this workflow), dispatch | Runs `tests/integration/test_release_bundle_real_cosign.py` against real cosign v2.6.6 and v3.1.6 (matrix, installed with the `sigstore/cosign-installer` pin `release.yml` uses): the published v1.5.0 release bundle must verify with the identity `install.sh` builds and the commit check it passes (`--certificate-github-workflow-sha`, the release tag's commit), and fail for another tag's identity, another commit, or a crafted bundle. The installers' own release-mode tests use a stub cosign, so this is the check against the real verifier. The job fails when the test is skipped, fails or errors. Not a required check, so it carries a `paths:` filter. |
| `channel-smoke.yml` | schedule (weekly), PR (paths: `tools/channel-smoke/**`, `scripts/ci/requirements-ci-prereqs.txt`, this workflow, `scripts/dev/channel_smoke.py`), dispatch | Runs every documented install channel the way an anonymous new user would — clean runner, documented prerequisites only, isolated home, no credentials — via `scripts/dev/channel_smoke.py`. The harness CLIs install with `npm ci` from `tools/channel-smoke/package-lock.json`. Run it after a visibility change, a release, or an install-docs change; it also runs on a pull request that changes that lockfile, this workflow or its script, so a Dependabot update to the harness CLIs is smoked before it merges. |
| `harness-matrix.yml` | push (main), PR (main), dispatch | Per-harness install + verify matrix fanning across all 20 registered adapters (build wheel → install → verify → uninstall in a sandbox home). |
| `conformity.yml` | push (main), PR (main), schedule (weekly), dispatch | Outward-conformity fixture sweep in strict mode over the user-scope ecosystem tree; fails on any per-fixture per-mandate `fail` cell. |
| `docs-drift.yml` | push (main), PR (main), dispatch | Documentation drift gate — forbids a root `docs/` tree and fails on any diff after regenerating the source-generated reference pages. |
| `fuzzing.yml` | PR (paths: `src/apothem/**`, `tests/fuzz/**`, `.clusterfuzzlite/**`, this workflow), schedule (daily), dispatch | ClusterFuzzLite fuzzing of the five Atheris targets in `tests/fuzz/`, built by `.clusterfuzzlite/` in the digest-pinned OSS-Fuzz Python image. A pull request is fuzzed for five minutes (code-change mode), with every target kept (`keep-unaffected-fuzz-targets`, as no coverage report is saved for ClusterFuzzLite to choose targets by), and fails on any crash it finds, an old one too, as no build from `main` is uploaded to tell them apart; the daily run fuzzes for fifteen minutes (batch mode) and saves the corpus and any crash as run artifacts, which the next pull-request run starts from. Needs `contents: read` and `actions: read` only. |
| `codeql.yml` | push (main), PR (main), schedule (weekly), dispatch | CodeQL SAST over the Python source and the Actions workflows; uploads SARIF to the Security tab. |
| `zizmor.yml` | push (main), PR, dispatch | Static analysis of every workflow for template injection, credential persistence, unpinned actions, and excessive permissions; uploads SARIF. |
| `scorecard.yml` | push (main), schedule (weekly), dispatch, branch_protection_rule | OpenSSF Scorecard analysis; publishes to the OpenSSF API and uploads SARIF to the Security tab. Runs the action with `file_mode: git`, so Scorecard reads a clone that includes `.github/`. Maintainer annotations live in `.scorecard.yml` at the repository root, where either file mode finds them. |
| `dco.yml` | PR (main), dispatch | Developer Certificate of Origin enforcement — requires a `Signed-off-by` trailer on every PR commit. |
| `markdown-lint.yml` | push (main), PR (main), dispatch | Runs the markdownlint pre-commit hook over every tracked Markdown file with the version `.pre-commit-config.yaml` pins and the policy in `.markdownlint.json`, so a Dependabot hooks update is linted before it merges. |
| `pr-title.yml` | PR (main), including title edits | Checks that the squash-merge subject (`<title> (#<number>)`) fits the 72-character Conventional Commits cap, with `scripts/dev/check_pr_title_squash_length.py`. Retitling a pull request re-runs it, and the repository's squash default takes the PR title, so a long Dependabot title is fixed by a retitle before merging. |
| `dependency-review.yml` | PR (main) | Blocks PRs that introduce dependencies with known vulnerabilities or disallowed licenses, evaluated against the manifest/lockfile diff. |
| `pip-audit.yml` | push (main), PR, schedule (weekly), dispatch | Weekly `pip-audit` CVE scan of the resolved-latest dependencies (pip-audit resolves `.[dev]` itself, so no workflow `pip install` runs), the frozen vendored closure, the hash-locked release build tooling, the hash-locked CI pip, and the nine hash-locked CI locks (the four dependency locks and the five tool locks), plus a PR/push gate on changes to them. Every audit asks the OSV service, which lists GitHub's advisories sooner than the PyPI feed, and runs on Python 3.12. |
| `npm-audit.yml` | push (main), PR, schedule (weekly), dispatch | Weekly `npm audit` of the documentation site's dependency tree and the two tool lockfiles (`tools/vsce`, `tools/channel-smoke`), plus a PR/push gate on each. A pull request that changes a tool lockfile also installs it, and one that changes `tools/vsce` also packages the VS Code extension and runs the vsce release tests and the lockfile-location test (`tool-lockfile-tests` job), because such a pull request runs no `ci.yml` job. Sibling of `pip-audit.yml`, whose path filters cover the Python surface only — without this the npm tree is unaudited. Fails on high/critical. |
| `license-audit.yml` | push (main), PR, schedule (weekly), dispatch | Scans the hash-locked runtime dependency closure (`scripts/ci/requirements-ci-runtime.txt`) for copyleft or otherwise MIT-incompatible licenses, with `pip-licenses` installed from its own hash-locked file (`scripts/ci/requirements-ci-pip-licenses.txt`); mirrors the dependency-review allow-list. |
| `reuse.yml` | push (main), PR, schedule (weekly), dispatch | `reuse lint` over the whole tree on every change: every file is covered by a `REUSE.toml` annotation, every `LICENSES/` text is used, and every SPDX expression parses. A release needs it green. |
| `evals.yml` | dispatch only (runs when the `RUN_PAID_EVALS` variable is `true`) | Behavioural eval suite under `evals/` with `claude plugin eval` against a staged copy of the plugin package. Billed per run: the cost ceiling, the model, the judge model and the CLI version are required inputs; uploads `eval-results`. |
| `badges.yml` | workflow_run (CI completed on main), dispatch | Generates the shields.io endpoint JSONs after CI completes and uploads them as the `badges` artifact for the static site to serve. |
| `release.yml` | push (tag `v*.*.*`) | Release orchestration — check the harness convention pins, build sdist + wheel, package the VS Code extension (`apothem.vsix`) in its own job with vsce from the `tools/vsce` lockfile, SBOM, cosign signature, SLSA provenance, then publish the GitHub Release with every artifact attached. |
| `publish-npm.yml` | push (tag `v*.*.*`), dispatch | Publishes `@ahmed-g-gad/apothem` to registry.npmjs.org via npm trusted publishing (OIDC) with provenance; no registry token is stored or read. |
| `publish-vscode.yml` | push (tag `v*.*.*`), dispatch | Packages the extension into a `.vsix` with vsce from the `tools/vsce` lockfile and publishes to the Visual Studio Marketplace; gated on the `VSCODE_MARKETPLACE_READY` variable plus one credential: `VSCE_AUTH=oidc` (Marketplace Trusted Publishing, `vsce publish --oidc`; the job checks that the locked vsce supports it), `VSCE_AUTH=entra` with `AZURE_CLIENT_ID` and `AZURE_TENANT_ID` (a short-lived Microsoft Entra ID token through a GitHub OIDC federated credential), or the `VSCE_PAT` secret. The first two store no secret. The credential is a switch, not an automatic retry. On the Entra route, a dispatch with `dry_run` signs in and verifies publisher access without publishing; on the other routes it only warns that nothing was verified. |
| `cloud-copy.yml` | push (main), dispatch | Copies the tracked files to the maintainer's cloud storage with a pinned, checksum-verified rclone; runs only when the `CLOUD_COPY_READY` variable is `true`, never on a fork. The login is the `CLOUD_COPY_RCLONE_CONF` secret of the `cloud-copy` environment. A dispatch is a dry run by default. A run that would remove more files than its limit stops first, and removed or replaced files are kept in the copy's `removed/` folder. Same body as `src/apothem/templates/cloud-copy-workflow.yml`. |
| `publish-static-site.yml` | push (main), dispatch | Builds the Next.js + Fumadocs site, stages the canonical install scripts and badges, lints the staged scripts with the commands `installer-lint.yml` runs on every PR, and deploys to apothem.ahmedgad.com via GitHub Pages. Only a run on `main` deploys. A dispatch from another branch runs the build job alone, as a dry run. |
| `harness-convention-monitor.yml` | dispatch, before each release | Enforces the 90-day freshness cadence on each adapter's `STANDARD-CONVENTION-PIN.md`; reports a drift alert when a pin is missing, malformed, future-dated, or stale. A second job runs `scripts/dev/check_vendor_urls.py` over every vendor URL the pins and harness templates cite and reports any that has moved or died; a timeout or a passing outage is listed but does not count. A host whose name resolves only to an address no server can hold, such as 0.0.0.1, gets no request: the run carries a warning for it, and the issue lists its URLs to check by hand. A third check runs `scripts/dev/check_vendor_releases.py` over the release channels in `scripts/dev/vendor-release-channels.json` (npm dist-tags, GitHub releases, PyPI projects, and installer addresses whose redirect target is watched) and reports a new major version, a release past a trigger the file names, an installer that redirects somewhere new, or a channel that no longer exists; a newer minor or patch version and an unreachable registry are listed but do not count. Its check job holds only `contents: read`, because it sends the job's `GITHUB_TOKEN` to the GitHub API, and a separate job with `issues: write` files the issue, which says why when the check could not run. Each check keeps one open issue and comments on it rather than filing another. |
| `reusable-python-setup.yml` | workflow_call, dispatch | Reusable Python setup + dependency-install building block callers invoke via `uses: ./.github/workflows/reusable-python-setup.yml`; not a standalone gate. It installs the `scripts/ci/requirements-ci-*.txt` file named by its `requirements-file` input with `--require-hashes`, then the package with `--no-deps -e .`. |

## Conventions

- **SHA-pinning.** Every action `uses:` reference is pinned by 40-character
  commit SHA followed by a `# vMAJOR.MINOR.PATCH` version comment. Dependabot
  (`.github/dependabot.yml`) proposes SHA bumps weekly and rewrites the version
  comment; a bump lands only when a maintainer merges it. One documented exception exists in `release.yml`:
  the SLSA reusable generator is trust-anchored on its per-tag attestation
  (Sigstore policy forbids SHA-pinning trusted reusable workflows), and that
  `uses:` line carries an `action-pinning-exempt:` marker. `.github/zizmor.yml`
  records the same exception as zizmor's only `ref-pin` policy.
- **Branch-protection required checks.** `main` uses a classic branch
  protection rule, not a ruleset. The
  [Branch protection](https://apothem.ahmedgad.com/docs/security/branch-protection-ruleset/)
  page (`site/content/docs/security/branch-protection-ruleset.mdx`) lists the
  exact required contexts and is the authoritative record. The live required
  checks are `ci.yml`'s `quality / <os> / py<ver>` matrix (`ubuntu-latest` and
  `windows-latest`, Python 3.10 to 3.14; the two `py3.15` contexts wait for
  the maintainer to add them), `ci.yml`'s `coverage`, and `dco.yml`'s `Require Signed-off-by`.
  Each Windows Python version runs as two `quality` shard cells, which are
  not required; the `quality-windows` job reports the required
  `quality / windows-latest / py<ver>` contexts and fails unless every
  `quality` cell passed.
  Three more workflows declare, in their own headers, that their jobs are
  required checks, and the maintainer intends to add them, but they are not in
  the live set yet: `clean-install-gate.yml` (the `installer-shell-compat`,
  `clean-install-gate`, and `wheel-smoke` cells), `harness-matrix.yml`
  (`matrix (<name>)`), and `installer-lint.yml` (`installer-lint`). Until then
  a failure in them does not block a merge. A required check is never gated by
  a `paths:` filter on its pull-request trigger — a skipped required check can
  never report and would silently gate nothing — which is why `dco.yml`,
  `clean-install-gate.yml`, `installer-lint.yml`, and the `harness-matrix.yml`
  pull-request trigger run on every PR to `main`, and `ci-docs-stub.yml`
  reports the required contexts green on a documentation-only PR that never
  runs the real jobs.
- **Public-only security scans.** Code scanning and dependency review are free
  on public repositories and need GitHub Code Security on private ones, and
  Scorecard needs public access to the repository. The jobs and steps that
  depend on them run only when `github.event.repository.private == false`:
  `codeql.yml`, the `review` job in `dependency-review.yml`, `scorecard.yml`,
  `zizmor.yml`, and the Trivy scan and SARIF upload in `ci.yml`. On a private
  repository they are skipped rather than failed, and they run again unchanged
  once the repository is public. None of them is a required check, so a skip
  never blocks a merge. The other gates, including pip-audit, npm audit, the
  license audit, and gitleaks, run in both states.
- **Least privilege.** Each workflow declares a `contents: read` baseline at the
  workflow scope, with one exception: `channel-smoke.yml` declares
  `permissions: {}` at the top level and grants `contents: read` on its jobs
  (see its header). Per-job overrides escalate a scope (`security-events: write`,
  `id-token: write`, `issues: write`, `pages: write`) only where a step needs
  it. No job uses write-all.
- **Runner hardening.** Every job's first step is `step-security/harden-runner`;
  jobs with a small, stable endpoint set (`cloud-copy.yml`, `dco.yml`, `dependency-review.yml`,
  `installer-lint.yml`, `pr-title.yml`, `scorecard.yml`) set
  `egress-policy: block` with an explicit allowlist, and the rest run `audit`. `zizmor.yml` and
  `license-audit.yml` stay on `audit` because their endpoint sets are not
  stable enough to allowlist without false-failing the job.
- **Concurrency.** Each workflow except the reusable `reusable-python-setup.yml`
  declares a `concurrency` group keyed on the ref; the reusable workflow
  declares none and runs inside its caller's group. Release and publish
  workflows set `cancel-in-progress: false` so a publication run is never
  cancelled mid-flight, while gate and scan workflows cancel superseded runs.
- **Pip pin.** Workflows that upgrade pip install it with
  `python -m pip install --require-hashes -r scripts/ci/requirements-ci-pip.txt`,
  a hash-locked file that pins pip 26.2 or later (CVE-2026-13346). Dependabot
  proposes its upgrades; `scripts/dev/check_pip_pin_drift.py` fails the build if
  the file loses its hashes or drops below the floor, or if a workflow installs
  pip any other way.
- **Dependency locks.** Workflows install project and test dependencies with
  `python -m pip install --require-hashes -r scripts/ci/requirements-ci-<name>.txt`
  (`dev`, `runtime`, `test`, `prereqs`; index in `scripts/ci/README.md`), then
  the package itself, where a job needs it, with `python -m pip install --no-deps -e .`.
  The locks hold the versions as of the lock date written in each file, less a
  seven-day cooldown (the cutoff also written there), so CI tests those versions
  until `python scripts/dev/refresh_ci_locks.py` regenerates them;
  `pip-audit.yml` resolves the newest allowed versions each week as the early
  warning. `scripts/dev/check_pip_pin_drift.py` (rule d) fails the build on any
  other `pip install` that OpenSSF Scorecard would count as unpinned, except the
  npm shim's engine-prerequisite install. A `setup-python` step with
  `cache: pip` names the locks its job installs in `cache-dependency-path`, one
  path per line.
- **Tool locks.** The CI tools install the same way from a lock of their own,
  with no version in the workflow: `ruff` (`conformity.yml`), `bandit`
  (`ci.yml`, `security-scan`), `pip-audit` (`ci.yml`, `supply-chain-scan`, and
  `pip-audit.yml`; Python 3.11 or later), `pip-licenses` (`license-audit.yml`)
  and `pre-commit` (`markdown-lint.yml`; Python 3.11 or later) use
  `scripts/ci/requirements-ci-{ruff,bandit,pip-audit,pip-licenses,pre-commit}.txt`.
  The tool versions are the specs in `scripts/dev/ci_lock_table.py`. A tool lock
  never pins pip, so Dependabot's pip pin stays the only one, and a job that
  installs both installs the pip lock first. A workflow with `paths` filters
  matches the tool lock it installs, so a refresh that changes only that lock
  still runs its job. `tests/scripts/test_ci_tool_locks.py` checks the install
  lines, the filters, the cache keys and the Python version.

## Working in this folder

To add or change a workflow: write the top-of-file comment header first (it is
the authoritative description), pin every new `uses:` reference by 40-character
SHA with a version comment, keep the `contents: read` baseline with justified
per-job escalation, and add a row to the table above. If the change adds,
renames, or removes a `main` required status check, keep the required-check set,
the Branch protection page, and the `ci-docs-stub.yml` complement in lockstep —
`tests/scripts/test_required_check_coverage.py` asserts the stub's `paths-ignore`
is the exact complement of `ci.yml`'s trigger `paths`. Validate before handoff:

```bash
python -m apothem.conformity.gate --all .
python -m pytest tests/scripts/test_required_check_coverage.py
```

The `unpinned-action-grep` conformity matcher enforces the SHA-pinning policy;
`zizmor.yml` and `codeql.yml` audit these workflows in CI.
