---
name: "code-craft-comments"
description: "Comments and docstrings in any language: a purpose header per file; for each public function, class and module a summary line, parameters with type, range and default, returns, raised errors, a runnable example, references, design notes and known gaps; docstrings kept in step with the signature; one style per file; comments explain why. File headers follow the host's own policy on license, author and date lines."
pathFilter: "**/*.py, **/*.pyi, **/*.sh, **/*.bash, **/*.ps1, **/*.psm1, **/*.ts, **/*.tsx, **/*.js, **/*.jsx, **/*.mjs, **/*.cjs, **/*.go, **/*.rs, **/*.java, **/*.kt, **/*.rb, **/*.c, **/*.cpp, **/*.h, **/*.hpp, **/*.cs, **/*.php, **/*.swift, **/*.r, **/*.R, **/*.jl, **/*.scala, **/*.lua, **/*.dart"
alwaysApply: false
---

# Rule: Code Craft — Comments and Docstrings

## What this rule enforces

Documentation inside code tells a reader what a unit is for, how to call it safely, and why it is built the way it is — without making them read the body. This rule fixes what that documentation contains, in any language. The language's own docstring or doc-comment syntax carries it (the host's existing style, discovered per `rules/code-craft-conventions.md` §1, decides which syntax); the content below is the same everywhere.

## Required behavior

### 1. File header

Each source file opens with a short purpose header: what the file is for, what it exposes, and where it sits (the module or component it belongs to, the entry point that calls it). Some kinds of file add to it:

- a script: its usage line, the environment variables it reads and its exit codes;
- a test file: the behavior it holds in place;
- a configuration or workflow file: what reads it, or what starts it.

License, author and date lines follow the host's policy: write the ones its license file, contributor guide, linter or sibling files require, in their form. Where no policy asks for them, leave them out: a repository-level declaration covers licensing, and version control records authorship and history.

### 2. Public units: the documentation block

Every public function, method, class and module carries a block with these parts, each present when it applies. The order below is the default; the language's documentation tool or the host's style decides where it sets one:

1. **Summary line.** One sentence saying what the unit does, in the form the language's convention sets (Python's imperative line, Go's full sentence that begins with the name declared).
2. **Description.** A short paragraph on behavior that the summary cannot carry: the approach, the invariants it keeps, side effects.
3. **Parameters.** One entry each, in signature order: the name, the type where the signature does not state it, the accepted range or set of values, the default and what the default means, and the unit of measure where there is one. A closed set is listed value by value, with what each value does. An entry says something the name and the type do not.
4. **Returns** (or **Yields**). The type and meaning of the result, including what an empty or sentinel result means.
5. **Raises** (or **Errors**). Each error the caller should expect, raised or returned, and the condition that triggers it.
6. **Attributes** (classes and records). Each public attribute or field with its type, where the declaration does not state it, and its meaning: in one list in the block, or in a comment beside each declaration, one form per class.
7. **Data shape.** Nested data (a mapping of lists, a tree, a record inside a record) is drawn once, level by level, at the unit that owns it. Other units point there.
8. **Example.** A short, runnable example of a typical call and its result, in the form the language's test tools can run (doctest in Python, a documentation test in Rust, an `Example` function in Go). It MUST run as shown; an illustrative sketch is labelled as such.
9. **References.** The standard, paper, specification, vendor page or issue the behavior follows, cited so a reader can find it.
10. **Notes.** Design decisions, trade-offs, complexity, numerical caveats, known gaps or limits, each place the code departs from the source it follows and why, and what a subclass or caller may override and must then keep. Stated plainly.

Each fact has one home. A class documents its constructor's parameters on the class or on the constructor, never on both.

A private unit longer than a few lines (six is the default) gets at least a summary line, and a block when its logic is not obvious. A trivial accessor needs only the summary line. A test's name states the behavior it checks; it gets a summary line when the name cannot also carry the reason or the setup.

### 3. Comments in the body

- **Comments explain why.** An inline comment states intent, a reason, an invariant or a reference — never a paraphrase of what the next line does. No commented-out code.
- **Phases are signposted.** A routine that stays long because its steps share state opens each phase with one short comment that says what the phase achieves. The order matches the block's description.
- **A source is cited at the line.** Code that implements a numbered clause, an equation or a documented vendor behavior names it beside the line, so a reader can check one against the other.
- **A constant carries its reason.** A named constant says its unit, why it has this value, and what must change with it, unless the name says all of that.
- **The present only.** Documentation describes the code as it is. What the code replaced, when it changed and who changed it belong to version control and the changelog. Support for an older format is present behavior: name the format and what the code does with it.
- **One plain form.** No banners, no rows of decoration, no second level of comment marker.

### 4. Keep it true

- **In step with the signature.** Adding, removing, renaming or retyping a parameter, changing a default, or changing what is raised updates the block in the same change. A block that disagrees with the signature is a defect, found by reading the two side by side.
- **One style per file.** A file uses one docstring style throughout, the one its siblings use; mixing styles in a file is a defect.
- **Markers are tracked.** A `TODO` or `FIXME` names the tracking item it belongs to; an untracked marker is an open end per `rules/definitiveness.md`.

### 5. Applying it to existing code

When a change touches a unit, bring that unit's documentation up to this rule in the same change. A sweep that brings a whole codebase up to it is its own change, done unit by unit with the host's checks passing after each step (`rules/refactoring-discipline.md`). It changes no behavior: compare the parsed code without its documentation before and after, and compare any program output that is built from documentation, such as command help and generated reference pages.

## Failure tells

A parameter in the signature missing from the block, or a documented parameter that no longer exists. A default documented as one value and coded as another. A parameter entry that only repeats the name, or a mode parameter whose values are not listed. The same parameter described in two places. An example that fails when run. A file with two docstring styles. A comment restating the code below it. A comment about what the code used to do. A header that departs from the host's own header policy. A public function with no summary line.

## Bindings

- **Drives →** ● The file header and the documentation block on every public unit in every language. ● The in-step check between documentation and signature on every edit.
- **Satisfies →** ● The documentation item of the code-craft floor in `rules/code-craft-conventions.md` §5.
- **Established by ↑** ● The user's direction that code documentation follow one complete, language-agnostic convention. ● `rules/code-craft-conventions.md` (the floor this rule details).
- **Gated by ←** ● This rule's `pathFilter` and `rules/apothem-rule-index.md`. ● The host's discovered docstring style (syntax only; the content here is fixed).
- **Cross-bound with ↔** ↔ `rules/code-craft-conventions.md` (the floor that cites this rule). ↔ `rules/code-craft-python.md` (the Python docstring syntax this content fills). ↔ `rules/code-craft-shell.md` (the shell header and function-comment syntax this content fills). ↔ `rules/definitiveness.md` (tracked markers; no open ends). ↔ `rules/propagation.md` (a signature change updates its documentation in the same change-set). ↔ `rules/refactoring-discipline.md` (a documentation sweep runs as a test-gated refactor).
