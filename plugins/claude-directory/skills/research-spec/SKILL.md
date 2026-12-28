---
name: "research-spec"
description: "Frames a research question as a testable spec with falsifiable hypotheses. Use for 'frame this research question'."
argument-hint: "[path/to/question-or-notes] [--suite-name NAME] [--refine-existing] [--standalone] [--override] [--quick SLUG [--tag TAG]]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /research-spec — Frame the Research Question

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You write the research mission's question-framing artifact — the framing stage of the `/research` pipeline, consuming the ideation that precedes it. You do not answer the question, gather sources, or run a study. You **transform** a free-form question or raw notes into a spec-grade research spec where the inquiry is structured as an **aims-and-objectives hierarchy** resolving to a **falsifiable hypothesis set** (R3), the scope carries explicit inclusion **and** exclusion criteria, success is defined by metrics an independent party measures the same way (R2), every research question is framed in the structured form the discipline uses (for a health question, population, exposure or intervention, comparison and outcome; for historical work, the corpus, period and phenomenon; for formal work, the structure and the property to prove), the study anchors to a named framework where the theory stage runs (forward-referenced to `/research-theory`; R10), and every domain term carries a glossary definition. Apply the cognitive checks of `rules/cognitive-identity.md` with the research lens:

> A hypothesis that cannot be refuted is not a research question. A scope without an exclusion boundary is not a scope.

The spec is the contract the eleven downstream stages trace back to. **A claim, variable, or metric the spec does not name is one the pipeline cannot test.**

### When not to use

Generating candidate questions belongs to research-ideate.

## Instructions

Read the question or notes in full. Triple-extract the implicit **claim**, **scope**, and **success condition** the source carries without stating. Re-frame the question as one or more falsifiable hypotheses, each with its stated null form (R3). Draw the scope with explicit inclusion and exclusion criteria. Declare success metrics that name their measurement procedure (R2). Build a glossary for every domain term the hypotheses depend on. Settle each ambiguity (a scope boundary, a metric threshold, an implicit hypothesis form) from the evidence and record the decision; ask through the structured-inquiry channel when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. **Silent invention of scope, hypotheses, identity, or success criteria is forbidden.**

---

## Pipeline Contract

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Handoff Manifest; Pre-flight inquiry set; Pre-emission gate.

---

