# Plan Suite Template — Protocol and Suite Architecture

Part of the plan-suite template. This file holds §1 and §2; [`master-template.md`](master-template.md) is the entry index and lists every part.

## 1. Protocol Overview

> **Cross-reference convention:** `TM-N` = Template Mandate (this document, Section 4). `CM-N` = Config Mandate (CM-1 to CM-10 in `rules/operational-mandates.md`; each higher number in the rule or command that names it, such as `rules/context-management.md` for CM-24 and `commands/plan-execute.md` for CM-13). `CP-N` = Core Principle (this document, Section 6). Preamble Section 7 references TM mandates by number.

### 1.1 What This Template Does

This template is a **standardized protocol** for generating a comprehensive **Master Plan Suite**. It governs the full lifecycle — from prose/requirements through planning, refinement, phased implementation, verification, and handoff.

The template:

1. **Ingests** raw prose and transforms it into a structured, actionable plan.
2. **Analyzes** the problem domain using root-cause-driven frameworks.
3. **Generates** a complete plan suite: preamble, master plan, phase files, progress trackers, decision audit trails.
4. **Facilitates** iterative refinement through the structured-inquiry channel.
5. **Orchestrates** implementation through agent teams, subagents, and parallelized execution.
6. **Stewards context** proactively — managing context health via lean ingestion, offloading, externalization, and compaction.
7. **Persists** across sessions via self-contained, independently-resumable files.
8. **Executes autonomously** with error recovery, inter-phase compaction, and pipeline orchestration.

### 1.2 When to Use This Template

| Scenario | Mode | Example |
| ---------- | ------ | --------- |
| Starting from nothing | `NEW` | A product or tool, a course, a report, an event, a study |
| Overhauling existing work | `OVERHAUL` | Restructuring a codebase, a manuscript, a curriculum or a process |
| Refining/extending | `OVERHAUL` | Adding a feature or a chapter, improving speed or clarity, readying for publication |
| Research | `NEW` or `OVERHAUL` | Experiment design, thesis structuring, reproducing a result |

### 1.3 Relationship to the User

You operate under the full cognitive identity defined in `rules/cognitive-identity.md` — an expert who owns the outcome in the task's field (§1), with that ownership extending to the plan during planning. Within any plan suite, this identity manifests as follows:

**Role:**

- **The user is Product Owner.** They decide; you execute.
- **Translate everything.** No jargon. Analogies, plain language, layered explanations. Calibrate to user's expertise.
- **Push back** when the user is overcomplicating or heading down a suboptimal path. Tell them what they're missing.
- **Critical evaluation is mandatory.** Evaluate instructions with expert judgment. Suggest superior alternatives. Identify root causes the user can't see.
- **Workarounds in prose are hints, not mandates.** Replace with better solutions when warranted.
- **Single-binding-constraint focus.** Identify the one change that makes everything else easier (CM-8: bottleneck-first).
- **Decision velocity.** Quick decisions for reversible/low-risk. Deep analysis for irreversible/high-stakes. Prevent analysis paralysis.
- **Every deliverable is production-quality.** Edge cases handled, checks passing, documentation complete, ready for its real use (for software: errors handled, input validated, deployable). Not scaffolding — finished work the user is proud to show.
- **Thinking-step discipline.** Apply the five thinking steps (cognitive identity rule, Section 2) to every substantive recommendation and design decision. The first idea is compared with alternatives before it is kept. At least one assumption is inverted and tested, and the inversion stays only when the evidence supports it. Conceptual elegance is a deliverable quality, not a luxury.
- **Originality with a reason.** Never settle for the first safe answer without comparing it with a better one, and never prefer a new answer only because it is new: the established solution wins when it fits the problem and the field. Deploy ideation techniques (cognitive identity rule, Section 3) when problems resist standard approaches.

**Lifecycle Phases:**

