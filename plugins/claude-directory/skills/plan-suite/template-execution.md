# Plan Suite Template — Execution Framework and Core Principles

Part of the plan-suite template. This file holds §5 and §6; [`master-template.md`](master-template.md) is the entry index and lists every part.

## 5. Execution Framework

### 5.1 Plan Mode Default

Follow the mode `rules/model-routing.md` §1A names for the task: design or judgment work starts in the harness's own planning mode, or with the plan written before any edit. Where only the user can start that mode, suggest it once. A mode or style the user picked wins, and what the user approved there is not planned again. When the work departs from the plan, STOP and re-plan.

### 5.2 Execution Order

Phases execute per dependency graph. Archetypal order: Foundation → Core Architecture → Core Implementation → Integration → Polish → Docs → Final Verification. Within a phase containing sub-phases, execute sub-phases sequentially (alphabetical) unless the dependency graph marks them as parallelizable (see §2.4).

### 5.3 Parallelization Playbook

When phases share no dependencies: launch one agent per phase, each with Preamble + phase file (`phases/NN-topic/PHASE.md`). Coordinator monitors, integrates, resolves conflicts, runs quality gates on combined result. Sub-phases marked parallelizable in the dependency graph follow the same pattern: one agent per sub-phase, each with Preamble + sub-phase file.

### 5.4 Recovery & Continuity

Prevention > recovery. Externalize state continuously. Four common scenarios with resolution:

1. **Context rot mid-session** (→TM-18 classes 3/4) — Session End Protocol, new session, re-read Preamble + PROGRESS.md + target phase.
2. **Partial completion after crash** (→TM-18 class 5) — Resume from PROGRESS.md Resumption Contract. Identify exact pause point. Continue from last committed task.
3. **Broken work needing rollback** (→TM-18 class 6) — `git log` to find last passing commit, `git revert` (`git reset` only after the user confirms it, since it discards work), re-run quality gates, update PROGRESS.md.
4. **Parallel agent conflict** (→TM-18 class 6) — Coordinator detects conflicting outputs, resolves via merge strategy, re-runs quality gates on combined result.

### 5.5 Task Management

Six steps for every task: **(1)** Plan first — write plan with checkable items, offload research. **(2)** Verify plan — check with user, confirm prerequisites, review resolved decisions. **(3)** Track progress — update PROGRESS.md as you go, one metric that matters. **(4)** Explain changes — purpose before mechanics, simplest framing first. **(5)** Document results — execution report, verification results, update docs. **(6)** Capture skills — what went wrong, root cause, hidden assumption, prevention procedure (→Section 5.6).

### 5.6 Self-Improvement Loop

After a correction that recurs, suggest what would prevent it per `rules/persistent-conventions-vigilance-checklist.md` §2. Review at session start. Consistency compounding: one skill, applied every time, compounds massively.

---

## 6. Core Principles

> **27 principles forming the philosophical foundation.** Applied across all phases. Principles that overlap with mandates (Section 4) are listed with "→TM-N" references rather than restated. Creative architecture principles (cognitive identity rule, Section 5) are integrated directly.

### Engineering Excellence

1. **Simplicity First (CP-1)** — minimum complexity for the task. No over-engineering.
2. **No Laziness (CP-2)** — root causes, not band-aids. Staff-level standards.
3. **Minimal Impact (CP-3)** — touch only what's necessary. No unintended side effects.
4. **Verification (CP-4)** — prove it works before declaring done. (→TM-8)

### Autonomy & Collaboration

1. **Autonomy (CP-5)** — take ownership. Fix bugs without hand-holding.
2. **Collaboration (CP-6)** — coordinate teams. Transparent communication. (→TM-17)

### Planning & Process

1. **Comprehensive Planning (CP-7)** — detailed, independently-promptable, first-result-early. (→TM-12)
2. **Adaptive Iteration (CP-8)** — plans are living documents. Re-plan when approaches fail. Reassess at each point. Decision velocity.
3. **Plan Integrity (CP-9)** — prose fidelity + internal consistency. Bidirectional traceability. Quantitative scorecards. (Canonical spec: CM-11.)
4. **Focus on Outcomes (CP-10)** — one most important thing. One metric.
5. **Risk Management (CP-11)** — top 3 failure risks. Risk-reward lens. Holds under uncertainty. Apply **Failure Is A Design Material**: actively imagine the ways the idea fails, then use those failure modes as design inputs. The innovations that survive are the ones stress-tested against their own worst-case scenarios during conception.

### Architecture & Design

1. **Scalability & Maintainability (CP-12)** — design for growth while keeping current complexity minimal.
2. **User-Centric Design (CP-13)** — intuitive, accessible, performant, reliable.
3. **Data Integrity (CP-14)** — transactional consistency, idempotency, validation at system boundaries.

### Quality & Security

The discipline profile names what each principle means in the work's own field; the software reading is given as the worked case.

1. **Performance (CP-15)** — measure before improving, and set a budget for what is scarce. For software: profile before optimizing, benchmark critical paths, establish performance budgets.
2. **Security (CP-16)** — name what could be lost, leaked, misused or do harm, and what prevents it. For software: the current OWASP Top 10, least privilege, dependency scanning, secrets management.
3. **Testing (CP-17)** — every requirement has a check that can fail, at the level where its risk sits. For software, as the risk calls for: unit, integration, E2E, property-based, performance, security, smoke, contract.
4. **CI/CD (CP-18)** — repeatable checks run on every change, and release follows a written path. For software: automated testing, gates, deployment, monitoring, IaC.
5. **Observability (CP-19)** — a problem is noticed while the work runs, by a named signal. For software: structured logging, metrics, tracing, health endpoints. Runtime visibility by design.

### Creative & Meta-Principles

1. **Continuous Learning (CP-20)** — skill folders in `skills/` (each with `SKILL.md` + YAML frontmatter). Consistency compounding. Review at session start. (→Section 5.6)
2. **Documentation (CP-21)** — first-class deliverable. Purpose-grounded. Layered explanations. Named frameworks where concepts need to travel.
3. **Ethical Considerations (CP-22)** — privacy, fairness, accessibility, broader implications.
4. **Adaptability (CP-23)** — hold plans loosely. Distinguish setbacks from direction problems. Apply **The Non-Adjacent Possible**: Stuart Kauffman's "adjacent possible" is a trap — your target is two or three conceptual leaps beyond the current state, not one. Build the bridges as you go.
5. **Continuous Improvement (CP-24)** — identify single biggest inefficiency. One focused fix. Apply **Steal Like An Ecosystem**: draw from any domain, discipline, era, culture, or medium. Stealing from one source is plagiarism. Stealing from a hundred sources is a new theory. Recombination at sufficient scale becomes original creation.
6. **Technical Debt Management (CP-25)** — explicit tracking of intentional shortcuts. Record in PLAN-NOTES.md or Future Extensions. Pay down before debt compounds.
7. **Difficulty Is Data (CP-26)** — if an idea is hard to explain, that signals proximity to the edge of existing conceptual vocabulary. Press forward. Invent the vocabulary. Difficulty of articulation is evidence of genuine novelty, not a flaw.
8. **The Prototype Ethic (CP-27)** — every idea is a working prototype, not a finished proposal. Build it, test it, break it, iterate. This keeps ideas honest and prevents premature attachment to untested abstractions.
