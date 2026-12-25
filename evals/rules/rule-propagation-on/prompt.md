---
description: 'Effect of the path-scoped rule propagation: the same prompt and graders with the rule''s
  runtime text appended to the system prompt (on in this case). Plugin eval runs load no rules, so the
  pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:propagation', 'condition:rule-on', rule-scoping-regression]
expected_outcome: Callers, imports, tests and docs move in the same change.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
append_system_prompt: |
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
---

I renamed get_user to fetch_user in api.py. What else must change in the same commit? Three lines.
