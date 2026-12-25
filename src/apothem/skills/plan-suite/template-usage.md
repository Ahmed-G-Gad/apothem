# Plan Suite Template — Skills Registry, Usage and Appendices

Part of the plan-suite template. This file holds §7 to §10; [`master-template.md`](master-template.md) is the entry index and lists every part.

## 7. Agent Skills Registry

| Skill | Command | Steps | Codebase Commits |
| ------- | --------- | ------- | ------------------ |
| Plan Generate | `/plan-generate` | 9: Dry-Run → Ingest → Discovery → Folder → Infrastructure → Phases → Sweep → Skills → Present | None |
| Plan Review | `/plan-review` | 12: Load → Prose Audit → Consistency Audit → Gaps → Risk → Synthesis → Q&A → Propose → STOP → Apply → Verify → Skills+Handoff | None |
| Plan Verify | `/plan-verify` | Readiness (before execute), conformance (after each phase) or closing (after `/plan-doc`, the final gate): Resolve → Check → Findings → Agree → Apply → Re-check → Verdict (`readiness.md`, `conformance.md` or `closing.md` under `_outputs/verify/`) | None |
| Plan Execute | `/plan-execute` | 10: Load → Conformity → Tasks → Quality → Maintenance → Verify → Report → PhaseExit → Skills → Transition (conformance check before the next phase) | Per-task |
| Plan Doc | `/plan-doc` | 7: Inventory → Map → Check Facts → Plan Change → Write → Revise Dependents → Verify | None (docs edits are committed with the code change they describe) |
| Plan Status | `/plan-status` | 7: Load → Report → Breakdown → Visualization → Blockers → Recommendations → Consistency (--verbose) | None (read-only) |
| Plan Spec | `/plan-spec` | Concept brief (interview → approaches → test the idea → choose), then 6: Extraction → Consideration → Potency Mapping → Preservation Check → Expertise → Question Sweep (gates G0–G5) | None |
| Plan Design | `/plan-design` | 6, for suites whose work has parts that must fit together: Ingest → Decompose → Interfaces → Bindings → Emit (with design artifacts where a question needs one) → Validate | None |
| Plan Audit | `/plan-audit` | 8: Resolve → Assess Stage → Complete Suite → Audit → Remediate → Loop (capped) → Route Maintenance → Persist | None |
| Plan Amend | `/plan-amend` | 7: Resolve → Load → Preserve Decisions → Amend → Re-derive → Ask → Persist; `feedback` mode sorts comments on any stage first | None |

> **Creative Architecture (TM-22/CM-21)** applies across all skills per seriousness scaling. Thinking steps, language standards, and originality threshold are quality gates, not decorative layers.
>
> **Always-on mandate: TM-25/CM-24 (`rules/context-management.md`). Path-filtered: TM-23/CM-22, TM-24/CM-23, TM-26–TM-28/CM-25–CM-27, CM-28.** See `rules/` for full specifications and `rules/apothem-rule-index.md` for the always-on set. These rules apply across all skills and ad-hoc interactions (always-on rules are loaded into every context; path-filtered rules activate on matching file paths or when a step cites them).

---

## 8. Usage Instructions

### 8.1 Quick Start

1. **Prepare prose** — write requirements in markdown, drop source material of any type into `_inputs/`, or provide them interactively.
2. **Invoke** — use `/plan`, or `/plan-spec` (which opens with the concept brief: interview, approaches, a test of the idea, and mockups for user-facing work) and then `/plan-generate`.
3. **Discovery** — answer structured inquiry batches thoroughly.
4. **Review** — check generated plan suite, especially Preamble and Master Plan.
5. **Iterate** — `/plan-review` to refine (and `/plan-design` for an architecture-bearing suite).
6. **Check readiness** — `/plan-verify --mode readiness`; continue once `_outputs/verify/readiness.md` reads `READY`.
7. **Execute** — `/plan-execute` for individual phases, or a full-suite run that checks each finished phase against the spec before the next.
8. **Check conformance** — `/plan-verify --mode conformance` after the last phase; continue once `_outputs/verify/conformance.md` reads `CONFORMS`.
9. **Document** — `/plan-doc` to bring the project documentation in line with what was built.
10. **Close** — `/plan-verify --mode closing`, the final gate; the plan is done once `_outputs/verify/closing.md` reads `CONFORMS`.
11. **Monitor** — `/plan-status` at any time.

