---
name: "code-craft-conventions"
description: "The code-craft floor for every language: discover the host's formatter, linter, type checker, test framework and idioms and honor them; ask when the host is silent; meet the universal floor (naming, errors, design, logging, tests, security, concurrency, named constants, documentation). Language rules add bindings on top for their language only."
pathFilter: "**/*.py, **/*.pyi, **/*.sh, **/*.bash, **/*.ps1, **/*.psm1, **/*.ts, **/*.tsx, **/*.js, **/*.jsx, **/*.mjs, **/*.cjs, **/*.vue, **/*.svelte, **/*.css, **/*.scss, **/*.html, **/components/**, **/*.go, **/*.rs, **/*.java, **/*.kt, **/*.rb, **/*.c, **/*.cpp, **/*.h, **/*.hpp, **/*.cs, **/*.php, **/*.swift, **/*.r, **/*.R, **/*.jl, **/*.scala, **/*.lua, **/*.dart, **/package.json, **/tsconfig.json, **/Cargo.toml, **/go.mod, **/pom.xml, **/build.gradle*, **/CMakeLists.txt, **/Gemfile, **/pyproject.toml, **/setup.cfg, **/requirements*.txt"
alwaysApply: false
---

# Rule: Code Craft — The Floor for Every Language

## What this rule enforces

Every code artifact, in any language, meets one floor: the host's own conventions, discovered and honored, plus the universal craft items in §5. A language rule (`rules/code-craft-python.md`, `rules/code-craft-shell.md`) adds bindings for its language only; it never replaces this floor, and nothing in it applies outside its language. Comments and docstrings follow `rules/code-craft-comments.md`. Where the host is silent on a convention the agent must adopt to act, the silence becomes a question per `rules/authority-inquiry.md`, with a recommended option per `rules/interactive-questions-detail.md`.

## Pre-conditions

Applies whenever a code artifact is written, changed or reviewed. The `pathFilter` lists the source and manifest files of common languages; for a language it does not list, the rule index names this rule, so read it before writing. When a language rule also matches the path, both apply: this rule's floor, then that rule's language bindings.

## Required behavior

### 1. Host discovery: walk the language's sources of truth

Before writing code in any language, walk the host's own sources for that language: its package manifest and lockfile, its formatter, linter and type-checker configuration, its test configuration, and enough sibling source files to show the idiom in use (three where the project has them). Examples per ecosystem:

| Ecosystem | Where its conventions live |
|---|---|
| A package-manager ecosystem (JavaScript, Python, Rust, Ruby, …) | The manifest (`package.json`, `pyproject.toml`, `Cargo.toml`, `Gemfile`), its lockfile, and the formatter and linter configuration files beside it |
| A build-tool ecosystem (Java, Kotlin, C, C++, …) | The build file (`pom.xml`, `build.gradle`, `CMakeLists.txt`) and the style and analysis configuration it references |
| A module-file ecosystem (Go and similar) | The module file and its lint configuration |
| Anything else | The language's package manifest, its lint and format configuration, and sibling source files |

Record every discovered convention with its source (file path, value, date) per `rules/host-discovery.md` §4. The result is the convention set the artifact MUST honor.

### 2. Honor what was discovered

The artifact MUST read as if a long-tenured contributor in that language wrote it. When editing an existing file, keep the surrounding idioms even where you would choose otherwise. The host's own lint, format, type-check and test commands MUST pass on the artifact unchanged. With no explicit configuration but sibling files present, the siblings' observable idioms (indentation, quotes, naming, import order, error handling) are the convention by majority; a new file that departs from them is a defect per `rules/systemic-participation.md`.

### 3. Ask when the host is silent

First look up the language's or framework's own style guide and tool documentation, live, for the version in use, and cite the page and the date read. Where the host is silent on a convention the agent must adopt (a new project with no formatter; a new language entering a mixed codebase) and the choice is long-lived, ask per `rules/authority-inquiry.md`, with the recommended option's reason citing a concrete driver: the ecosystem's default tooling, the vendor's recommended idioms, or a convention the project already follows in a related language. One language's habit is never carried into another where that language's own guide says otherwise.

### 4. Language bindings on top

A language rule's bindings sharpen §5 for that language (its type-hint style, its strict-mode header, its test framework idioms). They apply only to that language's files. A language that recurs across sessions with no language rule is a gap signal per `rules/persistent-conventions-vigilance.md` §4: the action is a new `code-craft-<language>.md` holding only that language's bindings.

### 5. The universal floor

Host-discovered conventions fill in the specifics; this floor holds in every language:

