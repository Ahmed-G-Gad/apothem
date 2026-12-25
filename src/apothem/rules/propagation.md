---
name: "propagation"
description: "Every change to any artifact updates, in the same change-set, everything that depends on it — code, tests, documentation, examples, configuration samples, automation, instruction files, the changelog, generated artifacts, indexes and catalogs, cross-references, and in non-code work every section, table, result and downstream stage that relies on the changed item. A change that lands without its dependents updated is an orphan or half-edge finding; the project's own drift checks are its mechanical check."
pathFilter: "**/CHANGELOG.md, **/CLAUDE.md, **/AGENTS.md, **/copilot-instructions.md, **/CONTRIBUTING.md, **/.env.example, **/.github/**, **/rules/**/*.md, **/commands/**/*.md, **/skills/**/*.md, **/agents/**/*.md, **/templates/**, **/harnesses/**, **/.claude-plugin/**, **/*registry*.py, **/*manifest*.yaml, **/site/content/docs/**, **/docs/**, **/tests/fixtures/**, **/.apothem/**"
alwaysApply: false
---

# Rule: Propagation — Same-Change-Set Sync to Every Dependent

## What this rule enforces

Every change to an artifact MUST update, **in the same change-set**, **every dependent** across the project. A change is not done when the artifact changes — it is done when every surface that references or relies on it is updated alongside it. This rule generalizes the two narrower propagation disciplines — `rules/living-docs.md` (documentation) and `rules/systemic-participation.md` (components) — to the whole dependency graph, with the project's own drift checks as its mechanical check. Visibility is part of doneness: a change that works but is not surfaced where readers will find it is not finished.

## Pre-conditions

Applies whenever an artifact other surfaces reference or rely on is changed. Trivial single-line edits with no dependent are exempt; the obligation applies the moment a change touches a name, path, signature, count, public surface, definition, figure, assumption, or any value another surface depends on.

## Required behavior

### 1. Every change class triggers propagation

The triggering change classes are the closed set **{add, create, edit, modify, remove, delete, rename, move, split, merge, deprecate}**. Each, applied to a referenced artifact, triggers the same-change-set obligation: a rename propagates to every citation of the old name; a removal removes every reference to the removed artifact; an addition appears in every index, registry or catalog that should list it.

### 2. Find the dependents, then revise each

Find dependents by searching the project for the changed name, path or value — never from memory — and by asking what relies on the changed behavior even where its name does not appear. The dependents to check, as the project has them:

- **Code** — imports, call sites, type references, configuration readers.
- **Inline documentation** — the docstring, annotation and intent comment beside a changed symbol (content per `rules/code-craft-comments.md`).
- **Tests and fixtures** — tests exercising the changed surface, snapshot and golden files.
- **Documentation** — pages, generated reference pages (regenerated from their source per `rules/living-docs.md`), READMEs, examples, tutorials.
- **Configuration and onboarding** — sample configuration, environment samples, install and contribution guides.
- **Automation** — CI workflows, issue and pull-request templates, release scripts that name the surface.
- **Instruction files** — agent-instruction and memory files that describe the surface.
- **Changelog** — a user-facing change records an entry.
- **Generated artifacts** — manifests, registries, lockfiles and rendered templates, regenerated from their generator rather than hand-edited.
- **Indexes and catalogs** — every listing, navigation entry or table of contents that names the surface.
- **Cross-references** — reciprocal back-pointers per `rules/bidirectional-binding.md`.

### 3. Mechanically attestable — the project's drift checks

A change landing without its dependents updated is an orphan or half-edge finding. Run the drift checks the project already has (reference and link checkers, generated-file consistency tests, snapshot and golden comparisons, documentation-sync jobs) before declaring the change done; this rule binds them rather than duplicating them. A dependent class no existing check covers surfaces as a gap per `rules/persistent-conventions-vigilance.md` §4 (a candidate new check) — never a silent omission. The checks this repository runs are listed in `rules/README.md` (Propagation in this repository).

### 4. Dependents in any kind of work, and approvals

The same obligation holds outside code: a changed definition, figure, dataset, assumption or requirement propagates to every section, table, result, citation and downstream stage file that relies on it. A change to an artifact that was already reviewed or approved voids the approvals of everything downstream of it (`rules/stage-files.md` §2); the change-set lists what must be re-checked, and nothing downstream is presented as approved until it is.

## Failure tells

A renamed symbol whose old name still appears at a call-site. A new entry added without regenerating the manifest generated from it. A removed artifact whose docs page / catalog entry / registry row survives. A changed figure whose discussion still cites the old value. A user-facing change with no CHANGELOG entry. A new public surface absent from the reference pages. A cross-rule citation with no reciprocal back-pointer. A changed surface whose snapshot or golden file was not regenerated.

## Bindings

- **Drives →** Every change's same-change-set update of its dependents across the project. The regeneration of generated artifacts (manifests, reference pages, snapshot and golden files) when their source changes. The CHANGELOG entry on every user-facing change. The revise-dependents step in dependency upgrades and releases.
- **Driven by ←** The propagation and sync mandate; the user's direction that every amendment propagate to every reference across the whole repo/project.
- **Gated by ←** The Pre-conditions trivial-scope carve-out: a single-line edit with no downstream reference is exempt; a change to a name, path, signature, count, public surface, or depended-on value is not. The frontmatter `pathFilter` (the dependency hubs: CHANGELOG, agent-instruction files, automation, the instruction corpus, templates, manifests and registries, documentation, golden fixtures, and the `.apothem/` workspace); ordinary source reads stay off it by decision, and the rule index (Writing or changing anything) and the shared disciplines section (Finished work) reach it for every other change. The documented-public-surface rule in `AGENTS.md` and the docs-reference-sync drift gate that holds regenerated reference pages to the source.
- **Satisfies →** Reference-graph integrity: no orphan, no half-edge, no stale reference.
- **Established by ↑** `rules/living-docs.md` (the docs-tier propagation this rule generalizes); `rules/systemic-participation.md` (the component-tier propagation this rule generalizes); `rules/bidirectional-binding.md` (the reciprocity surface).
- **Cross-bound with ↔** `rules/living-docs.md` (docs tier) · `rules/systemic-participation.md` (component tier) · `rules/bidirectional-binding.md` (binding reciprocity) · `rules/canonical-layout.md` (orphan prevention) · `rules/dynamism.md` (version/badge propagation) · `rules/stage-files.md` (a changed decision voids downstream approvals) · `rules/code-craft-comments.md` (documentation updates with its signature).
