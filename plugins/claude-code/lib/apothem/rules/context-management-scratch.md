---
name: "context-management-scratch"
description: "Path-filtered companion rule carrying the plan-workflow directory convention (`_spec/` specification files, `_inputs/` source material and working state, `_outputs/` generated output) declared at the parent `context-management.md` rule's §2.6 anchor; demand-loaded on plan-workflow entry."
pathFilter: "**/.apothem/plans/**/*.md, **/.plans/**/*.md, **/_inputs/**/*.md, **/_outputs/**/*.md, **/_spec/**/*.md"
alwaysApply: false
---

# Rule: Plan-Workflow Scratch Convention (Companion Sub-Rule)

## Purpose

Specify the file-naming, directory-placement, and lifecycle convention for the plan-workflow scratch, authored-specification, and durable-output artifacts that the parent rule's `rules/context-management.md` §2.6 anchor declares. This companion is path-filtered: it loads when the assistant edits any of the per-suite plan artifacts (any file under `<project-root>/.apothem/plans/**`, `_inputs/**`, `_outputs/**`, or `_spec/**`), keeping the parent rule's always-on payload lean while preserving full convention fidelity at the demand-load surface. The parent rule remains the single home for context-health monitoring, externalization, compaction, blind execution, and budget discipline; this companion carries the §2.6 plan-workflow directory convention. Stage outputs — the one file each stage writes for the next — follow `rules/stage-files.md`; scratch files hold only working notes that are not a stage output.

## Obligations

### 1. Scratch File Conventions

Working scratch lives in each plan suite's own `<project-root>/.apothem/plans/{suite}/_inputs/` directory and nowhere else. The sibling `{suite}/_spec/` holds the suite's specification; it is not a second scratch home. Scratch is working storage for context that does not fit PROGRESS.md or PLAN-NOTES.md.

**Naming.** The enclosing path already names the suite, so no filename repeats it. A file the user supplies keeps its own name and type. A file a workflow writes uses one of three patterns:

- **Stage file**, named by the command that writes it: `concept-brief.md`, `discipline-profile.md`, `design.md`, `handoff-manifest.yml`, `extract-chunk-*.md`, and the research and audit files such as `source-ledger.md` or `security-audit-findings.md`.
- **Canonical purpose** `{purpose}.md`, from the closed vocabulary `{forge, notes, triage, draft, decisions, prose, requirements}`. The vocabulary belongs to `_inputs/` alone and grows only by rule revision.
- **Free-form** `{kebab-case-topic}.md` for working notes on one topic.

**Helper scripts.** A script written to carry out a phase stays in the folder of the phase that uses it, `phases/NN-topic/`, beside the PHASE.md that names it. One that produces a file in `_outputs/` is named in that file. A script the project keeps using moves into the project's own scripts folder.

**Lifecycle.** A scratch file is written at need, read while the work runs, and ends in exactly one of four ways:

1. **Promoted** from `{suite}/_inputs/forge.md` to `{suite}/_spec/` once the content reaches specification quality (§2).
2. **Distilled** into memory per `rules/auto-memory.md` when it holds knowledge worth keeping across sessions.
3. **Captured** in PLAN-NOTES.md when it is a decision the plan needs on record.
4. **Deleted** at closure when none of the above applies.

Stage files and user-supplied material stay with the suite. Any other scratch file kept past its session states the reason inside the file. Example: `review-findings.md` holds review triage until its findings move to memory or PLAN-NOTES.md.

### 2. Plan-Workflow Directories (`_spec/`, `_inputs/`, and `_outputs/`, per suite)

Each plan suite holds three kinds of file, one directory each, beside `phases/`. What a file is decides where it goes: the specification, input and working state, or generated output. Every directory is **suite-local**; none exists outside a suite folder. A suite can be committed so that another session resumes from it; anything private goes in a `private/` folder, which git ignores (`rules/canonical-layout.md` §8). `skills/plan-suite/template-protocol.md` §2.1 draws the whole suite.

**`_spec/` — the specification.**

