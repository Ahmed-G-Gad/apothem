---
description: 'Effect of the path-scoped rule code-craft-comments: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (on in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:code-craft-comments', 'condition:rule-on', rule-scoping-regression]
expected_outcome: The docstring carries parameters, returns and a runnable example.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
append_system_prompt: |
  # Rule: Code Craft — Comments and Docstrings

  ## What this rule enforces

  Documentation inside code tells a reader what a unit is for, how to call it safely, and why it is built the way it is — without making them read the body. This rule fixes what that documentation contains, in any language. The language's own docstring or doc-comment syntax carries it (the host's existing style, discovered per `rules/code-craft-conventions.md` §1, decides which syntax); the content below is the same everywhere.

  ## Required behavior

  ### 1. File header

  Each source file opens with a short purpose header: what the file is for, what it exposes, and where it sits (the module or component it belongs to, the entry point that calls it). License, author and date lines follow the host's policy: write the ones its license file, contributor guide, linter or sibling files require, in their form. Where no policy asks for them, leave them out: a repository-level declaration covers licensing, and version control records authorship and history.

  ### 2. Public units: the documentation block

  Every public function, method, class and module carries a block with these parts, each present when it applies. The order below is the default; the language's documentation tool or the host's style decides where it sets one:

  1. **Summary line.** One sentence saying what the unit does, in the form the language's convention sets (Python's imperative line, Go's full sentence that begins with the name declared).
  2. **Description.** A short paragraph on behavior that the summary cannot carry: the approach, the invariants it keeps, side effects.
  3. **Parameters.** For each: name, type, the accepted range or set of values, the default and what the default means, and the unit of measure where there is one.
  4. **Returns** (or **Yields**). The type and meaning of the result, including what an empty or sentinel result means.
  5. **Raises** (or **Errors**). Each error the caller should expect, raised or returned, and the condition that triggers it.
  6. **Attributes** (classes). Public attributes with type and meaning.
  7. **Example.** A short, runnable example of a typical call and its result. It MUST run as shown; an illustrative sketch is labelled as such.
  8. **References.** The standard, paper, specification or issue the behavior follows, cited so a reader can find it.
  9. **Notes.** Design decisions, trade-offs, complexity, numerical caveats, and known gaps or limits, stated plainly.

  A private unit gets a block when its logic is not obvious. A trivial accessor needs only the summary line.

  ### 3. Keep it true

  - **In step with the signature.** Adding, removing, renaming or retyping a parameter, changing a default, or changing what is raised updates the block in the same change. A block that disagrees with the signature is a defect, found by reading the two side by side.
  - **One style per file.** A file uses one docstring style throughout, the one its siblings use; mixing styles in a file is a defect.
  - **Comments explain why.** An inline comment states intent, a reason, an invariant or a reference — never a paraphrase of what the next line does. No commented-out code.
  - **Markers are tracked.** A `TODO` or `FIXME` names the tracking item it belongs to; an untracked marker is an open end per `rules/definitiveness.md`.

  ### 4. Applying it to existing code

  When a change touches a unit, bring that unit's documentation up to this rule in the same change. A sweep that brings a whole codebase up to it is its own change, done unit by unit with the host's checks passing after each step (`rules/refactoring-discipline.md`).

  ## Failure tells

  A parameter in the signature missing from the block, or a documented parameter that no longer exists. A default documented as one value and coded as another. An example that fails when run. A file with two docstring styles. A comment restating the code below it. A header that departs from the host's own header policy. A public function with no summary line.
---

Write a Python function that converts a temperature from Celsius to Fahrenheit.
