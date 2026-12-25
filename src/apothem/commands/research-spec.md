---
name: "research-spec"
version: "0.2.0"
updated: "2026-12-22"
description: "Frames a research question as a testable spec with falsifiable hypotheses. Use for 'frame this research question'."
argument-hint: "[path/to/question-or-notes] [--suite-name NAME] [--refine-existing] [--standalone] [--override] [--quick SLUG [--tag TAG]]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep"
---

# /research-spec — Frame the Research Question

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

**Pipeline position.** **Stage 2 of 13.** The sequence is `/research-ideate → /research-spec → /research-theory → /research-sources → /research-synthesis → /research-proposal → /research-design → /research-experiment → /research-analysis → /research-paper → /research-review → /research-publish → /research-disseminate`. This command consumes the ideation that `/research-ideate` produced, accepts a free-form question, raw notes, or an ad-hoc research idea as input, and emits the Handoff Manifest the downstream stages consume.

**Handoff Manifest.**

- **Consumed.** `{suite}/_inputs/ideation.md` (the ideation from `/research-ideate`) when present, otherwise the research question or notes source the user supplies (see the Sequence Gate). When `/research-ideate` ran, the Handoff Manifest at `{suite}/_inputs/handoff-manifest.yml` per `src/apothem/schemas/handoff-manifest.yaml` is read for its attestation block.
- **Emitted.** `{suite}/_inputs/handoff-manifest.yml` per the schema at `src/apothem/schemas/handoff-manifest.yaml`. The manifest carries the authored `_spec/research-spec.md` path, the spec's section completeness (question · contribution type and acceptance criteria · hypotheses · scope · inclusion/exclusion criteria · success metrics · glossary), the Question-Resolution Audit's open-vs-resolved counts, the Deferral Ledger's downstream routing entries, the rigor-mandate attestation block (R1–R10 applicability per §Mandates), and the `contribution-type`, `discipline-profile` and `skipped-stages` fields (each skipped stage with its reason). Also emitted: `{suite}/_spec/mission.md` and `{suite}/_inputs/discipline-profile.md`.

**Pre-flight inquiry set.** The suite-name inquiry surfaces before any spec write per `rules/interactive-questions.md`. Every implicit hypothesis form, every unstated scope boundary, every undefined success threshold enters the inquiry set; every authoritative-data gap surfaces as a `USER-CONFIRM` placeholder (the `kind=`-tagged form) per the channel rule.

