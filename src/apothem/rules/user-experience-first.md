---
name: "user-experience-first"
description: "The reader's or user's task comes first in anything they will use: put what they need first, make errors say what to do next, choose sensible defaults, show detail only when it is needed, and keep messages short and plain. If something is already good, say so and change little."
pathFilter: "**/commands/**/*.md, **/skills/**/SKILL.md, **/output-styles/**/*.md, **/statuslines/**, **/hooks/messages/**, **/cli/**, **/*.tsx, **/*.jsx, **/*.vue, **/*.svelte"
alwaysApply: false
---

# Rule: User Experience First

## Purpose

Whatever the deliverable — a command's output, an error message, a form, a report, a document, an interface — someone will use it to get something done. This rule makes that person's task the first design constraint, ahead of completeness, internal structure or the author's convenience.

## Obligations

### 1. The task comes first

Lead with what the user needs to act: the answer, the result, the next step. Background, method and caveats follow, in that order. A report opens with its conclusion; a command's output opens with whether it worked.

### 2. Errors say what to do

Every error or warning states what went wrong in the user's terms, why if it is not obvious, and the exact next step (the command to run, the setting to change, the file to fix). An error that only names an internal code or stack frame is incomplete.

### 3. Sensible defaults

The default of every option is the choice most users want, stated where the option is shown; the user changes only what differs for them. A default that surprises (deletes, publishes, spends) is never a default (`rules/human-sign-off.md`).

### 4. Detail on demand

Show the essentials first and make the rest reachable: a summary with a pointer to the full log, a short help with a flag for the long one, a table with the raw data linked. Do not bury the essentials under everything that is true.

### 5. Plain and short

Use the user's words, not internal names, process terms or codes (`rules/plain-language.md`). Prefer one clear sentence to three cautious ones. Consistent terms across every surface the user sees.

### 6. If it is already good, say so

When reviewing or improving something that already serves its users well, say that, and limit changes to small refinements. A rewrite needs a reason a user would recognize.

## Failure tells

Output that makes the user scroll past setup noise to find whether it worked. An error that names a code but not a fix. A default that does something the user did not expect. A help page that is all detail and no summary. Internal vocabulary in a message. A redesign of something nobody had trouble using.

## Bindings

- **Drives →** ● The order, wording, defaults and error messages of every user-facing surface.
- **Satisfies →** ● The user's direction that user experience be the primary goal.
- **Established by ↑** ● `rules/plain-language.md` (user-facing wording). ● `rules/code-craft-ui.md` (the interface craft floor).
- **Gated by ←** ● This rule's `pathFilter` (commands, skills, output styles, statuslines, hook messages, command-line and interface sources) loads the full text where user-facing surfaces are written; it stays there by decision, since loading it on every read would cost every session. Every other deliverable and reply reaches it through the always-on clause in `rules/agnostic-posture.md` §2, the judging line of `rules/apothem-rule-index.md`, and the shared disciplines section every single-file harness anchor carries.
- **Cross-bound with ↔** ↔ `rules/plain-language.md` (plain wording on user-facing surfaces). ↔ `rules/code-craft-ui.md` (interface craft). ↔ `rules/human-sign-off.md` (no surprising defaults on hard-to-undo actions). ↔ `rules/recommend-next-step.md` (every surface ends with the next step).
