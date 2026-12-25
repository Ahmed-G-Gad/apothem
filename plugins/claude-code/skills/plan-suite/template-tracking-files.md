# Plan Suite Template — PROGRESS.md and PLAN-NOTES.md File Templates

Part of the plan-suite template. This file holds §3.4 and §3.5; [`master-template.md`](master-template.md) is the entry index and lists every part.

## 3. File Templates (continued)

### 3.4 Template: `PROGRESS.md`

```markdown
# PROGRESS — [PROJECT_NAME]

## Status: [NOT STARTED | IN PROGRESS | PHASE NN COMPLETE | COMPLETE]

## Plan Suite Location
`<project-root>/.apothem/plans/<YYYY-MM-DD>-<slug>/`

---

## Key Counts
- **Total Phases:** [N]
- **Completed:** [X] / [N]
- **In Progress:** [Phase NN — topic]
- **Blocked:** [None | Phase NN — reason]
- **Skipped:** [None | Phase NN — blocked upstream: Phase MM]

## Review
- **Q&A Batches:** [N] | **Decisions Resolved:** [M] | **Outstanding:** [count]
- **Scorecards:** Prose Fidelity: [grade] | Consistency: [grade] | Source: [/plan-generate | /plan-review]

---

## Phase Tracker

| # | Phase | Status | Report | Commit |
|---|-------|--------|--------|--------|
| 01 | [topic] | ✅ Complete 2026-12-20T14:05:00Z | [phases/01-topic/REPORT.md] | `abc1234` |
| 02A | [sub-topic] | 🔄 In Progress | — | — |
| NN | Final Verification | ⏳ Pending | — | — |

> **Status values:** ✅ Complete [UTC finish time], 🔄 In Progress, ⏳ Pending, 🚫 BLOCKED [reason], ⏭️ SKIPPED [blocked upstream: Phase NN]

---

## Phase Output Registry

> **Purpose:** What each completed phase actually produced — verified paths, not just declared outputs. A fresh session validates inputs against this registry before executing a phase.

| Phase | Declared Output | Actual Path | Verified | Notes |
|-------|----------------|-------------|----------|-------|
| 01 | `[path]` | `[actual path]` | ✅ | — |

---

## Files Written / Modified

### [Category]
- [x] `path/to/file.ext` — [description]
- [ ] `path/to/file.ext` — [pending — Phase NN]

---

## Key Decisions Summary
1. **D[N]:** [one-line summary]

---

## Next Steps
1. [ ] [Next phase to execute]
2. [ ] [Blockers to resolve]

---

## Resumption Contract

> **Purpose:** Everything a fresh session needs to bootstrap phase execution — no conversation history required. This is the primary inter-session communication bus.

**Last session:** [YYYY-MM-DD]
**Pipeline stage:** [generating | reviewing | executing | complete]
**Phase in progress:** [NN | none]
**Task in progress:** [NN.X | none]
**Task status:** [not-started | partial | complete]
**Next action:** [precise imperative — e.g., "Execute Phase 05 Task 05.3: implement rate limiting middleware"]
**Blockers:** [none | itemized list with resolution paths]
**Watch items:** [itemized — integration concerns, fragile areas, known risks]
**Latest commit:** `[hash]` — [message]

### Active Decisions
[D-numbers and one-line summaries relevant to current/next phase — extracted from PLAN-NOTES.md so the next session doesn't need to parse the full file]

### Convention Anchors
[Key naming, formatting, and architectural conventions active for this project — full snapshot so a fresh session adopts them without re-deriving from preamble]

### Critical Files for Next Phase
[Ordered list of exact file paths the next session MUST read to execute the next phase — this IS the blind bootstrap manifest]
```

---

### 3.5 Template: `PLAN-NOTES.md`

```markdown
# PLAN-NOTES — [PROJECT_NAME]

## Task
[1–2 sentence description.]

## Plan Suite Location
`<project-root>/.apothem/plans/<YYYY-MM-DD>-<slug>/`

---

## Already Resolved Decisions — DO NOT RE-ASK

| # | Decision Summary |
|---|-----------------|
| D1 | [summary] |

---

## Gap Analysis

### [Theme] Gaps
- [Gap description]

---

## Q&A Batches

### Batch 1 — [Theme]
**Date:** [YYYY-MM-DD]

**Q1.1:** [Question]
- **Recommended:** [rationale]
- **Answer:** [user's answer]
- **Decision:** [resolution]
- **Affected Phases:** [NN, MM]

---

## Phase Files to Update

| Phase File | Update Needed | Driving Decision | Priority | Status |
|-----------|----------------|-----------------|----------|--------|
| `phases/01-.../PHASE.md` | Update task 01.3 | D5 | Important | Done |

---

## Recovery Log

| Date | Error Class | Signal | Action | Outcome |
|------|------------|--------|--------|---------|
| [YYYY-MM-DD] | [model-native/connection/context-rot/context-pressure/tool-failure/plan-conformity] | [signal] | [action] | [result] |

---

## User Preferences

**Communication style:** [concise/detailed/visual — recorded during Discovery]

---

## Review Scorecards

> Populated by `/plan-review`. Referenced by `/plan-execute` Step 2 Review Gate.

| Scorecard | Grade | Date | Notes |
|-----------|-------|------|-------|
| Prose Fidelity | [pending /plan-review] | — | — |
| Internal Consistency | [pending /plan-review] | — | — |

---

## Generation Scorecards

> Populated by `/plan-generate` Step 7. Provides audit trail if `/plan-review` is skipped.

| Scorecard | Grade | Date | Notes |
|-----------|-------|------|-------|
| Prose Fidelity | [pending /plan-generate] | — | — |
| Internal Consistency | [pending /plan-generate] | — | — |

---

## How to Resume
1. Read `PROGRESS.md` for current state.
2. Read this file's resolved decisions — do NOT re-ask.
3. Check "Phase Files to Update" for pending revisions.
```