**Pre-emission gate.** The fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` runs against the candidate `_spec/research-spec.md` before promotion. The Handoff Manifest carries the gate attestation block; failure on any bar blocks promotion until resolved.

---

## Foundational Stanzas

The four standing surfaces every run inherits from `AGENTS.md` and the active harness mirror, scoped to the research-spec domain. Both default mode and `--quick` mode are bound by these stanzas.

### Refusal & Escalation

REFUSE any task whose scope exceeds this stage's stated mission (default mode produces a spec-grade `_spec/research-spec.md`; `--quick` mode produces a single project-local lightweight research brief). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. When framing surfaces a contradiction the user must resolve — two hypotheses that cannot both hold, a scope that excludes its own success metric — halt and surface the contradiction instead of silently choosing.

### Output Surface

Default mode emits `{suite}/_spec/research-spec.md` (the promoted spec) and `{suite}/_inputs/handoff-manifest.yml` (the Handoff Manifest) per the suite-locality invariant at `rules/context-management-scratch.md` §2 and the research-suite storage convention. `--quick` mode emits `<project-root>/.apothem/plans/<YYYY-MM-DD>-<kebab-slug>/brief.md` (a project-local folder holding one lightweight research brief). NEVER write to a global plans directory under any harness's config root (e.g., `~/.claude/.plans/` for the claude_code harness), and NEVER write to any other global-ecosystem location (`~/.config/`, `/etc/`, vendored language-runtime trees). `--quick` refuses any path that resolves under any harness's config root or any sibling global location; refusal is explicit per §Mode `--quick`.

### File-Authoring Contract

Spec and brief files (default mode's `{suite}/_spec/research-spec.md` and `--quick` mode's `<project-root>/.apothem/plans/<YYYY-MM-DD>-<kebab-slug>/brief.md`) are plan-internal artifacts under `.apothem/**`. When this stage incidentally authors a non-plan file (a fresh or updated `<project-root>/.gitignore` snippet), the file follows the host's existing convention.

### Structured Inquiry on Ambiguity

When uncertain about identity / scope / preference / security / naming / infrastructure / version data — or about any hypothesis form, scope boundary, metric threshold, inclusion criterion, or glossary definition that materially affects the spec — route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3 (rationale / recommendation / default-pointer). Free-form prose questions as primary input are forbidden. NEVER fabricate authoritative data; gaps surface as `USER-CONFIRM` placeholders (the `kind=`-tagged form) until the user supplies them.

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

`--quick` is the lightweight path: `/research-spec` writes a single project-local research brief in seconds, bypassing the full framing workflow. Default mode (invocation without `--quick`) and `--quick` mode are mutually exclusive per invocation.

### Behavior

1. **Resolve the current project root.** Walk upward from `pwd` to the nearest `.git/` parent; that ancestor is the project root. When no `.git/` is found on the path to the filesystem root, halt with structured inquiry per `rules/interactive-questions.md` §3 (`question`: how to proceed; options `Use this directory` / `Let me cd first (Recommended)` / `Create a new project here` / `Cancel`, each carrying the three-segment body).
2. **Refuse global-ecosystem paths.** When the resolved root is any harness's config root (e.g., `~/.claude/` for the claude_code harness) or any other global-ecosystem location (`~/.config/`, `/etc/`, vendored language-runtime trees), halt with an explicit refusal — `--quick` writes are project-local by design.
3. **Ensure `<project-root>/.apothem/plans/` exists.** Create the directory when absent. In a git project, run `git check-ignore -q .apothem/private`; when it fails, append the canonical snippet, the `.gitignore` block of `rules/canonical-layout.md` §8, and tell the user. A project that already ignores `.apothem/*` is left as it is.
4. **Compose the destination path.** The brief is a named folder holding one file, `<YYYY-MM-DD>-<kebab-slug>/brief.md`, the folder convention every plan follows (`site/content/docs/reference/plans-discipline.mdx` §2): `YYYY-MM-DD` is today's UTC date and `<kebab-slug>` is the user-supplied slug validated as kebab-case (`^[a-z0-9]+(-[a-z0-9]+)*$`). When the folder already exists, ask whether to pick another slug or stop; never overwrite.
5. **Write the lightweight research brief.** The brief sits in the plans folder, so its frontmatter carries every field `src/apothem/schemas/plan.schema.json` requires: `title` (the research question in a few words; the slug in words when none is given), `project` (the git remote address without any credential in it, else the project folder's name; never an absolute path, since the brief can be committed), `created` and `updated` (both today's UTC date, `YYYY-MM-DD`), `status` (`draft`), `tags` (array from `--tag` invocations; empty array when none supplied), `supersedes` and `promotes-to` (both empty arrays), plus `kind` (`quick`) so the `/plan` stages never pick the brief as a suite. It may also carry `name` (the slug). Check the frontmatter against that schema before writing; nothing validates it after the write. Body carries the question, one or more falsifiable hypotheses with null forms (R3), a short scope statement, and the success metric. The brief is a single-shot artifact, not the seven-section spec.
6. **Print metadata-only output.** Emit the absolute destination path, the resolved project root, the chosen folder and filename, and a one-line confirmation. Do NOT echo the brief body or any pipeline state.

### Mutual Exclusivity

`--quick` is mutually exclusive with `--refine-existing` and with the full framing workflow's output (`_spec/research-spec.md`, the Handoff Manifest). When `--quick` is supplied, the framing workflow does NOT execute; the stage writes the single brief and exits. Without `--quick`, the framing workflow executes per the phases below.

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

Read the question or notes in full. For notes over the `files.prose_tokens.split` setting (default 50,000 tokens), split by content via parallel `Explore` agents per `rules/agent-orchestration.md` (one chunk per agent, each at most the `files.prose_tokens.chunk` setting, default 10,000 tokens). At every clause, triple-extract: the **claim** the source asserts, the **scope** it implies, the **success condition** it presumes. Surface the prose's implicit research domain and the adjacent domains its assumptions inherit.

**Establish the suite folder.** Per `rules/context-management-scratch.md` §2, every `_inputs/` and `_spec/` directory is a direct child of a research-suite folder. The suite folder is `<project-root>/.apothem/plans/<YYYY-MM-DD>-<kebab-slug>/`: the date the suite's first stage created it, then the suite name. When the suite name is provided via `--suite-name`, use the one folder whose name is a date followed by `-<slug>`, which `/research-ideate` created (ask via the structured-inquiry channel when more than one matches), or create `<today's UTC date>-<slug>/` when none exists, then create `{suite}/_spec/` directly; otherwise surface the name via the structured-inquiry channel before any spec write.

**Save the mission verbatim.** When `{suite}/_spec/mission.md` does not exist, write the user's original request to it word for word, with the date; it is never edited afterwards, and the spec-compliance audit of `skills/research-suite/references/advancement-gate.md` checks every later artifact against it.

**Write the discipline profile.** Write `{suite}/_inputs/discipline-profile.md` per `skills/research-suite/references/discipline-profile.md`: the field, the method family, the contribution type, the evidence norms, the frozen-plan form, the reporting standard (found now, or recorded as `none exists`), the comparison protocol, the abstract form, the notation and format, the ethics scope, and any stage to skip with its reason. A field the sources leave unsettled is written as `TODO(clarify)` and raised through the structured-inquiry channel; nothing is assumed from a default discipline. Every later stage reads this profile.

### Phase 2 — Aims Hierarchy, Question Framing & Hypothesis Crystallization (R3 Falsifiability, R10)

Structure the inquiry as an **aims-and-objectives hierarchy** before crystallizing hypotheses: a single **broad aim** (the study's overarching purpose) decomposes into **specific objectives**, each objective resolves to one or more **research questions**, and each question resolves to a **falsifiable hypothesis**. Every objective is specific, checkable, achievable, relevant and bounded in time; an objective that names no checkable end-state is returned for restatement, never carried as a vague aspiration.

**Name the contribution type and the acceptance criteria.** Record one contribution-type value from the table in `skills/research-suite/references/discipline-profile.md` (`method`, `mechanism`, `empirical-finding`, `dataset-or-resource`, `design`, `proof`, `interpretation`, `position`, `synthesis` or `replication`); the same value goes into the handoff manifest's `research.contribution-type` field. Then write the **acceptance criteria**: the checkable conditions under which the user would call the mission done — for an empirical method, the baselines it must match or beat on which test cases; for a proof, the statement proved under the stated assumptions; for an interpretation, the corroboration the reading needs. The `/research` improvement loop routes back to design or experiment until these criteria pass or the round cap is reached.

Frame each research question in the **structured form the discipline uses**, recorded in the discipline profile and approved through the structured-inquiry channel: for an interventional health question, population, intervention, comparator and outcome; for an exposure question, population, exposure, comparator and outcome; for historical or textual work, the corpus, period and phenomenon; for a computational method, the task, the test cases, the baselines and the metric; for formal work, the objects, the property and the assumptions. The form is the question's structural contract; a question whose parts the source leaves implicit surfaces through the channel before the hypothesis crystallizes.

Anchor the study to a named **framework** where one applies (R10) — the theory, model, formal setting or conceptual lens the hypotheses operationalize — and **forward-reference it to `/research-theory`**, which develops it. When the theory stage is skipped (the discipline profile records the reason, for example an engineering benchmark that tests no theory), the spec records the skip and its reason; otherwise a study with no anchor is a `USER-CONFIRM` placeholder until the user names the lens or declares the study atheoretical-by-design with its rationale.

Re-frame each research question as one or more **falsifiable hypotheses** — testable, refutable predictions, each paired with its **null form** (the state of the world that, if observed, refutes the hypothesis). For a contribution type that tests no hypothesis (a proof, a reading of sources, a design), state the claim and what would count against it: a counterexample, a contrary source, a failed evaluation. A question that admits no refuting observation is not a research question; surface the unfalsifiability through the structured-inquiry channel and re-frame until each hypothesis carries a null. Record null-result handling: a hypothesis the evidence refutes or fails to support is a recorded outcome, never suppressed (R3).

**Constrain to distinct, parsimonious, ablatable contributions.** Each contribution the hypothesis set commits to MUST be distinct and substantial — not an increment of, nor a near-duplicate of, another contribution in the same program — and, where the contribution has separable parts, the design surface the hypotheses imply MUST resolve to a minimal-yet-effective set of ablatable components and tunable knobs, so each hypothesis maps to a single component whose marginal contribution can later be isolated. Where it has none (a proof, a reading of sources, an observational finding), each claim stands on its own evidence. This is a forward reference to the ablation the design and experiment stages run: a component the hypotheses cannot separate is a component the downstream ablation cannot attribute a gain to, per `skills/research-suite/references/advancement-gate.md`. Two hypotheses that collapse into one contribution under examination are one hypothesis, framed as such rather than double-counted (R3).

### Phase 3 — Scope & Criteria Drawing

Draw the scope with **explicit inclusion criteria** (what the study covers) and **explicit exclusion criteria** (what it deliberately leaves out). A scope without an exclusion boundary is a scope that grows without bound. Every boundary the source leaves implicit surfaces through the structured-inquiry channel; the inclusion and exclusion criteria are the screening contract `/research-sources` applies to every candidate source.

### Phase 4 — Success Metrics & Glossary

Declare **success metrics** an independent party measures the same way (R2 reproducibility): each metric names what is measured, the threshold that constitutes success, and the measurement procedure. Where a metric rests on a statistical claim, name the effect-size and confidence-interval form per R7, never a bare significance threshold. Build a **glossary** for every domain term the hypotheses, scope, or metrics depend on; an undefined term is defined from the sources, or asked about when they do not settle it, before the spec promotes.

**Scale the rigor floor to the target-venue ambition.** The depth of the required rigor floor — the comparison protocol the discipline profile records, the effect-size-with-uncertainty reporting form, budget parity across comparators, and the split that separates tuning from evaluation, each where the method family uses it, all forward-declared here and run downstream — scales to the ambition of the target venue (R2, R7): a higher-ambition target raises the bar the success metrics and the downstream artifact set MUST meet, per `skills/research-suite/references/advancement-gate.md`. The success metrics accordingly forward-declare the reproducibility-evidence outputs that will scaffold the deliverable's evidence package, so the artifacts are assembled once and shipped as the same set. Surface the target-venue ambition as a `USER-CONFIRM` placeholder (the `kind=`-tagged form) when the source leaves it unspecified; NEVER invent it.

### Phase 5 — Question-Resolution Sweep & Emission

Definitively resolve every ambiguity — every implicit hypothesis form, every unstated scope boundary, every undefined metric threshold, every glossary gap, every authoritative-data gap — before emission: settle each one from the evidence and record the decision; ask through the structured-inquiry channel when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. Log every invocation, and every ambiguity decided from the evidence, in the Question-Resolution Audit (question · trigger · options · selection · resolution status); silent-defaulted rows are forbidden. Run the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate spec; on PASS, promote to `{suite}/_spec/research-spec.md` and emit the Handoff Manifest. Fix a failed bar, then recheck it and any bar the fix touched, up to the `review.round_cap` setting (default 3); past the cap the verdict is BLOCKED (`rules/pre-emission-gate-bars.md` §3).

**Revise every dependent.** When the spec changes — a question or hypothesis reworded, a scope boundary or criterion moved, a metric or glossary term redefined — after a downstream stage has read it, list every artifact that cites the changed element (the theory's constructs, the source ledger's screening criteria, the synthesis, the proposal's aims, the study design, the analysis plan, the paper) and revise or flag each in the same pass per `rules/propagation.md` §2. A change that reaches a frozen preregistration is recorded as a disclosed deviation (R5), never edited into the frozen file. Record the list and each outcome in the spec's Question-Resolution Audit.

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

```text
$ /research-spec ./notes/port-ledgers.md --suite-name port-ledger-study

[Phase 1] Read 1 notes file (2.9K tokens). Triple-extracted: claim "customs ledgers under-record coastal trade after the 1840 tariff change"; scope "one port's ledgers, 1830–1850"; success condition "a recorded gap between ledger and independent cargo records".
[Phase 1] Suite folder created: <project-root>/.apothem/plans/2026-12-20-port-ledger-study/_spec/; mission saved verbatim to _spec/mission.md.
[Phase 1] Discipline profile written: archival history · argument-based method family · contribution type `interpretation` · reporting standard: none exists (recorded) · theory stage kept · comparison protocol: corroboration across independent record series.
[Phase 2] Acceptance criteria: the gap holds across two independent record series, with every disagreement explained or listed. H1: "ledger entries fall short of cargo-manifest counts after 1840"; counter-evidence: matching counts in the manifests. H2 carried a non-refutable framing → structured inquiry fired → re-framed with what would count against it.
[Phase 3] Scope drawn. Inclusion: one port, 1830–1850, ledger and manifest series. Exclusion: inland trade, private merchant letters (one undefined boundary → inquiry → user excluded letters).
[Phase 4] 1 success metric: the share of matched voyages whose ledger and manifest records disagree, with its uncertainty from the sampling of voyages. Glossary: 6 terms defined.
[Phase 5] Question-Resolution Audit: 3 invocations, 3 resolved, 0 silent-defaulted. Fifteen-bar gate PASS.
[Phase 5] Promoted to _spec/research-spec.md; Handoff Manifest emitted; downstream: /research-theory.
```

---

## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-06-15 %%
%% cross-reference: rules/interactive-questions.md (channel) %%
flowchart TD
    Start[/research-spec invoked/] --> Quick{--quick flag set?}
    Quick -->|yes| Brief[Resolve project root · write lightweight brief · exit]
    Quick -->|no| Source{Question or notes source resolves?}
    Source -->|no| AskSrc[structured inquiry: surface the missing source · do not invent]
    Source -->|yes| Refine{--refine-existing and research-spec.md exists?}
    Refine -->|yes| Iter[Iterative refinement on existing spec]
    Refine -->|no| Fresh[Fresh framing run]
    Iter --> P1[Phase 1: Discovery and Extraction]
    Fresh --> P1
    P1 --> P2[Phase 2: Hypothesis Crystallization]
    P2 --> Fals{Every hypothesis carries a null form?}
    Fals -->|no| AskFals[structured inquiry: re-frame the unfalsifiable hypothesis]
    AskFals --> P2
    Fals -->|yes| P3[Phase 3: Scope and Criteria Drawing]
    P3 --> P4[Phase 4: Success Metrics and Glossary]
    P4 --> P5[Phase 5: Question-Resolution Sweep]
    P5 --> Open{Open ambiguities remain?}
    Open -->|yes| AskOpen[structured inquiry: surface each unresolved boundary or threshold]
    AskOpen --> P5
    Open -->|no| Gate{Fifteen-bar pre-emission gate PASS?}
    Gate -->|no| Revise[Revise the failing bar · recheck it and any bar touched]
    Revise --> Gate
    Gate -->|yes| Emit[Promote to _spec/research-spec.md · emit Handoff Manifest]
```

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

## Bindings

- **Drives →** ● `commands/research-theory.md` (the downstream consumer; `/research-theory` consumes the promoted `_spec/research-spec.md` and develops its forward-referenced theoretical framework). ● `{suite}/_spec/research-spec.md` (the principal artifact). ● `{suite}/_inputs/handoff-manifest.yml` (the Handoff Manifest). ◐ Standalone-invocation users (Handoff Manifest emits with `downstream: none (standalone invocation)`).
- **Satisfies →** ● The research-pipeline design contract's per-stage row 2 (question-framing stage; emits the aims-hierarchy + falsifiable-hypothesis spec with its theoretical anchor). ● `rules/interactive-questions.md` §1 channel obligation (every ambiguity the evidence does not settle routes through the structured-inquiry channel). ● `rules/context-management-scratch.md` §2 suite-locality invariant.
- **Established by ↑** ● `commands/research-ideate.md` (the upstream producer of the ideation this stage frames). ● `commands/plan-spec.md` (the shape exemplar this stage mirrors). ● The research-suite rigor mandates R1–R10.
- **Gated by ←** ● The Sequence Gate (`/research-ideate` ideation present, or a resolving question/notes source, or `--override` with rationale). ● `rules/interactive-questions.md` (every structured-inquiry invocation conforms). ● `rules/pre-emission-gate.md` (the fifteen-bar gate runs before promotion).
- **Cross-bound with ↔** ↔ `commands/research-ideate.md` (Ideate → Spec handoff; this stage frames the ideation `/research-ideate` produced). ↔ `commands/research-theory.md` (Spec → Theory handoff; `/research-theory` consumes research-spec.md and its theoretical anchor). ↔ `commands/research.md` (the `/research` wrapper dispatches this stage as a workflow phase). ↔ `skills/research-suite/SKILL.md` (the knowledge surface this stage resolves by path for the rigor mandates R1–R10 and lifecycle). ↔ `rules/cognitive-identity.md` (the cognitive checks and seven expertise axes). ↔ `rules/visual-leverage.md` (the Decision Tree diagram carries provenance + verified + cross-reference headers).