- **Comments and documentation.** Comments say why, not what; public functions, classes and modules are documented per `rules/code-craft-comments.md`. No commented-out code; version control is the archive.
- **Naming.** Identifiers reveal intent; booleans read as predicates; single-letter names only in conventional roles.
- **Errors.** Catch specific error types and handle them or re-raise with context; never swallow an error silently; use errors as control flow only where the language's own idiom does; where errors are returned values, check every one.
- **Function and module design.** One responsibility per function; explicit dependencies over hidden state; pure functions where reasonable; no circular dependencies between modules.
- **Logging.** Deliberate levels; no secrets in logs; structured output where the host uses it; no ad-hoc printing for operational output.
- **Tests.** Behavior-describing names; setup, action and check easy to tell apart, in the form the host's framework uses; no test depends on another's order or on wall-clock timing.
- **Code given in a reply.** Say where it goes, the language version and packages it needs, what the user must set, how to run it, and whether it was run.
- **Tooling.** The host's formatter, linter and type checker are honored and pass clean; the strictest available type checking the host accepts.
- **Security.** No hardcoded secrets (configuration and secrets come from the environment per `rules/tool-use-discipline.md` §4); no shell execution, query building or deserialization on unvalidated input; no evaluation of untrusted input.
- **Concurrency.** No shared mutable state without documented synchronization; name a race when one exists.
- **Named constants.** A number or string with meaning in logic becomes a named constant or a setting per `rules/dynamism.md`; `conformity/magic_number_grep.py` flags unnamed literals.
- **Modern idioms.** Use the current, non-deprecated form of each language feature the host's declared version supports.

### 6. Interface source

(Companion Sub-Rule Anchor) See `rules/code-craft-ui.md` §1–§4 for the interface craft floor on component, markup and stylesheet files. It adds to this rule and does not replace it.

## Disclosure surface

Every host-discovery outcome and every silence-routed question is recorded in the disclosure ledger per `rules/disclosure-ledger.md`:

- `[Discovery — source: <manifest-path>; language: <name>; convention: <formatter | linter | type-checker | test-framework | idiom>; value: <discovered-value>; honored]`
- `[Inquiry — id: <inquiry-id>; category: preference; outcome: <user-choice | fallback-to-recommended>]`
- `[Default — applied: <auto-decision>; class: pure-formatting-normalization]` for formatting normalized to the host's configured style per `rules/authority-inquiry-categories.md` §2.
- `[Refinement — improvement: maintainability; language gap detected: <language>; recurrence: <count>; tracking: <inquiry-or-task>]`

## Failure tells

A file formatted differently from every sibling in a project with a configured formatter. An unsafe or unchecked block without the invariant comment every other such block in the project carries. Errors used as control flow where the project returns them. A new linter violation in a project with a committed linter configuration. A new language file written without the discovery walk. A numeric literal with business meaning and no name. A Python-only or shell-only idiom applied to another language.

## Bindings

- **Drives →** ● Every code artifact in every language: the discovery walk, the honoring of host conventions and the §5 floor. ● The recurrence signal for a new language rule.
- **Satisfies →** ● The language-agnostic code-craft floor.
- **Established by ↑** ● The user's direction that instructions be language-agnostic, with language specifics only as bindings. ● `rules/host-discovery.md` (discovery before emission).
- **Gated by ←** ● The trivial-versus-non-trivial threshold (a trivial edit runs an abbreviated check: comments and tooling). ● This rule's `pathFilter` and `rules/apothem-rule-index.md`.
- **Cross-bound with ↔** ↔ `rules/code-craft-python.md` (Python bindings on top of this floor). ↔ `rules/code-craft-shell.md` (shell bindings on top of this floor). ↔ `rules/code-craft-markdown.md` (prose and Markdown craft). ↔ `rules/code-craft-ui.md` (interface companion). ↔ `rules/code-craft-comments.md` (the comment and docstring convention the floor cites). ↔ `rules/host-discovery.md` (per-language discovery is the host-discovery walk for code). ↔ `rules/authority-inquiry.md` (silence-routed choices). ↔ `rules/interactive-questions-detail.md` (recommended-option annotation on questions about conventions). ↔ `rules/systemic-participation.md` (sibling convergence prevents silos in code). ↔ `rules/persistent-conventions-vigilance.md` (recurrence-driven gap detection). ↔ `rules/systemic-participation-relations.md` (sibling-convergence enforcement for code). ↔ `rules/ten-dimension-check-dimensions.md` (code-craft applies dimensions 4, 7, 8 and 10). ↔ `rules/dynamism.md` (named constants and settings over literals). ↔ `rules/refactoring-discipline.md` (modularity and deduplication when changing structure).