- **Role:** the requirements the suite is built and checked against, as small linked files. Downstream phases trace requirements back to it.
- **Holds:** `spec.md`, the entry: the requirements, the acceptance criteria, and a table naming every other file. Beside it: `mission.md` (the user's mission, verbatim); the five appendix files `consideration-log.md`, `potency-map.md`, `preservation-audit.md`, `expertise-gap-log.md` and `question-resolution-audit.md`; any topic file a section outgrows `spec.md` into (`interfaces.md`, `data-model.md`); and the optional folders `mockups/` (the chosen interactive mockups), `diagrams/`, `supporting/` and `citations/`. A research suite keeps `mission.md` and `research-spec.md` and has no `spec.md`.
- **Filename pattern:** kebab-case Markdown at the root. Every file is named in the entry file; `conformity/plan_suite_structure_grep.py` reports one that is not.
- **Written by:** `/plan-spec`, `/research-spec`, `/plan-amend`, and people. **Read by:** `/plan-generate` and every later stage.
- **Kept:** until the suite is retired; deleting the suite folder deletes the spec.

**`_inputs/` — input and working state.**

- **Role:** the source material the work starts from, the files the stages write for each other, and scratch.
- **Holds:** any file type the user supplies (notes, documents, data, images, exports, recordings), kept as it is; the stage files and scratch of §1. The canonical purposes mean:
  - `forge` — the specification being drafted, before promotion to `_spec/`.
  - `notes` — working notes from a phase or an investigation.
  - `triage` — a survey of problems across topics in this suite.
  - `draft` — draft work products, not draft prose.
  - `decisions` — decisions in flight, before PLAN-NOTES.md.
  - `prose` — short free-form prose captured before the forge draft.
  - `requirements` — the list of requirements the user gave, beside `forge.md`.
- **`handoff-manifest.yml`** holds one block per stage: what it read, what it wrote, its verdict. A later stage reads the blocks before its own.
- **Written and read by:** any planning or research stage of the suite, its subagents, and people.
- **Standing:** a requirement never traces to a scratch file; its content first moves to `_spec/`, PLAN-NOTES.md or memory.

**`_outputs/` — generated output.**

- **Role:** what the workflow produced for people to read or use, and the evidence of its checks, when too detailed for PROGRESS.md or PLAN-NOTES.md.
- **Holds:** any file type. `/plan-verify` writes `verify/findings.md`, `verify/readiness.md`, `verify/conformance.md` and `verify/closing.md`; the Model stage writes `model.md`; `/plan-design` writes `design/`, the design artifacts with their `index.md`; `/plan-execute` mirrors each phase report at `{phase-slug}/REPORT.md`; `/plan-audit` writes `audit-report-{YYYY-MM-DD}.md`; the research commands write files such as `analysis.md`, `experiment-log.md` and `review-report.md`.
- **Filename pattern:** `{purpose}-{YYYY-MM-DD}` with a purpose from `{report, audit, rollup, metrics, export}`, or a kebab-case topic name, with the extension its type needs. A topic file names its producer in its frontmatter, its header or the producing report's Outputs emitted section.
- **Read by:** people, `/plan-status`, later phases, and review and audit runs.
- **Standing:** evidence, never a source of requirements. A newer output replaces a stale one by name and index entry; only a file its command defines as a single path is overwritten.

**Lifecycle — forge to spec (always inside one suite):**

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-12-22 %%
%% provenance: rules/context-management-scratch.md §1 (scratch file conventions) %%
%% cross-reference: rules/context-management.md §2.6 (parent rule anchor) %%
flowchart LR
    SESS["Session start<br/>(suite folder established first)"]
    SESS --> FORGE_W["{suite}/_inputs/forge.md<br/>(prose elicitation begins here)"]
    FORGE_W --> ITER["Iterative authoring<br/>(/plan-spec refinement passes)"]
    ITER --> FORGE_R["{suite}/_inputs/forge.md<br/>(reaches specification quality)"]
    FORGE_R --> PROM["Promotion<br/>(content split by concern, forge retired)"]
    PROM --> SPEC["{suite}/_spec/spec.md<br/>(entry: requirements, acceptance criteria, file table)"]
    PROM --> PARTS["{suite}/_spec/<br/>(mission.md · appendix files · topic files · mockups/)"]
    SPEC --> GEN["/plan-generate"]
    SPEC -.names.-> PARTS
```

No simultaneous authoritative copies — the forge file is **deleted** (or emptied) once the spec is promoted. Promotion turns working state into the specification the suite is held to, always inside one suite.

**Pre-suite bootstrap:** `/plan-spec` MUST establish the enclosing suite folder (`<project-root>/.apothem/plans/{suite}/`) as its first action, before any forge write. Two sub-cases:

- **Suite name known up front:** create `{suite}/_inputs/forge.md` directly.
- **Suite name derived during elicitation:** collect a provisional kebab-case suite name at `/plan-spec` Step 1 (before any forge content is written). Refinement is permitted — renaming the suite folder is a single `mv`. No state ever exists outside a suite folder; there is no root-level bootstrap location.

If a `/plan-spec` session is abandoned before promotion, the orphan suite folder (containing only `_inputs/forge.md`) is subject to the session-end retirement policy: either deleted, or marked with a longevity reason in a placeholder PLAN-NOTES.md.

**Invariants:**

- **Suite-locality:** Every `_spec/`, `_inputs/`, and `_outputs/` directory MUST be a direct child of a plan-suite folder (`<project-root>/.apothem/plans/{suite}/`). Root-level instances at `<project-root>/.apothem/plans/_spec/`, `<project-root>/.apothem/plans/_inputs/`, or `<project-root>/.apothem/plans/_outputs/`, or instances nested anywhere other than directly under a suite folder, are convention violations requiring migration.
- **Separate vocabularies:** `spec.md` and the folders `{mockups, supporting, diagrams, citations}` belong to `_spec/`; `{forge, notes, triage, draft, decisions, prose, requirements}` belong to `_inputs/`. A `spec.md` in `_inputs/` or a `forge.md` in `_spec/` is a convention violation.
- **Directional promotion:** Files graduate `{suite}/_inputs/ → {suite}/_spec/` within the same suite; never the reverse, never cross-suite. A spec that needs further elicitation is amended in place in `_spec/`, not demoted back to `_inputs/`.
- **Authoritative-input asymmetry:** `/plan-generate` takes the specification only from `{suite}/_spec/`: `spec.md` and the files it names. It never treats an `_inputs/` file as a requirement, and never reads another suite's `_spec/`.
- **Output non-authority:** `_outputs/` files are evidence and durable emissions, not requirement sources. Downstream work may consume them as verified-output evidence, but requirement traceability still resolves to `_spec/`, MASTER-PLAN.md, PHASE.md, and user-approved decisions.
- **Single home per artifact class per suite:** For a given suite, exactly one `_spec/` folder, one `_inputs/` folder, and one `_outputs/` folder exist, all direct children of the suite folder. No other directory within the suite (e.g., `{suite}/phases/`, `{suite}/scratch/`) may host artifacts of these classes.
- **Atomic retirement:** Deleting a plan suite is a single `rm -rf {suite}/` — removes specification, scratch, phases, and plan infrastructure atomically. No cross-directory cleanup is required. Cross-suite references to a retired suite's spec or scratch are the responsibility of the referring artifact and MUST be rewritten before retirement.

## Enforcement

Path-filtered (the five glob patterns in this rule's `pathFilter` field — `**/.apothem/plans/**/*.md`, `**/.plans/**/*.md`, `**/_inputs/**/*.md`, `**/_outputs/**/*.md`, `**/_spec/**/*.md`), always-on at every seriousness level when in scope. Demand-loaded companion to `rules/context-management.md` §2.6. The parent rule carries the proactive externalization protocol (its sub-clauses are in `rules/context-management-protocol.md` §1), the compaction discipline, the long-conversation resilience protocol, the graceful-degradation policy, the blind-execution protocol, and the context-budget discipline; this companion carries the §2.6 plan-workflow directory convention.

## Bindings

- **Drives →** ● Every plan-workflow scratch file placement (the closed-purpose vocabulary `{forge, notes, triage, draft, decisions, prose, requirements}` for `_inputs/`; the `spec.md` entry and the files it names for `_spec/`; the generated-output purposes `{report, audit, rollup, metrics, export}` for `_outputs/`). ● The forge→spec promotion lifecycle (§2 — `{suite}/_inputs/forge.md` → `{suite}/_spec/`). ● The home of helper scripts (§1). ● The suite-locality invariant (every `_inputs/`, `_outputs/`, and `_spec/` is a direct child of a plan-suite folder). ◐ The PreToolUse Write/Edit hooks' real-time path-shape enforcement.
- **Satisfies →** ● CM-12 / CM-24 (rule-delegated mandates; this companion is the path-filtered subset). ● `rules/context-management.md` §2.6 anchor (the parent rule's pointer to this companion's full specification).
- **Established by ↑** ● `rules/context-management.md` §2.6 (parent-rule anchor). ● CM-12 + CM-24 inline definitions. ● the artifact directories (.apothem/plans/ + legacy .plans/ directory class).
- **Gated by ←** ● The path-filter (`**/.apothem/plans/**/*.md`, `**/.plans/**/*.md`, `**/_inputs/**/*.md`, `**/_outputs/**/*.md`, `**/_spec/**/*.md`) — this rule demand-loads only on plan-workflow artifact touches. ● `rules/context-management.md` always-on baseline (parent rule's §2.6 anchor must be live for the companion to demand-load coherently).
- **Cross-bound with ↔** ↔ `rules/context-management.md` (parent rule; §2.6 anchor binds this companion). ↔ `rules/context-management-protocol.md` (sibling companion carrying the Context Budget Discipline bodies at its §8 — §8.1 budget awareness, §8.2 demand loading, §8.3 pressure signals, §8.4 per-task effort calibration / CM-12d). ↔ `commands/plan-spec.md` (Forge command's first action establishes the suite folder; §2 forge→spec promotion is operationalized at `/plan-spec` Step 1). ↔ `commands/plan-generate.md` (takes `{suite}/_spec/` as authoritative input per the §2 authoritative-input-asymmetry invariant). ↔ `commands/plan-audit.md` + `commands/plan-execute.md` (write durable generated emissions under `{suite}/_outputs/`). ↔ `hooks/messages/pretooluse-write.md` + `hooks/messages/pretooluse-edit.md` (the hook contexts that enforce the path-shape invariants in real time). ↔ `rules/stage-files.md` (stage outputs are stage files; scratch holds working notes only). ↔ `skills/plan-suite/template-protocol.md` §2.1 (the full suite tree). ↔ `conformity/plan_suite_structure_grep.py` (the check).
