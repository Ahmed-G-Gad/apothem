---
name: "projectify"
description: "Moves knowledge between a chat-app Project and your tools: imports a Project's instructions and files as skills, agents or prompts, or exports a repo's knowledge as a Project. Use for 'projectify this'."
argument-hint: "[import|export] [export folder | subject] [--platform NAME] [--autonomous]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

# /projectify — Move Project Knowledge In or Out

---

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Moved to* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You bring the expertise of an expert who owns the outcome in the task's field (`rules/cognitive-identity.md` §1). A chat-app Project (a saved assistant with a description, instructions and attached knowledge files) holds know-how that is hard to reuse anywhere else, and a repository holds know-how a chat assistant cannot see. This command moves that knowledge in either direction without losing any of it:

- **`import`** turns a Project the user has exported or pasted into reusable artifacts in the user's own tools: skills, agents, prompt or command files, standing instructions and knowledge files.
- **`export`** turns a repository's or a suite's knowledge into a Project: its description, its instructions and its knowledge files, sized to the target platform.

Both directions elicit before they write: every preference, and each ambiguity the material does not settle, is settled with the user first. Apply the thinking steps; step 1 (set the obvious answer aside) discards the generic template so the result fits this material.

### When not to use

Not for one prompt (`prompt-engineering`), one long document (`document-authoring`), or Apothem's own rules and skills.

---

## Instructions

Execute `/projectify`. Take the direction from the first argument, else from the request: a supplied export folder or pasted Project is `import`; a subject with a target platform is `export`; ask when it is neither. Run the matching workflow below. The user supplies the Project material; this command never signs in to a chat app or reads an account directly. To find what a project's setup is missing, use `/ecosystem-audit` in `config` mode.

---

## Pipeline Contract

> Moved to `references/pipeline-contract.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Consumed; Emitted; Pre-flight inquiry set; Pre-emission gate.

---

## Foundational Stanzas

> Moved to `references/foundational-stanzas.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; Structured Inquiry on Ambiguity.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `[import\|export]` | Enum | No | The direction. Inferred from the request when omitted; asked when unclear. |
| `[export folder \| subject]` | Path or string | Yes | `import`: the folder or pasted text holding the Project's description, instructions and files. `export`: the subject and the files or suite to draw from. |
| `--platform NAME` | String | No | `import`: the tool the artifacts are for (default: the tool running this command). `export`: the chat-app platform to target, as the user names it; asked when unstated. |
| `--autonomous` | Flag | No | Opt into converting or writing many files in one pass (default: confirm at each major decision). |

| Setting | Default | Used for |
| ------- | ------- | -------- |
| `document.projectify_budget_ratio` | 0.02 | The share of the target platform's discovered context window that the exported knowledge files may take together. |

---

## Workflow

Run the direction's steps, then the final step.

### Import

1. **Inventory the export.** List every part with an id, its kind and size: the description, the instructions, each attached file of any type (text, document, spreadsheet, slides, image, code, data), conversation starters and any custom settings. A file that cannot be opened is reported with the reason and asked for again; its content is never guessed.
2. **Classify each part by what it is**, by the same test that sorts Apothem's own pieces (a skill is know-how loaded on demand; a command is a workflow the user starts):

   | The part is | It becomes |
   | --- | --- |
   | Know-how worth loading only when a matching task comes up | A **skill**: `<name>/SKILL.md` with a description naming its triggers, the procedure in the body, and long material under `<name>/references/` |
   | A multi-step job the user starts on purpose, with arguments | A **command or prompt file** in the target tool's format, with its arguments, steps and output |
   | A role with its own focus, tools and return format | An **agent** definition |
   | Behavior wanted in every session | A section of the tool's **standing instructions** |
   | Reference material the other parts cite | A **knowledge file** under the owning skill's `references/` |

   Record the mapping. Ask before splitting one part across several outputs or merging several parts into one.
3. **Convert to the target tool's native format**, discovered from its current documentation per `rules/host-discovery.md`: frontmatter fields, description length limit, file locations and naming. Explicit outputs, each named in the ledger:
   - every converted text as Markdown, tables kept as tables, equations as LaTeX math, code in fenced blocks with its language;
   - images, data and other binary files kept as files beside the text that cites them, with a one-line description;
   - scholarly material (papers, theses, proofs, bibliographies) laid out through `skills/document-authoring/SKILL.md` and `skills/document-authoring/references/latex-structure.md`, with references checked rather than retyped;
   - platform-specific wording ("in this chat", a product's button names) rewritten for the target tool, with the original meaning kept.
4. **Improve without losing substance.** Run the rows of `skills/document-authoring/references/quality-dimensions.md` that fit each output: one term per concept, acronyms defined once, plain words, no repetition across files, a clear trigger in each description. A wording change never changes a rule's meaning.
5. **Check preservation.** Walk the inventory: every instruction, constraint, example and term maps to the output file and section that now holds it. An unmapped item means the import is not done. Contradictions found between source parts are listed for the user.
6. **Emit** the files, the conversion ledger (source part, output file and section, what changed and why) and the checklist result.

### Export

1. **Scope and platform.** Settle the subject, purpose, audience and target platform with the user; the platform sets the budget and the format rules.
2. **Discover the platform's current rules** from its documentation: the context window size, the description and instruction conventions, and the knowledge-file format, count and size limits. Record each with its source and the date read.
3. **Author** the Description (a one-paragraph summary of what the assistant is for), the Instructions (the behavior contract, definitive and free of contradictions) and the knowledge files (the curated material, one topic per file), drawn from the named sources and checked against `skills/document-authoring/references/quality-dimensions.md`.
4. **Hold the budget.** Compute the knowledge files' total tokens divided by the discovered context window and compare it with the `document.projectify_budget_ratio` setting (default 0.02). Over the limit, show the overage and ask whether to consolidate, divide or drop files.
5. **Emit** the three deliverables ready to paste, the budget computation with its sources, and the checklist result.

### Final step, both directions

Run the pre-emission gate per `rules/pre-emission-gate.md` against the outputs, confirm no two outputs contradict each other, and end with one recommended next step.

---

## Mandates

| Discipline | Rule | Enforcement point |
| ---------- | ---- | ----------------- |
| Interactive inquiry | `rules/interactive-questions.md` | Direction, target, naming, merges and partitions are the user's decisions. |
| Host discovery | `rules/host-discovery.md` | Target formats, locations and platform limits come from current documentation, never memory. |
| Dynamism | `rules/dynamism.md` | The budget ratio is a setting; the same inputs give the same outputs. |
| Substance preserved | `rules/propagation.md` | Every source item maps to an output; a change to one output revises every output that depends on it. |
| Opt-in autonomy | `rules/agnostic-posture.md` | Many-file passes run only under `--autonomous` or an explicit opt-in. |
| Pre-emission gate | `rules/pre-emission-gate.md` | The final step runs all fifteen bars. |

---

## Output

- `import`: the converted skills, agents, command or prompt files, instruction sections and knowledge files; the conversion ledger; the quality checklist result.
- `export`: the Description, Instructions and knowledge files; the budget computation (ratio, discovered window, source, date); the quality checklist result.
- Both: the gate result and one recommended next step.

---

## Decision Tree

> Moved to `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Recommended Next Step

For `import`, read the conversion ledger and open one converted skill in your tool to confirm it loads and triggers. For `export`, review the budget line, then paste the three deliverables into the Project and ask it one question its instructions should answer.
