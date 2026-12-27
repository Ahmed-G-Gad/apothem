---
name: Apothem Agent Instructions
updated: 2026-12-23
description: Canonical project-scoped instructions for AI coding agents working in the Apothem source repository; the surface CLAUDE.md and .github/copilot-instructions.md mirror.
scope: project
portability: project-local
---

# Apothem — Agent Project Instructions

Project-scoped instructions for AI coding agents working in this
repository. `AGENTS.md` is the canonical surface; `CLAUDE.md` and
`.github/copilot-instructions.md` mirror it in harness-appropriate framing.

## AI Surface Canon

`AGENTS.md` is the canonical project instruction surface. `CLAUDE.md` mirrors
the same operating disciplines for Claude Code, and
`.github/copilot-instructions.md` mirrors them for GitHub Copilot. Shared
claims across these files must stay semantically equivalent: the maintainer's
instructions, plans locality, licensing, ambiguity handling, naming, release
freshness, human-only authorship, agent-guidance surface locality, session
closure, public-surface plain-language, operating loop, and synthesis posture.

The active maintainer identity is **Ahmed G. Gad**:
[@ahmed-g-gad](https://github.com/ahmed-g-gad), `me@ahmedgad.com`. Do not
derive identity from stale local account names, Git remotes, package-manager
caches, or previous usernames.

Shared claims that every active AI-assistant surface preserves:

- The maintainer's instructions, plans, licensing and ambiguity: see
  *The Maintainer's Personal Instructions*, *Plans Discipline*, *Licensing* and
  *Ambiguity Handling* below.
- Release tags follow `vMAJOR.MINOR.PATCH` SemVer.
- Directive prose follows the RFC 2119 hierarchy: MUST, MUST NOT, SHOULD,
  SHOULD NOT, MAY.
- User-facing copy (README, CHANGELOG, documentation and site pages, and the
  other in-scope surfaces `src/apothem/rules/plain-language.md` lists) stays
  free of the process-tooling vocabulary in that rule's closed term set; the
  `plain-language-grep` validator checks the root `README.md` and the
  user-facing pages under `site/content/docs/` against it.
- Any change to a documented public surface (a CLI command or flag, a harness
  adapter, a profile field, an installer flag or environment variable, a
  configuration key, or any surface with a page under
  `site/content/docs/`) MUST update that documentation page in the same
  change-set; source-generated reference pages are kept current by re-running
  `node site/scripts/update-reference-inventory.mjs` and committing the
  regenerated pages, and the CI docs-reference-sync drift gate enforces it.
- Agent-facing operating guidance lives in two surfaces: this root `AGENTS.md`
  is the single repo-internal agent-instruction canon, and each folder's
  per-folder operating contract lives in that folder's `README.md` (the README
  serves both the human and the agent reader). Materialized harness-output
  `AGENTS.md` files under `src/apothem/harnesses/*/templates/` are product
  surfaces Apothem generates for downstream tools — they are not repo-internal
  companions and are exempt from this canon.
- Every session — an ad-hoc exchange as much as a plan phase — ends with a
  formal, verifiable close: a Recommended Next Step, a done / deferred ledger,
  and a verification attestation of what was checked and how it came out (see
  `src/apothem/rules/session-closure.md`). A session that trails off mid-thread,
  claims done without a checked outcome, or buries deferred work silently is a
  structural failure.

## The Maintainer's Personal Instructions

The maintainer keeps personal instructions for their assistant, and changes them
over time. A session of theirs receives the current text by itself, as the
user's preferences or instructions. Apothem stays in line with that text.
Whenever the maintainer asks for an update of Apothem, or for any other work on
it:

1. **Read them first,** as this session received them. When the session holds
   none, say so and ask for the current text. Never rebuild it from memory or
   from an earlier session.
2. **Compare them** with the rules, templates and defaults the task touches, and
   with all of them when the task covers Apothem as a whole.
3. **Work in what is new or changed,** in general wording that serves every
   user, in the one file that owns the subject. What suits one person only
   becomes a profile setting, or stays out.
4. **Name each disagreement** between them and Apothem, and which one you
   followed. The maintainer's later word wins; ask when you cannot tell which is
   later.
5. **Keep the text out of the repository.** Never commit it, quote it at length
   or repeat a personal detail from it, in a file, a commit or a pull request:
   this repository is public.

A contributor's own personal instructions are no source for Apothem.

## Operating Loop & Synthesis Posture

Two shared claims every active AI-assistant surface preserves:

