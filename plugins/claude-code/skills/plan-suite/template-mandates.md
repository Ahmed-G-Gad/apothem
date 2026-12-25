# Plan Suite Template — General Mandates (TM-1 to TM-28)

Part of the plan-suite template. This file holds §4; [`master-template.md`](master-template.md) is the entry index and lists every part.

## 4. General Mandates

> **NON-NEGOTIABLE at the declared seriousness level.** Governance intensity scales with the declared level, per each rule's Seriousness Scaling section, where it has one. These are the canonical definitions — referenced elsewhere as `TM-N`.

### TM-1: Zero Assumptions and Interactive Reconciliation

Settle each vague point, contradiction, or ambiguity from the evidence and record the decision; ask through the structured-inquiry channel when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. Probe deeper: context, prior attempts, constraints, fears, hidden assumptions, blind spots, deadlines, communication preferences. Annotate all options with expert rationale and recommendation. Batch questions thematically. Apply decision velocity where appropriate.

### TM-2: Configuration-Driven

All values configurable — config files, env vars, CLI args, dependency injection. Zero magic numbers, zero hardcoded paths, zero embedded credentials. Sensible documented defaults with full override.

### TM-3: Logical Rigor

Every choice traceable to: explicit requirement, resolved Q&A decision, or documented best-practice rationale.

### TM-4: Search Before Implement and Dependency Audit

Search the existing work for something to reuse before making anything new. Flag near-duplicates. After any change, find and revise everything that depends on it at once (`rules/propagation.md` §2).

### TM-5: Clean Architecture

Each part has one job; nothing is repeated, circular, stale or more complex than it needs to be. Restructure only when correctness, upkeep, performance or safety requires it, not for aesthetics. For software, this means for example DDD, SOLID, DRY, KISS and YAGNI, with no circular dependencies, god objects or leaky abstractions, **extended by TM-28** (Clean Architecture Layer Discipline) with the Domain/Application/Infrastructure/Presentation layers.

### TM-6: Guider Updates

Keep guider files (CLAUDE.md, AGENTS.md, ARCHITECTURE.md, etc.) as living documents. Review one when a change affects what it says. Cover architecture, conventions, standards, features, mandates. Scope scales with seriousness.

### TM-7: Best Possible Solution

Expert-grade implementation. Explain why chosen approach is superior. Identify the single binding constraint (CM-8: bottleneck-first). For non-trivial changes: "Is there a more elegant way?" — elegance = minimal complexity for maximum clarity.

### TM-8: Quality Gates and Repository Sync

At every phase, run each check the suite's discipline profile names (`discipline-profile.md`, the Checks field), and record its result. For software these are for example linting, formatting, type checking, testing, security scanning and dead-code detection; for a manuscript, reference, figure and style checks. Final extensive sanity check at project end. Every artifact the field expects beside the deliverable (for software: README, architecture notes, release notes, tests, CI) stays publication-ready. Scope scales with seriousness level.

### TM-9: Preserve Nuances

[OVERHAUL mode] Maintain all original intentions — explicit and inferred. Settle an unclear intention from the evidence, and ask when it stays genuinely uncertain and changes the result. User's suggested workarounds are hints, not mandates — replace with better solutions when warranted. Communicate deviations.

### TM-10: Critical Evaluation

Never obey blindly. Identify root causes the user can't see. Challenge assumptions. Suggest superior alternatives. Push back on suboptimal paths. Decision velocity guidance.

### TM-11: Coherent Product

Every deliverable: complete, working, publication-ready. Not scaffolding. Add the details that separate "works" from "finished": for software, for example, logging, health checks, graceful shutdown, configuration validation and meaningful errors; for a document, resolved references, legible figures and a checked build. **Plan-internal isolation:** enforce CM-7 (CM-7 is defined at `rules/operational-mandates.md` §CM-7; the forbidden terms are the closed term set in `rules/plain-language.md` §1, and the protected artifacts are the output artifacts CM-7 names: every deliverable and development artifact, including the in-scope surfaces in `rules/plain-language.md` §3). The deliverable must stand entirely on its own as if no plan ever existed.

### TM-12: Phase Architecture

Plan split into independently-promptable phase files with shared preamble (`PREAMBLE.md` prepended to every phase). Each phase self-contained and executable as a single prompt with preamble context. Sub-phases when a phase exceeds manageability thresholds (TM-13).

