---
name: "document-authoring"
version: "0.2.0"
updated: "2026-12-20"
description: "Writes a long cited document (thesis, report, LaTeX) and compiles the PDF. Use for 'write a thesis' or 'compile to PDF'."
archetype: "authoring-template"
userInvocable: true
argument-hint: "[document subject] [--kind thesis|paper|report|book|manual] [--format NAME]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep, WebSearch, TodoWrite, TaskCreate, TaskGet, TaskList, TaskUpdate"
---

## Purpose

Produce a long, cited, typeset document (a thesis, dissertation, paper, report, manual, or book) through an approval-gated pipeline: outline, user approval, draft, build, look, review. Two invariants hold throughout:

- **Honest citation.** Every reference resolves to a real, retrievable source, or it goes into the unverified-citations ledger; none is invented.
- **Rule-based build.** The build step reads the source, detects which engine, bibliography tool, and index passes it needs, and runs them by rule, not by guess.

Figures are drawn and rendered through `diagram-authoring` and placed here.

## Detection Signal

The user asks to write a thesis, dissertation, paper, report, manual, or book, to build a document from an outline, to compile a document to PDF or another output, or to manage its bibliography. A short passage or a one-paragraph rewrite is below this skill's threshold.

## Non-Goals

- **Not a citation fabricator.** Every reference is checked against a real source (a supplied bibliography, a discovered citation database, or a resolvable DOI or URL); one that cannot be checked is flagged as unverified.
- **Not a blind compiler.** The build detects what the source needs and runs that; it does not run one fixed toolchain and hope.
- **Not an unapproved drafter.** At thesis scale the outline is approved before prose is drafted.
- **Not a figure renderer.** Figures go to `diagram-authoring`.
- **Not a publisher.** Publishing the finished document is a separate step the user approves.
- **When not to use.** Not for short edits. A paper assembled from a research suite belongs to research-paper, which uses this skill's format, layout and review references for its build.

## Before Writing

- **Discover** the project's document toolchain (typesetting engine, bibliography tool, citation database) and its conventions (citation style, template, folder layout) per `rules/host-discovery.md`, recording where each was found. A missing tool is reported.
- **Citations are authoritative data**, supplied or discovered, never invented, per `rules/authority-inquiry.md`.

## Procedure

### 1. Choose the Format

Take `--format` when given. Otherwise use the format the project's existing documents already use; failing that, the `document.default_format` setting (default unset); failing that, ask through the structured-inquiry channel, recommending a typeset format (such as LaTeX) for print-quality output with equations and a lightweight markup (such as Markdown) for web-first documents. Record where the choice came from.

### 2. Frame and Outline (approval-gated)

Write a hierarchical outline (document, chapters or sections, subsections) and put it to the user for approval before drafting prose. The approved outline is the contract every section is checked against at review.

### 3. Lay Out the Files

Keep the document as small linked files, never one large file: one file per chapter or major section, a shared preamble and macros file, appendices in their own files, and one shared authorship and metadata block. Keep three folders apart: `sources/` (references, data, and figure sources), `drafts/` (the working text), and `published/` (approved, built outputs only). Use the project's own layout instead when it has one. For a typeset document, [`references/latex-structure.md`](references/latex-structure.md) gives the file layout, preamble, macros, and appendix conventions, and [`references/latex-build.md`](references/latex-build.md) gives compiled-and-checked preambles for an article, a thesis and a book, with cross-references, algorithms, bibliography and the compile audit. Scholarly material (a paper, thesis, proposal or report with equations, proofs or a bibliography) uses that layout unless the venue supplies its own template.

### 4. Draft Against the Outline

Draft each section against the approved outline. Tie every claim that needs support to a verified citation; an unresolvable reference is marked unverified. Use mathematical notation where the subject needs it. Draw figures through `diagram-authoring` and place them here. Authorship, declarations, tool disclosure, the title and abstract, and the submission documents follow [`references/authorship-and-declarations.md`](references/authorship-and-declarations.md). A book's phases, chapter craft and cover copy follow [`references/book-craft.md`](references/book-craft.md).

### 5. Build (detect, then route)

- choose the **engine** from the source's typesetting features;
- choose the **bibliography tool** from how references are declared;
- run an **index pass** when the source declares an index;
- add the **corrective package or setting** when a known layout warning appears;
- run the **multi-pass build** with cross-reference checks.

On a recoverable build error (a missing label, an undefined reference, a layout overflow), repair and rebuild up to the `document.repair_rounds` setting (default 1) times, then report the failure.

### 6. Look at the Output

