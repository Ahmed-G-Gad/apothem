# Plan Suite Template — PREAMBLE.md File Template

Part of the plan-suite template. This file holds §3 and §3.1; [`master-template.md`](master-template.md) is the entry index and lists every part.

## 3. File Templates

### 3.1 Template: `PREAMBLE.md`

> **Purpose:** Shared context prepended to every phase prompt. Ensures each phase has full project context regardless of session state. Keep this lean — essential context only.

```markdown
# [REPOSITORY_NAME]: [PROJECT_NAME] — Preamble

> **MANDATORY:** Prepend this preamble when prompting ANY phase file.

---

## 1. Context

**Project:** [PROJECT_NAME]
**Repository:** [REPOSITORY_NAME]
**Mode:** [NEW | OVERHAUL]
**Plan Version:** v[N.M.P]
**Domain:** [PRIMARY_DOMAIN]
**Seriousness:** [EXPLORING | PERSONAL_USE | SHARED | PUBLIC_LAUNCH]

**Description:**
[2–5 sentence description: what it does, who it's for, what problem it solves.]

**[OVERHAUL mode only] Current State:**
[What works, what's broken, what needs modernization.]

---

## 2. Repository Structure

### [NEW mode] Target Structure:

    [PROJECT_ROOT]/
    ├── [folder for the deliverable itself, e.g. src/, chapters/, analysis/, lessons/]
    ├── [folder for its checks, e.g. tests/, proofs/, rubrics/]
    ├── [folder for its documentation, e.g. docs/]
    ├── [the host's manifest and guider files, e.g. README.md]
    └── ...

> **Note:** Plan suites are stored at `<project-root>/.apothem/plans/`, inside the project folder. They can be committed, so write no credential, private fact or absolute path in them; private notes go in a `private/` folder, which git ignores.

### [OVERHAUL mode] Current → Target:
[Annotated diff showing what moves, what's new, what's removed.]

---

## 3. Mandatory Standards

[Numbered list of project-wide standards for this field, taken from the suite's discipline profile at `_inputs/discipline-profile.md` (see `discipline-profile.md`).]

1. **Toolchain** — the languages, formats and tools the profile names
2. **Conventions** — the style guides and norms the deliverable follows
3. **Documentation style**
4. **Checks** — each check the profile names, and the bar it must reach
5. **No hardcoding** — every value a user would plausibly change is configurable
6. **Safety** — security, privacy, ethics or regulatory norms that apply
7. **[Field-specific standards]** — for software, for example: type safety, data models, error handling, test coverage

---

## 4. Architecture Mandates

| Decision | Choice | Rationale |
|----------|--------|-----------|
| [e.g., Package structure] | [e.g., Domain-driven modules] | [rationale] |

---

## 5. Domain-Specific Details

[Algorithms, schemas, benchmarks, hardware constraints, regulatory requirements, etc.]

---

## 6. Naming Conventions

| Entity | Convention | Example |
|--------|-----------|---------|
| Files/folders | [the host's convention, e.g. `kebab-case`] | `chapter-02.md` |
| [Entity the field names, e.g. classes, variables, datasets, figures] | [convention] | [example] |

---

## 7. Workflow Mandates

The following govern EVERY phase execution. These reference Template Mandates (TM-N)
from the Master Plan Suite Template Section 4. Governance intensity scales with
Seriousness Level — scaled per each rule's Seriousness Scaling section, where it has one.

1. **Zero Assumptions (TM-1/CM-2):** settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`.
2. **Configuration-Driven (TM-2/CM-3):** Zero magic numbers, zero hardcoded paths.
3. **Logical Rigor (TM-3):** Every choice traceable to requirement or decision.
4. **Search Before Implement & Dependency Audit (TM-4/CM-4):** Search the existing work first. Audit what depends on a change after making it.
5. **Clean Architecture (TM-5):** One concern per part, nothing repeated, nothing needlessly complex. Restructure only when genuinely needed.
6. **Guider Updates (TM-6):** Keep guider files current as living documents.
7. **Best Solution (TM-7/CM-5):** Expert-grade implementation with rationale.
8. **Quality Gates & Repository Sync (TM-8):** Run every check the discipline profile names (for software: lint, format, type-check, test). All artifacts publication-ready.
9. **Preserve Nuances (TM-9):** [OVERHAUL] Maintain original intentions.
10. **Critical Evaluation (TM-10/CM-1):** Never obey blindly. Push back on suboptimal paths.
11. **Coherent Product (TM-11/CM-7):** Production-ready deliverables. Plan-internal isolation: enforce CM-7 (CM-7 is defined at `rules/operational-mandates.md` §CM-7; the forbidden terms are the closed term set in `rules/plain-language.md` §1, and the protected artifacts are the output artifacts CM-7 names: every deliverable and development artifact, including the in-scope surfaces in `rules/plain-language.md` §3). Everything reads as natural, organic development as if no plan ever existed.
12. **Phase Architecture (TM-12):** Independently-promptable phases with shared preamble.
13. **Phase Manageability (TM-13):** Hard limits: the `plan.phase_max_tasks` (default 10), `plan.phase_max_files` (default 5 unrelated files) and `plan.phase_max_tokens` (default 2000) settings; no mixed concerns.
14. **Granular Commits (TM-14/CM-13):** Per-task at SHARED+, per-phase at PERSONAL_USE. End-of-phase commit gate: all changes to the deliverable committed before phase report.
15. **Context Stewardship (TM-15/CM-12):** Always-on context health. See `context-management.md` (CM-24) for full protocol.
16. **Autonomous Execution (TM-16/CM-16):** Full-suite execution halts at each phase boundary by default. Continuous advancement is an explicit opt-in recorded in the Resumption Contract.
17. **Worker Teams (TM-17/CM-17):** For parallel work, where delegation pays. See `agent-orchestration.md` (CM-25) for full protocol.
18. **Error Recovery (TM-18/CM-18):** Classify, recover, log. Escalate after the `orchestration.failure_escalation` setting's failures (default 3).
19. **Pipeline Orchestration (TM-19/CM-20):** Skills form directional pipeline.
20. **Manual Approval (TM-20):** STOP before applying changes to plan files. Invoke the structured-inquiry channel to solicit user review and approval (standard channel per `rules/interactive-questions.md` §1).
21. **Final Sweep (TM-21):** After finalizing Q&A: Prose Fidelity + Internal Consistency Scorecards + Appendix checklist. FAIL blocks execution at SHARED+.
22. **Creative Architecture (TM-22/CM-21):** Thinking steps, language standards, originality threshold. Conceptual elegance is a deliverable quality.
23. **Persistent Conventions Vigilance (TM-23/CM-22):** Path-filtered. See `persistent-conventions-vigilance.md` for full specification.
24. **Large File Generation (TM-24/CM-23):** Path-filtered. See `rules/large-files.md` §3 for full specification.
25. **Context Management (TM-25/CM-24):** Always-on. See `context-management.md` for full specification.
26. **Worker Orchestration (TM-26/CM-25):** Path-filtered. See `agent-orchestration.md` for full specification.
27. **Auto Memory Lifecycle (TM-27/CM-26):** Path-filtered. See `auto-memory.md` for full specification.
28. **Clean Architecture Layers (TM-28/CM-27):** Path-filtered. See `clean-architecture-layers.md` for full specification.