- **Operating loop.** The planning pipeline (`/plan`) flows into the hardening
  pipeline (`/elevate --scope security`), which closes at the release gate —
  plan → harden → ship. The planning suite's executed work (the phases
  `/plan-execute` lands) is the surface `/elevate --scope security` hardens to
  a release-gated state.
- **Synthesis posture.** A non-trivial mission SHOULD be accomplished through
  genuinely-independent critique-synthesis multi-agent work that keeps the main
  conversation lean — raw agent output is released after a single-pass
  synthesis — grounded in current authoritative sources, with beyond-mission
  remediation disclosed per the disclosure-ledger discipline. The capability is
  specified at `src/apothem/rules/agent-orchestration.md` §5, with its patterns
  at `src/apothem/rules/agent-orchestration-patterns.md` §7, and starts on the
  user's explicit request; it is opt-in and default-off under the agnostic
  posture, so a clean install never auto-invokes it.

## Project Purpose

Apothem is a host-agnostic AI-harness configuration manager. It reads a
shared profile (`~/.config/apothem/profile.yaml`) and materializes
harness-native config files for the twenty registered adapters —
Antigravity, Claude Code, Cline, CodeBuddy, Codex, DeepSeek Harness, Gemini CLI,
GitHub Copilot, Grok Build, Hermes, Kimi Code, Kiro, Muse Code, Open-Claw,
OpenCode, Qwen Code, Trae, Windsurf, Zed, and GLM (Z.ai). One profile carries the synced unit — rules, skills,
subagents, slash-commands, hooks, output-styles, statuslines, templates,
conformity validators, schemas, per-harness instruction templates, and the
Claude Code settings template — converted to each harness's native surface,
gated by the conformity validators and shipped
through signed releases. The engine is invoked as `python -m apothem`; the
Claude Code plugin, the npm shim (`npx @ahmed-g-gad/apothem`), and the
one-shot installers run the same module surface.

The shared profile flows through the engine to every harness's native
configuration surface, with the conformity gate validating the synced unit
before materialization:

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-10-15 %%
%% provenance: AGENTS.md Project Purpose — the shared-profile → adapter → native-surface flow %%
%% cross-reference: src/apothem/lib/harness_registry_data.py (authoritative adapter registry); src/apothem/conformity/ (the gate) %%
flowchart TD
    Profile["Shared profile — ~/.config/apothem/profile.yaml<br/>the synced unit: rules · skills · subagents · slash-commands · hooks<br/>output-styles · statuslines · templates · conformity validators · schemas<br/>per-harness instruction templates · Claude Code settings template"]
    Gate{{"Conformity gate<br/>pre-emission validators"}}
    Engine["Engine — python -m apothem<br/>also: Claude Code plugin · npx @ahmed-g-gad/apothem · one-shot installers"]
    Registry["Harness registry<br/>authoritative at runtime"]
    Adapters["20 per-harness adapters<br/>install · uninstall · update · verify<br/>+ materializer on single-file-config harnesses"]
    Native["Each harness's native config surface<br/>Claude Code settings.json · Grok Build .mdc · Gemini GEMINI.md · Copilot instructions.md · …"]

    Profile --> Gate --> Engine --> Registry --> Adapters --> Native
```

## Source Layout

```text
src/apothem/
  cli/            — Click CLI (quickstart, install, update, uninstall, verify, status, diff, rollback, backups, migrate-workspace, harnesses, profile, doctor, completion)
  harnesses/      — one sub-package per harness adapter (__init__.py adapter class + install/uninstall/update/verify.py; adapters with rendered single-file config also carry materializer.py)
  conformity/     — pre-emission conformity validators
  lib/            — shared internal helpers reused across the subpackages (harness registry, profile model + projection, materializer building blocks, state stores, atomic IO, parallel sweep, reporting)
  agents/         — sub-agent definitions (.md, frontmatter + system-prompt body)
  commands/       — slash-command definitions (.md)
  skills/         — skills, one folder per skill with a SKILL.md entry point
  hooks/          — shared hook scripts and message contexts
  output-styles/  — output-style markdown definitions
  rules/          — behavioral instruction files (.md)
  statuslines/    — statusline definitions (operating-posture renderer)
  templates/      — plan-suite and ledger templates
  schemas/        — YAML/JSON schemas and fixture files
  audit/          — inventory and drift scanners (build → scan → classify → render)
  benchmarks/     — per-class performance benchmark drivers
  _vendor/        — vendored third-party dependencies (self-contained checkout)