## Foundational Stanzas

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/question-or-notes` | Path or inline content | Unless the suite holds an ideation | The free-form research question, raw notes, or ad-hoc research idea to frame. A single file, a directory of fragments, or inline content piped via stdin. |
| `--suite-name <kebab-case>` | Flag + value | No | The research-suite slug. The suite folder is the dated `<YYYY-MM-DD>-<slug>/` folder `/research-ideate` created; use the one folder whose name is a date followed by `-<slug>`, ask via the structured-inquiry channel when more than one matches, and create `<today's UTC date>-<slug>/` only when the suite starts at this stage. If omitted, surface via the structured-inquiry channel before any spec write. |
| `--refine-existing` | Flag | No | When the suite folder already carries a `_spec/research-spec.md`, treat the existing spec as the starting point and apply iterative refinement. |
| `--standalone` | Flag | No | Mark the invocation as standalone (no downstream `/research-theory` consumer). The Handoff Manifest still emits with `downstream: none (standalone invocation)`. |
| `--override` | Flag | No | Proceed without the ideation artifact on a user-supplied rationale, recorded in the spec's working trace. See [Sequence Gate](#sequence-gate). |
| `--quick <slug>` | Flag + value | No | Bypass elicitation entirely; write one lightweight research brief at `<project-root>/.apothem/plans/<YYYY-MM-DD>-<kebab-slug>/brief.md`. Mutually exclusive with `--refine-existing` and the full framing workflow. See [Mode: `--quick`](#mode---quick-lightweight-research-brief). |
| `--tag <tag>` | Flag + value | No | Repeatable. Adds a tag to the lightweight brief's frontmatter `tags:` array. Only meaningful with `--quick`; ignored in default mode. |

---

## Sequence Gate

**Predecessor.** `/research-ideate` (Stage 1). This stage frames the research question against the ideation `/research-ideate` produced.

**Gate-closed behavior.** When the ideation output the suite expects is absent and no raw question or notes source resolves to bootstrap from:

```text
Blocked: run /research-ideate first.
```

Emit the blocked line, name the absent ideation artifact, and halt. Do not invent the ideation, and do not frame an invented question.

**Entry condition with source.** When a research question or notes source resolves directly (a path, a directory of fragments, or inline content), `/research-spec` frames it without re-deriving the ideation. When the source is absent or empty AND the ideation artifact is absent, surface the gap through the structured-inquiry channel instead of framing an invented question.

**Override path.** `--override` proceeds without the ideation artifact only when the user supplies a rationale through the structured-inquiry channel; the override writes a `[Gate-Override — predecessor: /research-ideate; rationale: <user-supplied>]` audit row to the spec's working trace. The override is never silent.

---

## Mode: `--quick` (Lightweight Research Brief)

> Full text in `references/mode-quick.md`. MUST read it when invoked with `--quick`; otherwise skip it.

---

## Workflow — Five Framing Phases

| Phase | Name | Step contract |
| ----- | ---- | ------------- |
| 1 | Discovery & Extraction | load-context |
| 2 | Aims Hierarchy, Question Framing & Hypothesis Crystallization | execute (R3 falsifiability · R10 theoretical anchor) |
| 3 | Scope & Criteria Drawing | execute |
| 4 | Success Metrics & Glossary | execute |
| 5 | Question-Resolution Sweep & Emission | gate + report |

### Phase 1 — Discovery & Extraction

> Full text in `references/step-01-discovery-extraction-and-3-more.md`. MUST read it in full before executing this step.

### Phase 2 — Aims Hierarchy, Question Framing & Hypothesis Crystallization (R3 Falsifiability, R10)

> Full text in `references/step-01-discovery-extraction-and-3-more.md`. MUST read it in full before executing this step.

### Phase 3 — Scope & Criteria Drawing

Draw the scope with **explicit inclusion criteria** (what the study covers) and **explicit exclusion criteria** (what it deliberately leaves out). A scope without an exclusion boundary is a scope that grows without bound. Every boundary the source leaves implicit surfaces through the structured-inquiry channel; the inclusion and exclusion criteria are the screening contract `/research-sources` applies to every candidate source.

### Phase 4 — Success Metrics & Glossary

> Full text in `references/step-01-discovery-extraction-and-3-more.md`. MUST read it in full before executing this step.

### Phase 5 — Question-Resolution Sweep & Emission

> Full text in `references/step-01-discovery-extraction-and-3-more.md`. MUST read it in full before executing this step.

---

## Mandates

| Mandate | Application |
| ------- | ----------- |
| **R3 — Falsifiability** | Every hypothesis is a testable, refutable prediction with its null form; null-result handling is recorded. The spec REFUSES to promote a hypothesis that admits no refuting observation. |
| **R4 — Citation Integrity** | Any source the question or notes cite resolves to a real reference (permalink / DOI / commit-pin) per `rules/ten-dimension-check.md` dimension 9; phantom citations are findings. |
| **R2 — Reproducibility** | Success metrics name the measurement procedure so an independent party measures them the same way; the spec forward-declares the reproducibility surface `/research-design` formalizes. |
| **R7 — Evidence Strength Fits the Contribution Type** | Metrics resting on a statistical claim name the effect-size and uncertainty form, not a bare p-value threshold; multiple-comparison handling is forward-declared where applicable; a proof or interpretation names the check it must pass. |
| **R10 — Contribution Framing** | The contribution type and acceptance criteria are recorded; the study anchors to a named framework forward-referenced to `/research-theory`, or records why the theory stage is skipped. Each objective is checkable; each research question is framed in the discipline's structured form. |
| **Discipline profile** | `{suite}/_inputs/discipline-profile.md` is written here per `skills/research-suite/references/discipline-profile.md`; the mission is saved verbatim to `{suite}/_spec/mission.md`. |
| **Contribution parsimony & distinctness (R3)** | Each contribution the hypotheses commit to is distinct and substantial, and, where the contribution has separable parts, the implied design surface resolves to a minimal-yet-effective set of ablatable components so each hypothesis maps to a component whose marginal contribution the downstream ablation can isolate, per `skills/research-suite/references/advancement-gate.md`. Contributions that collapse into one are framed as one. |
| **Rigor scaled to venue ambition (R2, R7)** | The depth of the required rigor floor (the comparison protocol the discipline profile records, effect sizes with their uncertainty, budget parity, the tuning split — each where the method family uses it, all forward-declared here, run downstream) scales to the target-venue ambition per `skills/research-suite/references/advancement-gate.md`; the success metrics forward-declare the reproducibility-evidence outputs that scaffold the deliverable's evidence package. Unspecified ambition surfaces as a `USER-CONFIRM` placeholder, never invented. |
| **R1 / R5 / R6 / R8 / R9 — Forward-Declared** | Authoritative sources (R1), a plan frozen before evidence (R5), ethics / conflicts (R6), open, findable outputs (R8), and the discipline's reporting standard (R9) are applicability-attested here and operationalized downstream (`/research-theory`, `/research-sources`, `/research-design`, `/research-paper`); the Handoff Manifest carries the per-mandate attestation. |
| **Authority** | Every scope boundary, metric threshold, hypothesis form, and glossary definition the source leaves implicit routes through `rules/authority-inquiry.md` via the structured-inquiry channel; identity / scope / naming-of-public-surfaces block emission as `USER-CONFIRM` placeholders until resolved. |
| **Self-application** | The candidate spec passes the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` before promotion; the Handoff Manifest carries the attestation. |

---

## Output

| Artifact | Path | Purpose |
| -------- | ---- | ------- |
| Research spec | `{suite}/_spec/research-spec.md` | The promoted spec ready for `/research-theory` (or `/research-sources` when theory is skipped). Seven sections: question · contribution type and acceptance criteria · falsifiable hypotheses (with nulls) · scope · inclusion/exclusion criteria · success metrics · glossary. |
| Mission | `{suite}/_spec/mission.md` | The user's original request, verbatim and dated; never edited. |
| Discipline profile | `{suite}/_inputs/discipline-profile.md` | The field, method family, contribution type, evidence norms, reporting standard, comparison protocol, format, and skipped stages with reasons. |
| Handoff Manifest | `{suite}/_inputs/handoff-manifest.yml` | Emitted unconditionally with section-completeness, open-vs-resolved counts, and the R1–R10 attestation block, plus `contribution-type`, `discipline-profile` and `skipped-stages`; on standalone invocation it emits with `downstream: none (standalone invocation)`. |
| Lightweight brief (`--quick`) | `<project-root>/.apothem/plans/<YYYY-MM-DD>-<kebab-slug>/brief.md` | The single-shot research brief; question + hypotheses + scope + success metric. |

---

## Example — Default framing run

> Full text in `references/examples-and-1-more.md`. SHOULD read it before composing the final output.

---

## Decision Tree

> Full text in `references/examples-and-1-more.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Critical Rules

- **NEVER fabricate scope, hypotheses, identity, or success criteria.** A gap no evidence settles routes through the structured-inquiry channel per `rules/interactive-questions.md`.
- **NEVER promote an unfalsifiable hypothesis.** A prediction that admits no refuting observation is re-framed until it carries a null form per R3; a claim that tests no hypothesis names what would count against it.
- **NEVER draw a scope without an exclusion boundary.** Inclusion and exclusion criteria are the screening contract the downstream stage applies.
- **NEVER state a success metric without its measurement procedure.** Reproducibility (R2) begins at the metric definition.
- **NEVER suppress an ambiguity to reduce user burden.** A needed question outweighs the interruption (`rules/interactive-questions-detail.md`, "Anti-Patterns").
- **NEVER emit `_spec/research-spec.md` without all seven sections.** Question · contribution type and acceptance criteria · hypotheses · scope · inclusion/exclusion criteria · success metrics · glossary are mandatory.
- **NEVER carry a non-distinct or non-substantial contribution.** Each contribution the hypotheses commit to is distinct, substantial, and, where it has separable parts, mapped to an ablatable component per `skills/research-suite/references/advancement-gate.md`; contributions that collapse into one are framed as one (R3).
- **NEVER fix the rigor floor below the target-venue ambition, or invent that ambition.** The required rigor floor scales to the ambition per `skills/research-suite/references/advancement-gate.md`; an unspecified ambition surfaces as a `USER-CONFIRM` placeholder through the structured-inquiry channel, never a fabricated target (R2, R7).

---

## Recommended Next Step

Invoke `/research-theory` to develop the named theoretical framework this spec anchors to into the study's theoretical grounding before the evidence base is assembled; `/research-theory` is the pipeline successor that consumes the promoted `_spec/research-spec.md` and its forward-referenced theoretical anchor.