Open the built output in a viewer or browser and look at it: title page, contents, figures and tables in place, equations rendered, no overfull lines or clipped figures, and fonts embedded. Apply the built-output check in `skills/research-suite/references/talk-and-poster.md` (page size and count, embedded fonts, image resolution at placed size, document properties) and record the commands and their output; an item that was not run is recorded as unmet.

### 7. Review and Self-Check

Review the document against the approved outline, confirm every cross-reference resolves and every citation is verified or flagged, run the checklist in [`references/quality-dimensions.md`](references/quality-dimensions.md) for the rows the document's kind warrants, and run the pre-emission gate per `rules/pre-emission-gate.md`. Copy the build to `published/` only after the user approves it.

### 8. Revise Every Dependent

When a review or the user changes a definition, symbol, number, claim, citation, figure or section title, find every place that depends on it before the change is called done: the abstract and summary, the notation table, captions, cross-references, appendices, the bibliography and any other document built from this one. Revise them in the same pass per `rules/propagation.md`, rebuild, and record the places checked and changed in the build-route record.

## Arguments

- `[document subject]` — the document's subject or thesis statement, in plain words.
- `--kind thesis|paper|report|book|manual` — the document kind (default: inferred from the subject and confirmed).
- `--format NAME` — the source format (default: discovered, then the `document.default_format` setting, then asked).

## Return Contract

- the document **source**, as linked files;
- the **bibliography**;
- the built **output** (PDF where typeset);
- the **unverified-citations ledger** (each unverifiable reference, with the gap);
- the **build-route record** (detected engine, bibliography tool, and passes, with where each was found);
- the **look and built-output check record** (commands, output, and outcome per item);
- the **quality checklist result** (each row met, not met with its location, or not applicable with a reason);
- the pre-emission gate result;
- a single `## Recommended Next Step`.

The same outline, content, and toolchain give the same source per `rules/dynamism.md`; the built file's bytes may vary with the engine version, which is recorded.

## Foundational Stanzas

### Refusal & Escalation

REFUSE work beyond authoring a structured document: name what was refused and the boundary crossed, and offer a way forward through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE to call a citation verified when its source cannot be retrieved. REFUSE to draft full prose at thesis scale before the outline is approved. REFUSE to publish without the user's approval.

### Output Surface

The source, bibliography, and built output land where the user names, or in the project's document folder, per `rules/host-discovery.md` and `rules/context-management-scratch.md` §2. The text describes its subject in its own domain language per `rules/operational-mandates.md` "Coherent Product", with no Apothem internals.

### New Files

A new file follows the project's own conventions, found per `rules/host-discovery.md`; the skill runs the project's own tools, never Apothem's.

### Structured Inquiry on Ambiguity

An unclear document kind, structure, format, citation style, bibliography source, or toolchain goes to the structured-inquiry channel with a rationale, a recommendation, and a default pointer per `rules/interactive-questions.md` §3. The outline approval is itself a question. NEVER invent a citation or a domain fact.

## Recommended Next Step

**Approve the outline when it is shown**, then look at the built output and resolve every entry in the unverified-citations ledger before the document is circulated or published.

## Bindings

- **Drives →** ● Every long cited document authored in the project. ● The verified-citation contract that gates every reference. ● The detect-then-route build. ◐ Embedded figures, delegated to `diagram-authoring`.
- **Satisfies →** ● `skills/README.md` registry row "document-authoring" (skills/ class). ● `rules/authority-inquiry.md` (citations verified, never invented).
- **Established by ↑** ● `CLAUDE.md` Source Layout (skills/ folder-with-`SKILL.md` class). ● `CLAUDE.md` Ambiguity Handling (structured inquiry over invention). ● `rules/agnostic-posture.md` (no harness-specific defaults).
- **Gated by ←** ● A discovered document toolchain (a missing one is reported). ● The outline-approval gate. ● The user's approval before publishing. ● The host's inquiry, edit, and shell tools.
- **Cross-bound with ↔** ↔ `skills/diagram-authoring/SKILL.md` (figures are drawn there and placed here). ↔ `skills/document-authoring/references/latex-structure.md` (typeset file layout). ↔ `skills/document-authoring/references/quality-dimensions.md` (the shared quality checklist). ↔ `skills/manuscript-architect/SKILL.md` + `skills/thesis-architect/SKILL.md` + `skills/monograph-architect/SKILL.md` (the entries the user runs by name to write a paper, a thesis or a book section by section; they read this skill's references). ↔ `rules/propagation.md` (dependents revised with the change). ↔ `commands/research-paper.md` (scholarly papers built with this skill's references). ↔ `skills/research-suite/references/talk-and-poster.md` (the built-output check). ↔ `rules/authority-inquiry.md` (citation verification). ↔ `rules/dynamism.md` (same input, same source). ↔ `skills/research-suite/SKILL.md` (papers assembled from a research suite).
