# Plan Suite Template — MASTER-PLAN.md and Phase File Templates

Part of the plan-suite template. This file holds §3.2 and §3.3; [`master-template.md`](master-template.md) is the entry index and lists every part.

## 3. File Templates (continued)

### 3.2 Template: `MASTER-PLAN.md`

> **Purpose:** Central index and decision registry for the plan suite.

```markdown
# [REPOSITORY_NAME]: [PROJECT_NAME] — Master Plan

> **Phases:** [N] | **Version:** v[N.M.P] | **Decisions:** [M] | **Mode:** [NEW | OVERHAUL]
> **Domain:** [DOMAIN] | **Seriousness:** [LEVEL]

**Versioning:** Semantic — `MAJOR.MINOR.PATCH`. STRUCTURAL revisions (add/remove phases, change dependency graph, alter architectural decisions) bump MAJOR. REFINEMENT revisions (modify task scope, update acceptance criteria, fix internal inconsistencies) bump MINOR. PATCH revisions (typo fixes, formatting, doc-only edits without behavior change) bump PATCH.

### Revision History

> One row per generation or applied revision wave. Initial generation seeds at `v0.1.0`. Subsequent rows appended by `/plan-review`.

| Version | Date | Classification | What Changed |
|---------|------|----------------|--------------|
| v0.1.0 | [YYYY-MM-DD] | INITIAL | Initial plan generation |

---

## 1. Resolved Decisions

| # | Topic | Decision | Rationale | Recorded At |
|---|-------|----------|-----------|-------------|
| D1 | [topic] | [decision] | [why] | v0.1.0 |

---

## 2. Phase Index

| # | File | Scope | Depends On | Parallelizable With |
|---|------|-------|------------|---------------------|
| 01 | `phases/01-kebab-topic/PHASE.md` | [scope] | — | — |
| 02A | `phases/02-topic/02A-subtopic/PHASE.md` | [scope] | 01 | 02B |
| 02B | `phases/02-topic/02B-subtopic/PHASE.md` | [scope] | 01 | 02A |
| NN | `phases/NN-final-verification/PHASE.md` | E2E verification | ALL prior | — |

---

## 3. Dependency Graph

    [Phase 01] → [Phase 02: 02A → 02B] → [Phase 03] → ... → [Phase NN: Final Verification]

> Sub-phases shown inline within parent. Use `→` for sequential, `∥` for parallelizable (e.g., `02A ∥ 02B`).

**Parallelization Opportunities:** [List with rationale.]

---

## 3A. Week-by-Week Execution Roadmap

> At SHARED+ seriousness: required. Include first-result milestone and 30/60/90-day checkpoints for ambitious projects.

| Week | Phase(s) | Key Metric | Deliverable |
|------|----------|-----------|-------------|
| Week 1 | Phase 01, 02 | [metric] | [output] |

---

## 4. [OVERHAUL mode] Features to Preserve

| Feature | Location | Preserve? | Notes |
|---------|----------|-----------|-------|
| [feature] | [file/module] | YES | [caveats] |

---

## 5. Future Extensions

1. [Deferred — out of current scope]

---

## 6. How to Use This Plan

1. **Always prepend** `PREAMBLE.md` before prompting any phase file.
2. **Execute phases in order** per Phase Index and Dependency Graph.
3. **After each phase:** update `PROGRESS.md`, write report to phase folder (`phases/NN-topic/REPORT.md`).
4. **If context rots:** apply Session End Protocol, start new session, re-read Preamble + PROGRESS.md.
5. **If ambiguity:** settle it from the evidence; ask when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. Record the decision in `PLAN-NOTES.md`.
6. **Final phase** is always E2E verification. Never skip it.
```

---

### 3.3 Template: Phase Files (`phases/NN-kebab-topic/PHASE.md`)

> **Purpose:** Each phase file is a standalone, independently-promptable unit of work, located inside its own phase folder.

```markdown
---
name: phase-NN-kebab-topic
phase: NN
depends-on: [XX, YY]
# effort:  # Optional, end-user-supplied per phase — absent until you set it; omit to leave effort to your in-conversation choice. Values are those of the harness's own effort scale (`rules/context-management-protocol.md` §8.4). Heavyweight phases (architectural rework, multi-file refactors, security-critical work) suit its upper tiers; trivial phases its lowest.
---

# Phase NN — Descriptive Phase Title

> **Prepend `PREAMBLE.md` before this prompt.**
> **Phase folder:** `phases/NN-kebab-topic/`

---

## Prerequisites

- [ ] Phase [XX] completed and verified
- [ ] [Required artifacts/states]
- [ ] `PROGRESS.md` confirms prerequisites complete
- [ ] `PLAN-NOTES.md` reviewed for decisions D[N], D[M]

---

## Scope

**What this phase does:** [2–4 sentences. IN scope and OUT of scope.]

**Success looks like:** [Vivid, measurable outcome.]

**Boundaries:**
- IN scope: [list]
- OUT of scope: [deferred to Phase XX / Future Extensions]

---

## Tasks

> Write each acceptance criterion as one testable statement. Either form is valid; pick the one that reads most plainly for the behavior. **Given-When-Then** suits a scenario with set-up. **EARS** suits a standing requirement: `When <trigger>, the system shall <response>` for event-driven behavior; `While <state>, the system shall <response>` for state-driven behavior; `If <unwanted condition>, the system shall <response>` for failure handling. Rewrite any criterion that names no observable result.

### NN.1 — [Task Title]
[Detailed description: files to create/modify, logic, patterns, edge cases, acceptance criteria.]

### NN.2 — [Task Title]
[...]

---

## Inputs
- From Phase [XX]: `path/to/artifact` — [description] (see `phases/XX-topic/PHASE.md` Outputs)

## Outputs
- `path/to/file.ext` — [description] (each output is a **complete, working deliverable**)
- Consumed by: Phase [YY] (see `phases/YY-topic/PHASE.md` Inputs)

---

## Verification

> Complete Per-Phase Completion Checklist (Preamble Section 8) FIRST, then phase-specific items:

- [ ] **[PREAMBLE BASELINE]** Per-Phase Checklist satisfied
- [ ] [Specific testable assertion]
- [ ] [Specific testable assertion]

List the inputs and conditions the spec implies that no check covers, most likely first, and add a check for each to the task that owns it. An empty list means they were looked for and none was found.

---

## Agent Offloading Hints

| Task | Agent Type | Return Contract |
|------|-----------|-----------------|
| [subtask] | Explore agent | Findings list with paths |
| [subtask] | general-purpose | Pass/fail summary |
```
