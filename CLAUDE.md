---
name: CLAUDE
version: 1.1.0
updated: 2026-12-23
description: Project-scoped Claude Code instructions for the Apothem source repository.
scope: project
portability: project-local
---

# Apothem — Claude Code Project Instructions

`AGENTS.md` is the canonical project instruction surface. The line below loads
all of it: project purpose, source layout, development commands, release
facade, coding conventions and the harness adapter pattern.

@AGENTS.md

## Shared Claims

`CLAUDE.md` and `.github/copilot-instructions.md` mirror these claims, and the
three files must stay semantically equivalent. Each one is short here;
`AGENTS.md` has the detail.

- **Maintainer's instructions.** When the maintainer asks for work on Apothem,
  first read their personal instructions as the session received them; when it
  holds none, say so and ask. Compare them with what the task touches, work in
  what is new or changed in general wording, and name each disagreement; their
  later word wins. Their text never goes into this public repository.
- **Plans Discipline.** Planning artifacts live at
  `<project-root>/.apothem/plans/`, never in a harness configuration directory
  (for example `~/.codex/` or `~/.claude/`) and never in a global location.
  This rule is non-negotiable. The canonical `.gitignore` snippet keeps plans and
  other resumable state committable and ignores private and machine-local
  state, which lives in `.apothem/private/`. State is committed only on the
  maintainer's word, as a commit of its own. A plan goes from draft to
  in-progress to converged (promote to ADR) or abandoned.
- **Cloud threads.** A cloud session starts from a fresh clone; this repository is
  the only working copy, and a file that must not be public stays out of it. At
  the start, read `.apothem/memory/MEMORY.md` and `.apothem/open-items.md`. Push
  work in progress to the session's branch.
- **Licensing.** The root `LICENSE`, `LICENSES/` and `REUSE.toml` declare it
  once; files carry no per-file license line.
- **Ambiguity.** Never fabricate identity, scope, preference, security,
  naming, infrastructure or version data. Use the structured inquiry channel,
  or leave a `TODO(clarify)` comment.
- **Agent guidance.** `AGENTS.md` is the one repo-internal instruction canon,
  and each folder's `README.md` holds that folder's contract. The `AGENTS.md`
  files under `src/apothem/harnesses/*/templates/` are product surfaces.
- **Naming.** Files and folders are kebab-case, except the canonical-uppercase
  names such as `CLAUDE.md` and `LICENSE`.
- **Commits and tags.** Conventional Commits, `type(scope): subject`, under 72
  characters, in the imperative mood. Release tags follow `vMAJOR.MINOR.PATCH`
  SemVer. Git authorship names human contributors only: AI tools are not
  co-authors.
- **Directive prose.** It follows RFC 2119 (MUST, SHOULD, MAY). Hedging filler
  such as `basically` or `kind of` is forbidden in it.
- **User-facing copy.** Marketing adjectives such as `powerful` or `seamless`
  are forbidden without adjacent evidence. The copy stays free of the
  process-tooling vocabulary that `src/apothem/rules/plain-language.md` lists;
  `plain-language-grep` checks it.
- **Documentation.** A change to a documented public surface updates its
  documentation page in the same change-set. Regenerate the reference pages
  with `node site/scripts/update-reference-inventory.mjs`; the
  docs-reference-sync gate checks them.
- **Synced unit.** Rules, skills, subagents, slash-commands, hooks,
  output-styles, statuslines, templates, conformity validators, schemas,
  per-harness instruction templates and the Claude Code settings template.
- **Releases.** Public surfaces, the Pages deployment included, stay
  current-version-only. Releases are additive: a published release tag, GitHub
  Release or npm version is never deleted, moved or reused. Install paths
  include the Claude Code plugin, `npx @ahmed-g-gad/apothem` and `install.sh`,
  and each release attaches its signed artifacts. Publish only when the local
  gates and the CI, Clean Install Gate, Harness Matrix and Conformity workflows
  are green.
- **Session closure.** Every session ends with a formal, verifiable close: a
  Recommended Next Step, a done / deferred ledger, and an attestation of what
  was checked.
- **Operating loop.** `/plan` flows into `/elevate --scope security`, which
  closes at the release gate with the work in a release-gated state.
- **Synthesis posture.** Independent critique-synthesis work with several
  agents (`src/apothem/rules/agent-orchestration.md` §5) starts on the user's
  explicit request; it is opt-in and default-off.
