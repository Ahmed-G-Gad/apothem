# GitHub Copilot Instructions

Instructions for GitHub Copilot when it writes code, prose or commits in this
repository, or reviews a pull request. [`AGENTS.md`](../AGENTS.md) is the
canonical text and has the detail. This file states each shared claim in short;
the two, and [`CLAUDE.md`](../CLAUDE.md), must stay semantically equivalent.

## Project Context

Apothem is a host-agnostic AI-harness configuration manager. It reads one
shared profile and writes the native configuration of each registered harness.

- **Synced unit.** Rules, skills, subagents, slash-commands, hooks,
  output-styles, statuslines, templates, conformity validators, schemas,
  per-harness instruction templates and the Claude Code settings template.
- **Engine.** `PYTHONPATH=src python -m apothem --help` runs it from a
  checkout; the interpreter must provide `click` and `rich`.
- **Agent guidance.** The root `AGENTS.md` is the one repo-internal instruction
  canon, and each folder's `README.md` holds that folder's contract. The
  `AGENTS.md` files under `src/apothem/harnesses/*/templates/` are product
  surfaces.
- **Operating loop.** `/plan` flows into `/elevate --scope security`, which
  closes at the release gate with the work in a release-gated state.
- **Synthesis posture.** Independent critique-synthesis work with several
  agents (`src/apothem/rules/agent-orchestration.md` §5) starts on the user's
  explicit request; it is opt-in and default-off.
- **Session closure.** Every session ends with a formal, verifiable close: a
  Recommended Next Step, a done / deferred ledger, and an attestation of what
  was checked.
- **Maintainer's instructions.** When the maintainer asks for work on Apothem,
  first read their personal instructions as the session received them; when it
  holds none, say so and ask. Compare them with what the task touches, work in
  what is new or changed in general wording, and name each disagreement; their
  later word wins. Their text never goes into this public repository.
- **Cloud threads.** A cloud session starts from a fresh clone; this repository is
  the only working copy, and a file that must not be public stays out of it. At
  the start, read `.apothem/memory/MEMORY.md` and `.apothem/open-items.md`. Push
  work in progress to the session's branch.
- **Releases.** Public surfaces, the Pages deployment included, stay
  current-version-only. Releases are additive: a published release tag, GitHub
  Release or npm version is never deleted, moved or reused. Install paths
  include the Claude Code plugin, `npx @ahmed-g-gad/apothem` and `install.sh`,
  and each release attaches its signed artifacts. Publish only when the local
  gates and the CI, Clean Install Gate, Harness Matrix and Conformity workflows
  are green.

## Coding Conventions

- **Naming.** Files and folders are kebab-case, except the canonical-uppercase
  names such as `CLAUDE.md` and `LICENSE`.
- **Directive prose.** It follows RFC 2119 (MUST, MUST NOT, SHOULD, SHOULD NOT,
  MAY).
- **Markdown.** ATX headings, one `H1` per file, language-tagged code fences,
  `-` for lists. Spell each frontmatter key as its schema in
  `src/apothem/schemas/` does; `src/apothem/rules/README.md` defines the rule
  keys.
- **Python.** 3.10+ with modern type syntax, `dataclasses`, `pathlib.Path` and
  `typing.Protocol`. Code passes `ruff check` and `mypy --strict`.
- **Shell.** Keep each script's interpreter. The installers are POSIX `sh`
  (`set -eu`) beside `.ps1` scripts that also run on Windows PowerShell 5.1.
  Bash scripts use `set -euo pipefail`. PowerShell uses
  `Set-StrictMode -Version Latest` and `$ErrorActionPreference = 'Stop'`.
  `shellcheck` and `Invoke-ScriptAnalyzer` pass.
- **Commits and tags.** Conventional Commits, `type(scope): subject`, under 72
  characters, in the imperative mood; the body says why. Release tags follow
  `vMAJOR.MINOR.PATCH` SemVer. Branches are `type/short-description`.
- **Documentation.** A change to a documented public surface updates its
  documentation page in the same change-set. Regenerate the reference pages
  with `node site/scripts/update-reference-inventory.mjs`; the
  docs-reference-sync gate checks them.

## Licensing

The root `LICENSE`, `LICENSES/` and `REUSE.toml` declare it once; files carry
no per-file license line.

## Plans Discipline

- Planning artifacts live at `<project-root>/.apothem/plans/`. They MUST NOT go
  to a harness configuration directory (for example `~/.claude/`) or any global
  location.
- The canonical `.gitignore` snippet keeps plans and other resumable state
  committable and ignores private and machine-local state, which lives in
  `.apothem/private/`. State is committed only on the maintainer's word, as a
  commit of its own.
- A plan goes from draft to in-progress to converged (promote to ADR) or
  abandoned.
- Write a refactor strategy, a debugging walkthrough or a multi-step task list
  to `<project-root>/.apothem/plans/<YYYY-MM-DD>-<slug>/plan.md`, not into source
  comments.

## Structured Inquiry Behavior

Never fabricate identity, scope, preference, security, naming, infrastructure
or version data. Copilot has no structured inquiry channel in the editor, so it
leaves a comment with a specific question, and repeats the question in chat
where it can. A gap is never silently invented.

```python
# TODO(clarify): which retention period applies to this audit log — 30, 90, or 365 days?
```

## Forbidden Patterns

- **Marketing adjectives** such as `powerful` or `seamless` are forbidden
  without adjacent evidence.
- **Hedging filler** such as `basically` or `kind of` is forbidden in directive
  text. State a real uncertainty precisely.
- **Process-tooling vocabulary.** User-facing copy stays free of the terms that
  `src/apothem/rules/plain-language.md` lists; `plain-language-grep` checks it.
- **Debug output** such as `print()` or `console.log` left in committed code.
- **Absolute paths to a user's home.** Use `~`, `${HOME}` or
  `pathlib.Path.home()`.
- **Secrets, tokens or API keys.** `gitleaks` and `secret_leak_grep` flag them;
  do not work around either.
- **AI co-authors.** Git authorship names human contributors only: AI tools are
  not co-authors.
- **Contradicting `AGENTS.md`.** An override needs an inline
  `<!-- coherence-override: <claim-id> -->` marker and an ADR under
  `site/content/docs/adr/`.

## Output Format

- Every public function, class and module has a docstring or header comment with
  its preconditions, results and failure modes. A private helper has one only
  when its logic is not obvious.
- Every signature has types where the language supports them.
- Every new public function has at least one test that describes a behavior, and
  no test depends on test order.
- No commented-out code.

## Review Checklist

- The diff follows each section above and contradicts nothing in `AGENTS.md`.
- No private or machine-local file under `<project-root>/.apothem/` is staged,
  and workspace state is not mixed into a change to the product.
- `ruff check`, `mypy --strict`, `pytest` and the conformity gate pass.
- Every `TODO(clarify)` the diff adds is resolved, or deferred with its reason
  in the pull request.

## Pointers

- [`AGENTS.md`](../AGENTS.md): the canonical instructions, the source layout and
  the development commands.
- [`CONTRIBUTING.md`](../CONTRIBUTING.md): branches, local validation and
  review.
- [`plans-discipline.mdx`](../site/content/docs/reference/plans-discipline.mdx)
  and [`ai-conventions.mdx`](../site/content/docs/reference/ai-conventions.mdx):
  the reference pages.
- [`multi-surface-claims.yaml`](../tests/fixtures/multi-surface-claims.yaml):
  the claims the `multi-surface-coherence` validator checks here.
