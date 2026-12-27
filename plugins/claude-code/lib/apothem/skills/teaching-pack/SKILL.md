---
name: "teaching-pack"
version: "0.1.0"
updated: "2026-12-22"
description: "Turns one paper or any source into a teaching pack: curriculum, examples, quiz. Use for 'teach me this paper'."
archetype: "authoring-template"
userInvocable: true
argument-hint: "[source path] [--audience newcomer|practitioner|specialist] [--parts LIST] [--slides]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

## Purpose

Turn one source (a paper, a specification, a manual, a standard, a textbook chapter, a recorded lecture's transcript, or any other document) into material that a learner can work through without the source open: learning goals, a curriculum in the order a learner needs, plain-step walk-throughs of the key formulas and algorithms, worked examples, a quiz with an answer key, and a glossary. Each line either comes from the source and says where, is built from a named part of it, or is marked as outside it. A part the source cannot support is reported as thin and left out, never padded. Part shapes are in [`references/pack-templates.md`](references/pack-templates.md), what each part needs from the source in [`references/source-requirements.md`](references/source-requirements.md), the slide outline in [`references/slide-outline.md`](references/slide-outline.md), and the closing checks in [`references/pre-delivery-checks.md`](references/pre-delivery-checks.md).

## Detection Signal

The user supplies one paper, specification, white paper, standard, manual, chapter, transcript, or design document (a path or pasted text) and asks to learn it or teach it: 'teach me this paper', 'turn this into a lesson plan with a quiz', 'make a study guide from this spec', 'write a glossary and exercises for this'.

**Falsifiable counter-signal.** A one-paragraph summary, an explanation of one formula or one section, a critique of the document, or a request that names no document is NOT a match: no pack is built.

## Non-Goals

- **Not a summary or a single explanation.** The deliverable is the full set of parts; a short answer about the document is given directly.
- **Not a review.** The pack teaches what the document claims and how it gets there; whether it is right belongs to `research-review`.
- **Not a multi-document synthesis.** Several documents go to `skills/knowledge-wiki/SKILL.md` with `--mode synthesize`; filing a paper into a project knowledge base goes to `skills/knowledge-wiki/SKILL.md`.
- **Not a deck builder.** It writes a slide outline and hands it on; it never describes an outline as a deck.
- **Not teaching from memory.** Nothing about the document is used that was not read in this session.
- **When not to use.** Several sources belong to knowledge-wiki's synthesize mode; critique to research-review.

## Workflow

### 1. Open the source and record the basis

Take the source from the argument or the request and read it with Read, in page ranges when it is a long PDF. Given only a title, link, or identifier, follow the order of `rules/authoritative-referencing-access.md` §2 with the tools at hand, and ask for the file or the text only when no earlier step reaches it; a well-known paper is not rebuilt from recollection. Record the basis as `read in full`, `read in part` with the sections named, or `abstract only`. Then map the source: sections, definitions, formulas, algorithms, figures and tables, stated assumptions, stated limits, each with the locator seen. A locator is recorded only when seen and a page number is never estimated; a document with no numbered sections is located by heading text. When the basis is still `abstract only` after that order, stop and ask for the text; if it is not given, only goals and glossary may be written and each says so.

### 2. Settle the learner and the scope

Make one round of structured inquiry for whatever the request left open: audience (`newcomer`, `practitioner`, `specialist`, recommending `practitioner`), prior knowledge, which parts to write (default: all six; the slide outline only under `--slides`), and where the output goes. Report which settings came from the user and which are defaults.

### 3. Build the claim ledger

Before writing any part, list the source's teachable items and number them: definitions, claims, formulas, algorithms, examples, assumptions, limits. Each entry has a kind, a locator, and a one-line paraphrase. Every part below cites ledger entries and nothing else. The ledger is working material; it is reported only through the coverage row of the Return Contract.

### 4. Write the parts in this order

Use the shapes in `references/pack-templates.md`. Mark every content line with exactly one marker: `[§x]` when the source states it at x, `[built from §x]` when the pack constructs it from what the source states at x, `[not in source]` for outside knowledge, which is allowed only in glossary glosses and prerequisite lines and never in a goal, a key, or a walk-through.

1. **Goals.** Three to six observable outcomes (derive, compute, choose, explain why), each tied to the sections it rests on. That count is a default, few enough to teach and check in one pack; a syllabus or course standard the user names sets its own. 'Understand' is not an outcome.
2. **Curriculum.** One module per source section, or per tight group of sections, in the source's order. Reorder only when a later section is a prerequisite for an earlier one, and record the move and why. Each module has its sections, its prerequisite modules, what the learner can do afterwards, and a check question. A section with too little to teach (a heading with a line under it, an acknowledgements block) is listed as `thin` with what it holds, not expanded. The last module covers the assumptions and limits the source states; when it states none, say so rather than supply some.
3. **Walk-throughs.** One for each key formula or algorithm, meaning one a stated result depends on: what it computes, a symbol table, the steps in plain words each mapped to a term or line, the reason for its form only if the source gives one, and a boundary case. List what was skipped and why. A branching algorithm may be drawn through `skills/diagram-authoring/SKILL.md`.
4. **Worked examples.** At least one per walk-through, with small concrete inputs and every intermediate value shown. Use the source's own numbers where it gives some; otherwise construct them. Label the arithmetic `machine-checked` only when a calculation was run, else `hand-computed`.
5. **Quiz and answer key.** Each item names the goal it tests; every goal has an item and at least one item covers a stated limit. Wrong options come from real near-misses in the source (a neighbouring definition, a dropped condition), not nonsense. A question whose key would need `[not in source]` is not written. The key is kept apart from the questions and cites a locator per line.
6. **Glossary.** Each term the audience does not already know (from the prior knowledge settled in step 2), with a definition of at most two sentences, its first locator, and whether the source defines it or only uses it.

State the document's claims as its claims ('the authors show', 'the paper assumes'), never as settled fact. Paraphrase by default; quote only where the exact wording is the point (a definition, a requirement term), as a short marked excerpt with its locator per `rules/authoritative-referencing-quotation.md`, and for this skill at most one quotation of under fifteen words per section. Cite figures and tables by number and do not reproduce them.

### 5. Slides, only under --slides

Write the outline per `references/slide-outline.md`, then look for a slide or document skill the host exposes, found through `rules/host-discovery.md` and never assumed, and hand it the outline file. With several candidates, ask which. With none, or if the user declines, deliver the outline alone and say that no deck was built.

### 6. Check, then deliver

Run `references/pre-delivery-checks.md`, repair what fails, and report each check as pass, fail, or not checked with the reason.

### 7. Teach it, when the user is the learner

When the user asked to learn the source rather than to receive a pack for others, run the pack as a loop, one module at a time:

1. **Measure.** Ask two or three of the module's check questions before teaching it, to find what the learner already knows.
2. **Plan.** Skip what the answers show is known; spend the time on what they show is missing.
3. **Teach, prediction first.** Before each walk-through or worked example, ask the learner to predict the result or the next step, then show it and compare.
4. **Practise.** Close the module with its quiz items, answered without the key; a wrong answer sends the learner back to the part it names.

Report which modules were taught, the answers before and after, and the modules left for later.

## Return Contract

| Field | Content |
|-------|---------|
| `source` | Path, title, authors, venue and year as seen or `not seen`, and the access basis |
| `audience` | Level and prior knowledge, each marked user-set or default |
| `parts` | Each of the six parts and the outline: delivered, thin with the reason, or not requested |
| `markers` | Lines per marker kind, and the number of unmarked content lines (must be zero) |
| `coverage` | Each goal with its sections and the quiz items that test it |
| `skipped` | Formulas, algorithms, and sections not taught, with the reason for each |
| `checks` | Each pre-delivery check as pass, fail, or not checked, with how it was checked |
| `taught` | When the user is the learner: modules taught, answers before and after, modules left; else `not requested` |
| `hand-off` | The slide skill used and the file passed, `none found`, or `not requested` |

A delivery with a part missing and no thin notice is non-conformant.

## Foundational Stanzas

### Refusal & Escalation

REFUSE to build a pack from a document that was not opened, to present outside knowledge as the document's, to write a key line the document does not support, to call an outline a finished deck, or to copy long passages, figures, or tables from the source. Name the action refused and the boundary it crossed, then offer the compliant route through the structured-inquiry channel per `rules/interactive-questions.md`: supply the text, narrow the parts, or accept a thin notice.

### Output Surface

The pack prints in the conversation as one Markdown document in part order, with the answer key last under a heading that warns of spoilers. A saved pack is a folder of small linked files, one per part, with an index file that links them in order and the answer key as its own file; it is written where the user names, or where the project keeps teaching material. When the output is LaTeX, lay the files out per `skills/document-authoring/references/latex-structure.md`. The skill holds read and search tools only, so files are written through the host's normal editing path. Planning notes stay under `<project-root>/.apothem/plans/`.

### New Files

A new file follows the project's own conventions, found per `rules/host-discovery.md`; the skill runs the project's own tools, never Apothem's.

### Structured Inquiry on Ambiguity

Audience, prior knowledge, the parts wanted, the output path, which formulas count as key, and the choice among several slide skills belong to the user. Ask each with a rationale, a recommendation, and a default pointer per `rules/interactive-questions.md`. Facts about the host, such as an existing docs folder or the slide skills it has, are discovered per `rules/host-discovery.md` and not asked.

## Recommended Next Step

**Read the goals and the thin-source notices first**, then answer the quiz cold, without the key; any item you cannot answer from the pack names the part to repair.

## Bindings

- **Drives →** ● Every teaching pack this skill produces. ● The slide outline handed to a slide or document skill.
- **Satisfies →** ● `skills/README.md` registry (skills/ class). ● `CLAUDE.md` Ambiguity Handling (audience and scope are asked, never assumed).
- **Established by ↑** ● `skills/README.md` (this skill's index entry). ● `CLAUDE.md` Source Layout (folder-with-`SKILL.md` convention).
- **Gated by ←** ● A readable source document. ● The harness's Read / Glob / Grep surface. ● User-confirmed audience and parts before writing starts.
- **Cross-bound with ↔** ↔ `rules/authoritative-referencing.md` (a claim cites its source or is marked). ↔ `rules/authoritative-referencing-provenance.md` (how far the source was read is stated). ↔ `rules/authoritative-referencing-quotation.md` (paraphrase by default, brief marked quotation). ↔ `rules/authoritative-referencing-access.md` (an unreachable source is requested, not guessed). ↔ `rules/host-discovery.md` (the slide skill and output location are discovered). ↔ `rules/interactive-questions.md` (the inquiry channel). ↔ `skills/knowledge-wiki/SKILL.md` + `skills/diagram-authoring/SKILL.md` (neighbouring skills). ↔ `skills/deck-architect/SKILL.md` (turns the outline into slide source when the user runs it).