scripts/          — operator / dev / release executables (dev/ holds the audit + validation tooling)
tests/           — the per-folder contract for each subtree is tests/README.md
  unit/           — unit tests (pytest, no network, no filesystem side-effects)
  integration/    — integration tests (full adapter round-trip, behavior-diff walls)
  conformity/     — per-validator conformity-gate self-tests
  conformity-scenarios/ — end-to-end F-* gate scenarios (run by verify.py, not pytest)
  hooks/          — hook-infrastructure tests
  scripts/        — tests for the executables under scripts/
  packaging/      — release-artifact packaging tests
  commands/       — slash-command behavior tests
  property/       — property-based (Hypothesis) tests
  fuzz/           — fuzz targets and their seed-replay test
  fixtures/       — shared fixtures (claim list, behavior-diff goldens)
  _shared/        — test helpers imported as tests._shared
```

## Development Commands

```bash
# Run the engine from the checkout. The entry point puts the vendored
# dependencies (src/apothem/_vendor) on sys.path; the host interpreter must
# provide click and rich; without them it prints the exact pip command.
PYTHONPATH=src python -m apothem --help

# Lint and auto-fix
python -m ruff check . --fix && python -m ruff format .

# Type-check (strict; scope = the [tool.mypy] files key in pyproject.toml: cli, harnesses, lib, conformity)
python -m mypy

# Tests
python -m pytest

# Docs (POSIX shell; on PowerShell use `Push-Location site; npm ci; npm run build; Pop-Location`)
cd site && npm ci && npm run build

# Conformity gate (all standalone validators). Advisory by default: findings
# are reported and the command exits 0. Add --strict (or set
# APOTHEM_CONFORMITY_STRICT=1) to exit non-zero on a blocking finding so a CI /
# pre-commit step fails; a CLI-usage error (unknown validator name) exits 3,
# distinct from the strict findings-block code 2.
python -m apothem.conformity.gate --all .
python -m apothem.conformity.gate --all --strict .