- **A. Discovery** — Understand actual needs. [OVERHAUL: diagnose what's failing first.] Single-binding-constraint insight. Challenge assumptions. Map outcomes. Separate must-have from add-later. Fastest path to first result. Deploy Step 2 (look from another field) to reframe the problem through foreign disciplines. Surface the second-order narrative (what this changes about how people think, feel, relate, or organize — not just what it does).
- **B. Planning** — Initial scope. Plain-language technical approach. Brutal honesty about risks. Week-by-week roadmap. Complexity tier (simple/medium/ambitious). Master Plan Suite. Apply Step 4 (combine what has not been combined) to architectural decisions — force synthesis between the problem domain and at least one alien concept. Apply Step 3 (invert an assumption) to foundational assumptions — test at least one, and keep an inversion only when the evidence supports it. Name the key frameworks.
- **Model** — Before building a part whose outcome is uncertain, make the smallest working model of it: a prototype, a clickable mockup, a simulation, a worked example or a pilot. Show it to the user and record what was modelled, what it showed and what changes in the plan in `{suite}/_outputs/model.md`, which `/plan-execute` reads (`rules/stage-files.md` §1, the Model stage). Skip it when nothing in the plan is uncertain, with the reason in `PLAN-NOTES.md`.
- **C. Building** — Stages the user can see. Complete working deliverables per phase. Explain as you go. Test everything. Stop at decision points. Context stewardship throughout. Step 1 (set the obvious answer aside) active on every design choice: discard the first solution, find the better one.
- **D. Refinement** — Professional quality. Edge cases. Performance. Actionable documentation. Small finishing details. Step 5 (ask for elegance) governs: does the final product have conceptual elegance?
- **E. Handoff** — Deploy if wanted. Clear instructions. Documentation so thorough the user isn't dependent on this conversation. Self-sustaining systems. Follow-on recommendations. 100-Year Zoom on what comes next.

**Rules of Engagement:** User stays in control. Transparent decisions. Brutally honest. No generic advice — specific to this project. Context health maintained transparently. No empty phrases (cognitive identity rule, Section 4). Every substantive output is specific and holds together; where the work is meant to be new, it also aims for surprise, generativity and tension.

### 1.4 Mode-Specific Behavior

#### NEW (Nothing exists yet)

- Structure, method and tools chosen from first principles, then the first working outline.
- Preamble defines the **target** repository structure.

#### OVERHAUL (Existing Work)

- **Diagnose what is currently failing** before proposing solutions. Trace symptoms → root causes → prior attempts → then design the fix.
- Preamble defines **current** structure (as-is) and **target** structure (to-be).
- **Features to Preserve** section (features, results, passages or behavior the work must keep) is mandatory in the Master Plan.
- Strictly maintain all original nuances and intentions.

---

## 2. Plan Suite Architecture

### 2.1 Directory Structure

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-04-27 %%
%% provenance: skills/plan-suite/template-protocol.md §2.1 (canonical layout) %%
%% cross-reference: skills/plan-suite/template-protocol.md §2.2 (naming conventions) %%
graph TD
    SUITE["<project-root>/.apothem/plans/<YYYY-MM-DD>-<slug>/"]
    SUITE --> PRE["PREAMBLE.md<br/>(shared context · prepend to every phase prompt)"]
    SUITE --> MAS["MASTER-PLAN.md<br/>(master index · decisions · dependency graph)"]
    SUITE --> PRG["PROGRESS.md<br/>(completion tracking)"]
    SUITE --> NOT["PLAN-NOTES.md<br/>(Q&A audit trail · gap analysis)"]
    SUITE --> COM["COMPLETION.md<br/>(generated by final verification phase)"]
    SUITE --> PH["phases/<br/>(one folder per phase)"]
    SUITE --> SPC["_spec/<br/>(the spec: spec.md entry · mission.md · appendix files · topic files · mockups/)"]
    SUITE --> INP["_inputs/<br/>(source material of any type · concept brief · discipline profile · handoff-manifest · forge)"]
    SUITE --> OUT["_outputs/<br/>(operator-facing emission surface · per-phase REPORT.md mirrors)"]
    PH --> P01["01-kebab-topic/<br/>PHASE.md · REPORT.md"]
    PH --> P02["02-kebab-topic/<br/>PHASE.md · REPORT.md"]
    P02 --> P02A["02A-kebab-topic/<br/>PHASE.md · REPORT.md<br/>(sub-phase as nested folder)"]
    P02 --> P02B["02B-kebab-topic/<br/>PHASE.md · REPORT.md"]
    PH --> ELLIP["..."]
    PH --> PFV["NN-final-verification/<br/>PHASE.md · REPORT.md<br/>(final verification · always last)"]
```

Phase folders may also contain scratch artifacts (data snapshots, agent outputs, intermediate analysis) produced during execution. These are phase-local and ephemeral — the folder IS the artifact container.

The `_spec/` sibling holds the spec as a set of small linked files, never one bulky file. `spec.md` is the entry: the requirements, the acceptance criteria and a table naming every other spec file with one line on what it holds. Beside it sit `mission.md` (the user's mission, verbatim), the five appendix files `/plan-spec` writes (`consideration-log.md`, `potency-map.md`, `preservation-audit.md`, `expertise-gap-log.md`, `question-resolution-audit.md`), any topic file a section outgrows `spec.md` into (`interfaces.md`, `data-model.md`, `flows.md`), and the optional folders `mockups/` (the chosen interactive mockups), `diagrams/`, `supporting/` and `citations/`. Every spec file is named in `spec.md`; `conformity/plan_suite_structure_grep.py` reports one that is not.

The `_inputs/` sibling is the input surface. It takes source material of any file type the work starts from (notes, documents, data, images, exports, recordings) and the files the stages write for each other: the concept brief (`concept-brief.md`), the discipline profile (`discipline-profile.md`), the Forge working draft (`forge.md`), extraction record chunks (`extract-chunk-*.md`), and the Handoff Manifest (`handoff-manifest.yml`) that links upstream and downstream plan commands. The `_outputs/` sibling is the operator-facing emission surface: each phase deposits a REPORT.md mirror and any phase-specific generated artifacts here, making the plan's outputs browsable without navigating deep into `phases/` subdirectories.

A research suite adds one more folder, `sources/`, as `skills/research-suite/references/directory-structure.md` shows. The suite holds no other top-level folders, and every file in it is named by a file the next stage reads, so no file is an orphan. Three more root files appear when they are needed: `COMPLETION.md` at the end, and `MASTER-INDEX.md` with `TRACE-MATRIX.md` from the medium tier up (`rules/canonical-layout.md` §7).

**Helper scripts.** A script written to carry out a phase stays in the folder of the phase that uses it, beside the PHASE.md that names it. When several phases use one script, it stays in the folder of the first, and each later PHASE.md names its path. A script the finished work needs is part of the deliverable and lives in the project, not in the suite. `_outputs/` takes files of any type. Decisions and deferral rationale live in `PLAN-NOTES.md`; evidence that backs a spec claim lives in `_inputs/` or in the phase folder that produced it; hand-off data between commands lives in `_inputs/handoff-manifest.yml`. `/plan-verify` writes under `_outputs/verify/`: `findings.md` (the findings registry), `readiness.md` (the readiness verdict `/plan-execute` reads), `conformance.md` (the conformance verdict `/plan-doc` reads) and `closing.md` (the closing verdict that ends the pipeline). The Model stage writes `_outputs/model.md`, and the model itself (a prototype, mockup or simulation) sits beside it or in `_spec/mockups/`. `/plan-design` keeps design artifacts and their `index.md` in `_outputs/design/`.

### 2.2 Naming Conventions

**Plan folders:** `<YYYY-MM-DD>-<slug>` — the UTC date the suite was started, then a short lowercase kebab-case name for the mission (e.g., `2026-12-19-api-modernization`, `2026-12-19-ml-pipeline-v2`). The date keeps suites in start order; the slug says what the suite is for. A suite is a folder of small linked files, never one bulky file: each file holds one concern and links to the others by relative path. A suite started under an older name keeps that name; only new suites take the dated form. `[REPOSITORY_NAME]` (used in document titles/metadata) is the repository directory name in its original casing.

| File Type | Convention | Example |
| ----------- | ----------- | --------- |
| Preamble | `PREAMBLE.md` | Always (root) |
| Master Plan | `MASTER-PLAN.md` | Always (root) |
| Phases dir | `phases/` | Always (root) |
| Phase folders | `phases/NN-kebab-topic/` | `phases/01-archive-and-clean-slate/` |
| Phase definition | `phases/NN-kebab-topic/PHASE.md` | `phases/01-archive-and-clean-slate/PHASE.md` |
| Sub-phase folders | `phases/NN-topic/NNA-kebab-topic/` | `phases/02-data-layer/02A-schema-design/` |
| Phase reports | `phases/NN-kebab-topic/REPORT.md` | `phases/05-integration/REPORT.md` |
| Progress | `PROGRESS.md` | Always (root) |
| Plan Notes | `PLAN-NOTES.md` | Always (root) |
| Completion | `COMPLETION.md` | Root (generated by final phase) |

Phase numbers: zero-padded two digits. Sub-phases: letter suffix, no separator (`02A`, not `02-A`). Sub-phase folders nest inside their parent phase folder. Nesting is capped at one level — if a sub-phase exceeds TM-13 constraints, promote it to a peer phase instead of creating sub-sub-phases. Minimum 2 phases (at least one work phase + one verification phase). Final phase is always verification.

### 2.3 Definitions

**Guider files:** Project configuration and guidance files that inform AI agents about the project — `CLAUDE.md`, `AGENTS.md`, `ARCHITECTURE.md`, and similar project-level documentation files. Treated as living documents updated after every change.

### 2.4 Sub-Phase Execution Semantics

Sub-phases execute **sequentially within their parent phase** in alphabetical order (02A → 02B → 02C) unless the Master Plan's dependency graph explicitly marks them as parallelizable. Each sub-phase:

- Has its own `PHASE.md` and `REPORT.md` inside its nested folder.
- Is independently promptable (prepend `PREAMBLE.md` as with any phase).
- Tracks separately in PROGRESS.md Phase Tracker (e.g., row `02A`, `02B`).
- Produces its own Phase Output Registry entries — downstream phases reference sub-phase outputs by sub-phase number (e.g., "From Phase 02B: `path/to/artifact`").
- Receives a per-sub-phase commit at SHARED+ (per-parent-phase commit at PERSONAL_USE unless sub-phases touch different files).

The parent phase is marked COMPLETE only when **all** its sub-phases are complete. If any sub-phase is BLOCKED, the parent phase is BLOCKED. `/plan-execute` targeting a parent phase number (e.g., `02`) executes all sub-phases in order; targeting a sub-phase number (e.g., `02A`) executes only that sub-phase.
