---
name: "dependency-upgrade"
version: "0.1.0"
updated: "2026-12-23"
description: "Upgrades third-party dependencies with changelog review, pinned versions and the host's lint, test and type-check gates. Manual only ('bump deps', 'refresh the lockfile'). Major bumps stop for a question; --dry-run classifies only."
archetype: "maintenance-template"
userInvocable: true
argument-hint: "[--package NAME] [--dry-run]"
disable-model-invocation: true
allowed-tools: "Read, Glob, Grep"
---

## Purpose

Upgrade the host project's third-party dependencies under one discipline: **changelog-reviewed, pinned, gate-verified**. No bump lands without a breaking-change review of the candidate's changelog; every applied version honors the host's discovered pin policy; the host's full quality matrix is green before the change is reported complete. The skill bumps declared dependencies and lets the host's resolver own the transitive graph — its value is *audited safety*, not raw version-chasing.

## Detection Signal

The user requests "bump deps", "upgrade dependencies", "update packages", "bump the lockfile", "refresh dependency versions", or any phrasing asking for an audited version bump of the host's third-party dependencies. Flags: `--package NAME` scopes the upgrade to one dependency; `--dry-run` enumerates and classifies without writing the bump.

## Non-Goals

A deliberately narrow surface — each boundary routes the out-of-scope work to its rightful owner:

- **Not a transitive-resolver replacement.** Bumps declared dependencies and lets the host's package manager resolve the transitive graph; never hand-edits transitive pins or overrides the lock algorithm.
- **Not a migration-code generator.** When a changelog names a breaking API change, surfaces the break for user decision; never rewrites call sites. Code migration is a separate, user-driven workstream.
- **Not a security-advisory scanner.** Known-vulnerability detection is the project's own audit command for its ecosystem, run in its CI (and `/dependency-audit`); this skill reviews changelogs for breaking changes, not advisory databases.
- **Not a major-version forcer.** A SemVer-major boundary is a version-pin inquiry category; never crossed silently — the crossing routes through the structured-inquiry channel.
- **Not a manifest restructurer.** Bumps pins in place; never reorganizes dependency groups, splits runtime from development dependencies, or changes the declared pin policy. Manifest restructuring is user-driven.

## Workflow

The six steps run in order; each carries a testable post-condition.

1. **Enumerate outdated dependencies (discovered, any ecosystem).** Per `rules/host-discovery.md`, find for each package ecosystem the project uses, in any language:

   | What to find | Where it is found |
   |--------------|-------------------|
   | Manifest | The file that declares the dependencies, recognised by its ecosystem's documented name |
   | Lockfile | The resolved-versions file beside it, when the project keeps one |
   | Outdated query | The package manager's own command that lists newer versions, from its current documentation |
   | Lock command | The command that regenerates the lockfile for one package or all |
   | Audit command | The ecosystem's own known-vulnerability check, or the cross-ecosystem one the project already uses |

   Record each with where it was found. A project may use several ecosystems; enumerate each. Under `--package NAME`, narrow to the named dependency. **Testable:** the candidate set is the exact intersection of declared dependencies and the host outdated-report output.

2. **Classify each candidate against its changelog.** For each candidate, read the dependency's changelog at its own source (its changelog file, its forge's release page, or the registry's release notes) for every version between the installed pin and the upgrade target. Assign exactly one of three classes:

   - `safe` — patch / minor with no breaking entry in range.
   - `breaking` — a breaking entry in range (no major boundary crossed).
   - `major` — crosses a SemVer-major boundary, or raises the minor version of a `0.y.z` package, whose interface SemVer does not hold stable.

   When no changelog or release notes cover the range, compare the two versions' source and assign the class from what changed; if that cannot be done either, assign `breaking`.

   **Testable:** every candidate carries a class with its evidence cited: the changelog source, the source comparison, or the search that found neither.

3. **Apply the pinned version bump.** For `safe` candidates, edit the manifest to the upgrade target honoring the project's discovered pin policy: an exact pin where the project pins exactly, the same range form where it uses ranges. Regenerate the lockfile with the discovered lock command. `breaking` and `major` candidates STOP for structured inquiry before any write, and are bumped only on the user's yes. Under `--dry-run`, write nothing. **Testable:** the manifest diff touches only the bumped pins, and each new pin matches the host's pin-policy shape.

4. **Run the host's quality gates.** Run the project's discovered lint, test, type-check, and build commands. A gate failure traceable to a bump reverts that candidate and reclassifies it `breaking` for user decision. **Testable:** every applied bump leaves the host's full gate matrix green, or is reverted.