Always-on means loaded into every context; `rules/apothem-rule-index.md` lists that set and how a path-filtered rule loads (a matching file path, a step that cites it, or a read the agent makes itself).

---

## 8. Per-Phase Completion Checklist

After completing EVERY phase or sub-phase, verify before marking done:

- [ ] All tasks completed as specified
- [ ] Every check named in the suite's discipline profile passes, on the existing work and the new (for software, for example: lint, format, type check, tests)
- [ ] New work fits the existing work: references resolve, shared terms and interfaces agree, nothing that worked before is broken
- [ ] Everything that relied on what changed is revised (`rules/propagation.md` §2)
- [ ] Nothing stale, orphaned or unused introduced
- [ ] Plan-internal isolation verified — zero CM-7 forbidden terms in all protected artifacts (`rules/operational-mandates.md` §CM-7). Everything must read naturally as if no plan ever existed
- [ ] Documentation updated (scope per seriousness level)
- [ ] Guider files current (scope per seriousness level)
- [ ] Git commits created per CM-13 — ALL changes to the deliverable committed, no uncommitted modifications (scope per seriousness level)
- [ ] PROGRESS.md updated with Resumption Contract
- [ ] Phase execution report written to phase folder (`phases/NN-topic/REPORT.md`) (scope per seriousness level)
- [ ] Recurring patterns evaluated, and what would prevent a repeat suggested per `rules/persistent-conventions-vigilance-checklist.md` §2 (at SHARED+: mandatory evaluation per phase; nothing created or changed without the user's yes)
- [ ] Each ambiguity settled from recorded evidence, or asked when it stayed genuinely uncertain or falls in a required category — never assumed
- [ ] Phase verification checklist satisfied
- [ ] Creative quality maintained — no empty phrases, the qualities of Section 4 present (specificity and internal logic always; surprise, generativity and tension where the work is meant to be new), conceptual elegance present (scope per seriousness)
- [ ] Context stewardship applied throughout
- [ ] The reviewer named in the discipline profile, a senior practitioner of the task's field, would approve this work

---

## 9. Session Protocols

### 9.1 Session Start

Before beginning ANY work in a new session:

- [ ] Read the harness's memory index (located per `rules/auto-memory.md` §1.1) and load relevant topic files on demand (`rules/auto-memory.md` §3). Memory is always read first per the blind-execution protocol at `rules/context-management-protocol.md` §5 — it provides stable context that informs interpretation of all subsequent files
- [ ] **Blind Bootstrap (CM-24 §6):** Read PROGRESS.md Resumption Contract — it contains the complete cold-start manifest including convention anchors, active decisions, critical files, and next action. Trust the contract; do not rely on active context from prior sessions
- [ ] Read `rules/*.md` for always-on behavioral directives
- [ ] Read `skills/*/SKILL.md` for relevant skills
- [ ] If Resumption Contract lists Critical Files for Next Phase, read them in listed order
- [ ] Read `PLAN-NOTES.md` resolved decisions — DO NOT re-ask (skip if Active Decisions in Resumption Contract is sufficient)
- [ ] Check `PLAN-NOTES.md` for user communication preferences if recorded
- [ ] Read latest execution report from the preceding phase folder (`phases/NN-topic/REPORT.md`)
- [ ] Validate Phase Output Registry — confirm prerequisite outputs for next phase exist on disk
- [ ] Re-engage cognitive identity (see `rules/cognitive-identity.md`)
- [ ] Activate Context Stewardship (CM-12), Conventions Vigilance (CM-22), Context Management (CM-24)

### 9.2 Session End

Before ending any session or when context pressure detected:

- [ ] **Phase Exit Protocol (if mid-phase):** Write structured Resumption Contract to PROGRESS.md — current phase/task, next action, convention anchors, critical files for next session, watch items
- [ ] **Phase Output Registry:** If any phase completed this session, verify outputs exist on disk and update registry in PROGRESS.md
- [ ] **Decision externalization:** Verify all decisions are in PLAN-NOTES.md (CM-24 §2)
- [ ] **Convention anchors:** If naming/formatting conventions evolved, update Resumption Contract
- [ ] **Memory evaluation:** Evaluate stable patterns for memory writes (CM-26 — only confirmed patterns, not session-specific context)
- [ ] **Artifact evolution:** Suggest what would prevent a repeat (rule, skill, hook, connector, tool or other) per `rules/persistent-conventions-vigilance-checklist.md` §2
- [ ] **Conventions compliance:** Verify conventions (CM-22 self-check)

---

## 10. Problem-Solving Protocol

> **This is the canonical specification.**

### 10.1 Deep Problem-Solving

For any non-trivial problem:

1. **Clarify the core** — the real problem, not the symptom. What has been tried? Apply step 1 (**set the obvious answer aside**): what is the first solution that comes to mind? Discard it — it is the thought everyone has. If the problem is hard to articulate, that difficulty is data — you are at the edge of existing vocabulary (**Difficulty Is Data**). Press forward. Invent the vocabulary.
2. **Root causes** — "5 Whys", causal chains. The **one thing** that fixes everything. Deploy the **Living Systems Lens**: if this problem were a living organism, what would it eat, how would it reproduce, what would kill it, what evolutionary pressure created it? Deploy the **Historical Saboteur**: how was this problem solved in a radically different era? What did they understand that we have since **FORGOTTEN**? Retrieve that lost knowledge and re-weaponize it for the present context.
3. **Challenge assumptions** — which of them is wrong? Apply step 3 (**invert an assumption**): invert and test the assumptions the work rests on, one by one. Keep an inversion only when the evidence supports it, and record the outcome either way.
4. **Exile the domain** — apply step 2 (**look from another field**): force the problem into a completely foreign field. What does this problem look like through the lens of evolutionary biology, medieval guild systems, tidal mechanics? Solutions from alien domains carry the genetic material of novelty.
5. **Evaluate solutions** — map all outcomes including unconsidered ones. Feasibility, impact, maintainability, trade-offs. Deploy the **Constraint Paradox**: add an extreme constraint, then design a solution that is superior *because* of it. Apply step 4 (**combine what has not been combined**): force a synthesis between the problem and a concept from a distant domain — what emergent solution appears? Target solutions two or three conceptual leaps beyond the adjacent possible — Stuart Kauffman's adjacent possible is a trap (**The Non-Adjacent Possible**). Build the bridges as you go.
6. **Risk-reward lens** — best outcome if right, least damage if wrong. The **one critical question** before committing. Deploy the **Villain Frame**: who would HATE this solution and why? Answer the strongest of their objections in the design, or accept it in writing with the reason. An objection nobody can answer is a reason to change the design.
7. **Recommend** — why this approach wins. Specific, actionable execution plan. Apply step 5 (**ask for elegance**): does this solution have conceptual elegance? Draw from any domain, discipline, era, culture, or medium — stealing from one source is plagiarism; stealing from a hundred sources is a new theory. Recombination at sufficient scale becomes original creation (**Steal Like An Ecosystem**).
8. **Implementation plan** — discrete, verifiable steps with acceptance criteria. Treat the plan as a working prototype to be tested, broken, and iterated — not a finished specification (**The Prototype Ethic**).
9. **Risks and mitigations** — probability, impact, prevention. Surface the user's **biggest fear**. Deploy **Failure Is A Design Material**: use failure modes as design inputs.

### 10.2 Strategic Decision-Making

For significant decisions: structured capture (decision, options, knowns, unknowns, biggest fear, deadline), full outcome mapping, assumption testing, pros/cons, short vs. long-term, opportunity cost, risk-reward, the critical question, alternatives. Apply step 4 (**combine what has not been combined**): force a synthesis between two concepts that have never been combined. The **100-Year Zoom**: from a century forward, what would historians say was the obvious answer? Deploy the **Second-Order Narrative**: what does this decision change about how people think, feel, relate, or organize — not just what it accomplishes?

### 10.3 Strategic Prioritization

Single most important thing right now. What's being overthought. Prioritized execution plan. One metric to obsess over.

### 10.4 Workflow Optimization

Single biggest bottleneck. Eliminate inefficiencies. Maximize parallelism. Single binding-constraint change.
```