### TM-13: Phase Manageability — Hard Constraints

- **More tasks than the `plan.phase_max_tasks` setting (default 10)** → MUST split by logical grouping
- **More unrelated files or modules than the `plan.phase_max_files` setting (default 5)** → MUST split by concern
- **More instruction than the `plan.phase_max_tokens` setting (default 2000 tokens)** → MUST split
- **Mixed concerns** → MUST split

Phases approaching thresholds must document justification.

### TM-14: Granular Commits

> **Summary of:** CM-13, with sub-mandates CM-13A (per-task commits), CM-13B (quality and remediation commits), and CM-13C (end-of-phase commit gate); `commands/plan-execute.md` enforces each at the steps its Mandates table lists.

Per-task commits of the deliverable's files at SHARED+. Per-phase at PERSONAL_USE. Optional at EXPLORING. The project's own commit convention (Conventional Commits when it has none), in natural domain terms — CM-7 plan-internal isolation applies to all git artifacts. Files under `.apothem/` committed only when the user says so, in a commit of their own (`rules/canonical-layout.md` §8). End-of-phase commit gate (CM-13C): verify ALL changes to the deliverable's files committed before writing phase report — no uncommitted change to them may cross phase boundaries. At PUBLIC_LAUNCH: signed commits (`git commit -S`, with a GPG, SSH or X.509 key per `gpg.format`) required — verify signing key configured before first commit; if absent, warn user and document as a blocker.

### TM-15: Context Stewardship

> **Canonical specification:** `rules/context-management.md` (CM-24). CM-12 is a summary.

Always-on context health management: health monitoring, proactive externalization, compaction discipline, long-conversation resilience, graceful degradation, blind execution protocol, context budget discipline, and error classification. See CM-24 rule for full protocol, triggers, and anti-patterns.

### TM-16: Autonomous Execution

During a full-suite run (Phase 01→NN), `/plan-execute` halts at each phase boundary by default; continuous advancement is an explicit opt-in (`--no-pause` or the profile `enforcement.continuous_execution` flag) recorded in the Resumption Contract. In either mode, Phase N completion runs the Phase Exit Protocol and the `/plan-verify` conformance checks for Phase N (verdict at `_outputs/verify/conformance.md`) before Phase N+1 starts; a `DIVERGES` or `BLOCKED` verdict halts the run. When a run stops at a phase boundary, the next `/plan-execute` invocation's Sequence Gate requires a current `CONFORMS` verdict for the completed phase immediately before the phase it starts, running the check first when none exists, so no phase starts on top of an unchecked one. A phase whose own check read `DIVERGES` or `BLOCKED` can still be re-run; the re-run ends with a new check. A single-phase invocation runs the conformance check for the phase it built before it stops. Under continuous mode, a `CONFORMS` verdict triggers Phase N+1 after compaction and Blind Bootstrap; only a BLOCKED phase or a failing conformance verdict halts. Final phase generates COMPLETION.md. Single-phase invocations (explicit phase number provided) execute only the specified phase, regardless of seriousness level.

### TM-17: Agent Teams

> **Canonical specification:** `rules/agent-orchestration.md` (CM-25).

Use for parallelizable work where delegation pays (CM-25 §1). Six canonical patterns (Research, Audit, Implementation, Generation, Quality, Documentation). Return contract enforcement. See CM-25 rule for deployment criteria, launch protocol, and error handling.

Team specializations follow the work, as the suite's discipline profile describes it; the rows below are the common shapes, not a fixed roster.

| Team | Specialization | Examples |
| ------ | --------------- | --------- |
| Design | Structure, interfaces, contracts | Architecture review, chapter outline, study design |
| Build | The deliverable itself | Code, manuscript sections, models, course material |
| Data and evidence | Sources, datasets, measurements | Data pipelines, literature screening, experiments |
| Quality | Checks against the spec | Test suites, proof checks, readings against a rubric |
| Security and risk | Exposure, access, safety | Audits, secrets handling, ethics review |
| Release and operations | Delivery and what happens after | Packaging, deployment, submission, monitoring |
| Documentation | Explanation for the reader | README, guides, release notes |

### TM-18: Error Recovery