5. **Revise dependents.** Per `rules/propagation.md` §2, search the project for every surface that names a bumped version or relies on changed behavior — documentation and install instructions, examples, CI images and caches, other manifests in the same repository, instruction files — and update each in the same change-set; record an entry where the host keeps a changelog. **Testable:** a search for each replaced version string finds no live reference outside historical changelog entries.

6. **Report.** Emit the upgrade report per the Return Contract — candidate set, per-candidate class with changelog source, applied bumps with before/after pins, gate outcomes, and the deferred `breaking` / `major` candidates with their inquiry records. **Testable:** the applied-bump count equals the `safe` and user-approved candidates whose gates stayed green; every other candidate is listed as deferred.

**Idempotence.** A second invocation against an already-current manifest enumerates an empty candidate set at Step 1 and reports zero bumps. **Dry-run.** A `--dry-run` invocation stops after Step 2's classification with nothing written, so the user reviews the proposed bumps and their changelog citations before committing to the manifest edit.

## Return Contract

Maximum response: the `agents.return_contract_tokens` setting for `dependency-upgrade` (default 1500). Structure:

- **Summary** — one sentence naming the count of candidates enumerated, bumped, and deferred.
- **Applied bumps** — a table of `package · from · to · classification · gate-outcome`.
- **Deferred** — `breaking` / `major` candidates with the changelog citation and the structured-inquiry record.
- **Gate results** — the host's lint / test / type-check outcomes for the change-set.
- **Dependents updated** — each surface revised in Step 5, or `none found` with the search run.

Under `--dry-run`, the Applied-bumps table reports the *proposed* bumps with no gate-outcome column; nothing is written.

## Foundational Stanzas

### Refusal & Escalation

REFUSE any request to act outside the stated mission — migration-code generation, transitive-pin hand-editing, advisory scanning, silent major-version crossing. Refusal is explicit: name what was refused, name the mission boundary crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. When the host exposes no recognizable manifest or lockfile, STOP and surface the discovery gap; never invent a package-manager convention.

### Output Surface

The primary output is the upgrade report (markdown) written to STDOUT. The bump itself edits the project's manifest and lockfile in place per `rules/host-discovery.md`; per `rules/operational-mandates.md` "Coherent Product", those edits carry natural domain language with zero plan-internal references. The change-set ships production-ready per `rules/production-ready-prs.md` — the bump, the regenerated lockfile, a CHANGELOG entry where the host maintains one, and a conformant commit message, all in one change-set. NEVER write the report or any scratch state to a global-ecosystem location or to a downstream project's `.apothem/plans/`.

### New Files

A new file follows the project's own conventions, found per `rules/host-discovery.md`; the skill runs the project's own tools, never Apothem's.

### Structured Inquiry on Ambiguity

At every version-pin decision per `rules/authority-inquiry.md` — which version of which dependency where the host has not pinned and the choice matters (security-relevant deps, behavioral-shift deps, SemVer-major boundaries) — when the host is silent, ask through the structured-inquiry channel with a rationale, a recommendation, and a default pointer per `rules/interactive-questions.md` §3. NEVER invent a version pin. Every `breaking` and `major` candidate blocks its own bump until the user resolves the inquiry; the upgrade target carries its changelog citation as the recommended-option rationale.

## Recommended Next Step

**Run each ecosystem's discovered audit command** against the upgraded change-set to confirm the bumps closed known advisories without introducing new ones before the change-set lands at its commit gate.

## Bindings

- **Drives →** ● Every dependency-upgrade engagement against a host project's manifest and lockfile. ● The changelog-review-before-bump discipline at every candidate. ● The host-pin-policy honoring at every applied version bump. ◐ The production-ready change-set shape (bump + lockfile + CHANGELOG + commit).
- **Satisfies →** ● `skills/README.md` registry row "dependency-upgrade" (skills/ class). ● The maintenance-template archetype's audited-version-bump mission.
- **Established by ↑** ● `CLAUDE.md` Source Layout (skills/ class declaration with the folder-with-`SKILL.md` convention). ● `CLAUDE.md` Ambiguity Handling (structured inquiry over fabrication).
- **Gated by ←** ● The harness's Bash tool surface (the outdated-report, lock-regeneration, and gate commands run through it). ● The presence of a recognizable host manifest and lockfile (host-discovery resolves the package manager).
- **Cross-bound with ↔** ↔ `rules/host-discovery.md` (manifest / lockfile / pin-policy discovery). ↔ `rules/production-ready-prs.md` (the change-set ships tests + CHANGELOG + conformant commit in one set). ↔ `rules/interactive-questions.md` (version-pin inquiries go through the inquiry channel). ↔ `commands/dependency-audit.md` (the vulnerability audit after the bump).