### 8.2 Recovering from Context Rot

Start a new session. The Blind Bootstrap Protocol (CM-24 §6) ensures zero-loss recovery:

1. **Read PROGRESS.md Resumption Contract** — contains exact pickup point, convention anchors, active decisions, and critical files manifest.
2. **Read critical files in listed order** — the manifest tells you exactly what to load.
3. **Validate Phase Output Registry** — confirm prerequisite outputs exist.
4. **Continue from next action** — the Resumption Contract specifies the precise imperative.

No prior conversation history is needed. If the Resumption Contract is incomplete, read PREAMBLE.md + PLAN-NOTES.md § Resolved Decisions + target phase file as fallback.

### 8.3 Manual Phase Prompting

Copy `PREAMBLE.md` contents, append target phase file (`phases/NN-topic/PHASE.md`), submit as single prompt. After completion, update PROGRESS.md and write report to phase folder (`phases/NN-topic/REPORT.md`).

### 8.4 Parallelizing Phases

Launch one agent per parallelizable phase (each with Preamble + phase file from `phases/NN-topic/PHASE.md`). Monitor, integrate, resolve conflicts, update PROGRESS.md.

---

## 9. Appendix: Plan Suite Completeness Checklist

**A. Infrastructure:**

- [ ] All mandatory files exist (Preamble, Master Plan, PROGRESS, PLAN-NOTES, `phases/` directory with phase folders)
- [ ] Phase folders follow canonical structure (`phases/NN-topic/PHASE.md` + optional `REPORT.md`)
- [ ] Sequential numbering, NNA sub-phase folder convention (nested inside parent)
- [ ] Session protocols included

**B. Prose Fidelity:**

- [ ] Forward traceability: every requirement → phase task
- [ ] Reverse traceability: every task → prose basis or justification
- [ ] Thresholds preserved verbatim, examples expanded, negatives captured
- [ ] Emphasis proportionally matches prose
- [ ] Prose Fidelity Scorecard produced (at SHARED+)

**C. Internal Consistency:**

- [ ] Decisions consistent across all files
- [ ] Dependencies acyclic, all inputs are explicit outputs
- [ ] Naming uniform, interface contracts match
- [ ] Preamble mandates honored (not just declared)
- [ ] Phase Index matches `phases/` directory contents
- [ ] Phases read coherently in execution order
- [ ] Plan-internal isolation readiness verified — task descriptions, acceptance criteria, and scope statements use domain language that won't leak plan references during execution (CM-7)
- [ ] Internal Consistency Scorecard produced (at SHARED+)

**D. Quality:**

- [ ] No phase exceeds hard constraints (TM-13)
- [ ] Parallelization opportunities identified
- [ ] Final phase is E2E verification
- [ ] Each phase independently-promptable
- [ ] Phase 1 delivers first tangible result early
- [ ] Discipline profile recorded at `_inputs/discipline-profile.md` (see `discipline-profile.md`)

**E. Revision Integrity (after `/plan-review`):**

- [ ] Post-revision scores ≥ pre-revision
- [ ] Revision Impact Maps produced
- [ ] No new inconsistencies introduced
- [ ] Plan version bumped per Step 10.2 classification (MAJOR / MINOR / PATCH)
- [ ] Revision History row appended with correct classification

---

## 10. Appendix: Definition of Done

> **Relationship to Preamble Section 8:** The Per-Phase Completion Checklist (Preamble Section 8) IS the Definition of Done applied at the phase level. Preamble Section 8 is the actionable checklist; this section provides the summary principle.

A deliverable is **done** when ALL items in the Per-Phase Completion Checklist (Section 8) are satisfied. The overriding standard: **the reviewer named in the suite's discipline profile, a senior practitioner of the task's field, would approve this work.**