# Pre-commit (all hooks)
pre-commit run --all-files
```

## Plans Discipline

Planning artifacts are written to <project-root>/.apothem/plans/ — the sole canonical plans home. A legacy <project-root>/.plans/ tree is no longer canonical; operators upgrade an existing one via `apothem migrate-workspace`. They are never written to any harness configuration directory (for example `~/.codex/` or `~/.claude/`) and never to a global location. This rule is non-negotiable; §2 of `site/content/docs/reference/plans-discipline.mdx` states it in full.

The canonical `.gitignore` snippet keeps resumable state committable: plans,
goals, handoffs, coverage notes, Markdown memory, open items and signals. It
ignores the rest of `.apothem/`: anything in a `private/` folder, security
findings, adopted memories, traces, stores, backups and installed support files.
This repository is public, so a private note, a credential or a machine path
never goes in a committed file; private state lives in `.apothem/private/`.
State is committed only on the maintainer's word, as a commit of its own. It is
not a release surface. Plan state transitions are `draft -> in-progress ->
converged` (promote to ADR, filed under `site/content/docs/adr/`) or
`abandoned`.

## Cloud Threads

A cloud session starts from a fresh clone, so this repository is its whole
context: the only working copy, with its history. A file that must not be public,
such as a source PDF or a private note, stays out of it; when a task needs one,
ask the maintainer for it. At the start, read `.apothem/memory/MEMORY.md` and
`.apothem/open-items.md`; the setup commands are in
`.apothem/memory/cloud-threads.md`. Push work in progress to the session's
branch, because uncommitted changes can be lost.

## Release Facade

Public release surfaces must remain fresh and current-version-only in their
narrative: the one Pages deployment and every other public-facing surface
describe the current version, with no narrative that references internal
planning history or earlier launch work. Releases themselves are additive:
every published release tag, GitHub Release, and npm version stays published,
and none is deleted, moved, or reused. Apothem distributes through several
install paths — tool-native
plugins and extensions (the Claude Code plugin via
`/plugin marketplace add ahmed-g-gad/apothem`, a Gemini CLI extension via
`gemini extensions install`, a Qwen Code extension via
`qwen extensions install`, a Codex plugin via `codex plugin marketplace add`,
and a VS Code-family extension published to the Visual Studio Marketplace as
`ahmed-g-gad.apothem-vscode` and packaged as `apothem.vsix`, which the release
workflow attaches to each new GitHub Release), the npm shim
(`npx @ahmed-g-gad/apothem` — also the install path for OpenCode and every
other adapter-only tool, which expose no harness-native plugin surface), and
the one-shot script installers (`install.sh`
/ `install.ps1`) — and each tagged release attaches its signed artifacts
(sdist + wheel + SBOM + cosign signature + SLSA provenance) to its own
GitHub Release page as verification evidence. Publish the GitHub Release only
after local gates and the CI, Clean Install Gate, Harness Matrix, and
Conformity workflows are green.

Public repositories must not expose plan-internal launch identifiers, stale
release stories, stale usernames, stale package coordinates, or historical
cleanup narratives. When a platform preserves immutable history (package
filenames, pull-request records, audit trails), document the platform limit
plainly rather than inventing a fresh-state claim.

## Licensing

Licensing is declared once, in the root `LICENSE`, `LICENSES/` and
`REUSE.toml`. Files carry no per-file license line, and a new file needs no
license text; `REUSE.toml` applies the copyright and MIT license to every file.

## Ambiguity Handling

Never fabricate identity, scope, preference, security posture, naming,
infrastructure, or version-pin data. When the active harness exposes a
structured inquiry channel, use it. When it does not, leave a clearly marked
`TODO(clarify): ...` comment or surface-equivalent question that records the
missing decision. A gap is never silently invented.

## Generated State

Preserve substantive source files such as `.well-known/security.txt` because
they serve public standards. Treat `.coverage`, `.audit/`, `.hypothesis/`,
`.mypy_cache/`, `.pytest_cache/`, `.ruff_cache/`, `dist/`, and `site/dist/` as
generated local state unless a task explicitly asks to inspect them. Never
commit those generated folders.

## Harness Installation Discipline

Adapters install Apothem cohorts through each harness's documented native
surface. A cohort may be converted when the native format differs, such as
Codex TOML agents or Gemini TOML commands. When a harness has no matching
native primitive for rules, hooks, templates, skills, or agents, the files land
under an Apothem-owned support subtree and are referenced from the native
instruction anchor; they are not forced into vendor-reserved directories.

## Forbidden Patterns

- Marketing adjectives such as `powerful`, `seamless`, and `robust` are
  forbidden in user-facing copy unless supported by adjacent evidence.
- Hedging filler such as `basically`, `kind of`, and `in some sense` is
  forbidden in directive text.
- Git authorship surfaces name human contributors only; do not add AI tools,
  assistants, models, IDE extensions, or runtimes as co-authors.

## Coding Conventions

- Python 3.10+; `list[T]` / `dict[K, V]` / `X | None` union syntax.
- `typing.Protocol` for structural adapter typing; `typing.cast()` to narrow `Any`.
- `pathlib.Path` over `os.path`; `dataclasses` for value containers.
- `ruff check` and `mypy --strict` (scoped) must pass before every commit.
- Conventional Commits: `type(scope): subject` under 72 chars, imperative mood.
- Kebab-case for files and folders, with canonical-uppercase exceptions:
  `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `QWEN.md`, `README.md`, `LICENSE`,
  `CHANGELOG.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`,
  and the few all-caps files their conventions require; see
  [Apothem naming conventions](https://apothem.ahmedgad.com/docs/reference/naming-conventions/).

## Harness Adapter Pattern

Each adapter sub-package under `src/apothem/harnesses/<name>/` exposes:

- `__init__.py` — `class <Name>Adapter` implementing the `HarnessAdapter`
  protocol with `name`, `output_path`, `install`, `update`, `uninstall`,
  `is_installed`, `verify`. The class delegates to the sibling action modules
  below.
- `install.py` / `uninstall.py` / `update.py` / `verify.py` — the per-action
  implementations the adapter class imports and delegates to.
- `materializer.py` — optional `materialize_native_config(profile) -> str`
  for adapters that render a native configuration file from the shared
  profile. Template-propagation adapters instead consume
  `src/apothem/lib/propagation-manifest.yaml` and may convert cohorts into the
  harness-native format declared there.
- `capabilities.yml` and `STANDARD-CONVENTION-PIN.md` — the declarative
  companions every adapter ships: the per-cohort capability matrix and the
  pinned upstream-convention reference. Adapters that install fixed files
  also carry a `templates/` directory. `src/apothem/harnesses/README.md` is
  the full contract for the subpackage shape.

Adapters are cataloged in the harness registry
(`src/apothem/lib/harness_registry.py`), which is **authoritative at runtime**:
the engine resolves every adapter from the static registry, so it loads from a
plain checkout. Filesystem-convention discovery (`discover_adapters` under
`src/apothem/harnesses/`) is a **conformance parity check**, not the runtime
resolver — a test asserts the discovered adapter set equals the static registry,
so a convention-correct but unregistered adapter is caught as a coverage
regression rather than silently resolved.