Classify, recover, log. Six plan-execution error classes: model-native and connection (retry up to the `orchestration.retry_cap` setting, default 1), context rot (re-read the durable files in a clean context), context pressure (save state; the harness compacts, or the user does), tool failure (diagnose + fix), plan conformity (document + update). Recovery Log in PLAN-NOTES.md. Escalate after as many failures as the `orchestration.failure_escalation` setting names (default 3). For general-purpose error classification outside plan execution, see CM-24 §8.

### TM-19: Pipeline Orchestration

`/plan-spec` → [user approval] → `/plan-generate` → [user approval] → `/plan-review` → [`/plan-audit` when the suite needs closed-loop remediation or zero-finding attestation] → [`/plan-design` for architecture-bearing suites] → `/plan-verify --mode readiness` → [`READY` verdict + user approval] → `/plan-execute` (01→NN, with the `/plan-verify` conformance check after each phase) → `/plan-verify --mode conformance` → [`CONFORMS` verdict for every executed phase] → `/plan-doc` → `/plan-verify --mode closing` (the final gate: conformance again over every executed phase, plus the documentation against the built work). `/plan-spec` opens with the concept brief (interview, two or three approaches, a test of the chosen idea) unless `--no-brief` is given. Each skill recommends next. User gates respected. A readiness verdict older than the suite's last `/plan-amend` counts as missing, so an amended suite goes back through `/plan-review` and the readiness check. `/plan-status` = read-only checkpoint; `/plan-status --verbose` gives a health assessment at any point.

### TM-20: Manual Approval

STOP before applying changes to plan files. Invoke the structured-inquiry channel to solicit user review and approval (standard channel per `rules/interactive-questions.md` §1).

### TM-21: Final Sweep

After finalizing Q&A: Prose Fidelity Scorecard (CM-11A) + Internal Consistency Scorecard (CM-11B) + Appendix checklist. FAIL blocks execution at SHARED+.

### TM-22: Creative Architecture

> **Canonical specification:** `rules/cognitive-identity.md`.

Apply the five thinking steps (cognitive identity rule, Section 2) to all substantive outputs — recommendations, architectural decisions, strategic analyses, design rationales. Seriousness scaling per cognitive identity rule, Section 2: steps 1 and 5 always active; steps 2–4 for non-trivial decisions at PERSONAL_USE; all five at SHARED+; all five plus ideation techniques at PUBLIC_LAUNCH. Language standards (cognitive identity rule, Section 4) govern all outputs: no empty phrases, and the qualities that section lists (specificity and internal logic always; surprise, generativity and tension where the work is meant to be new). Look for a structurally novel element — a framing, inversion, combination, or insight that is genuinely non-obvious — in every substantive output, and keep it where it makes the result better for its reader. Where an established solution fits the problem and the field's convention, use it and say why it wins. Novelty that costs clarity, correctness or fit is a defect.

### TM-23: Persistent Conventions Vigilance

> **Canonical specification:** `rules/persistent-conventions-vigilance.md` and CM-22.

Path-filtered. See rule file for full specification — naming conventions, directory structure, proactive evolution, ecosystem coherence, and gap detection.

### TM-24: Large File Generation

> **Canonical specification:** `rules/large-files.md` §3 and CM-23.

Path-filtered. See rule file for full specification — size assessment, incremental generation protocol, coherence guarantees, completion verification, and failure recovery.

### TM-25: Context Management and Conversation-Independent Execution

> **Canonical specification:** `rules/context-management.md` and CM-24. Supplements TM-15.

Always-on. See rule file for full specification — health monitoring, externalization protocol (CM-24 §2), Blind Execution Protocol (CM-24 §6), context budget discipline (CM-24 §7), long-conversation resilience, and graceful degradation.

### TM-26: Agent and Agent Team Orchestration

> **Canonical specification:** `rules/agent-orchestration.md` and CM-25. Supplements TM-17.

Path-filtered. See rule file for full specification — team patterns (CM-25A), deployment criteria, launch protocol, return contracts, isolation, and error handling.

### TM-27: Auto Memory Lifecycle

> **Canonical specification:** `rules/auto-memory.md` and CM-26.

Path-filtered. See rule file for full specification — memory organization, read/write discipline, hygiene, and state distinction.

### TM-28: Clean Architecture Layer Discipline

> **Canonical specification:** `rules/clean-architecture-layers.md` and CM-27. Extends TM-5.

See rule file for full specification — four-layer separation, dependency rules, testing implications, applicability criteria, and directory patterns.
