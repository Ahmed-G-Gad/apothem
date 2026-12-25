---
name: "plan-review"
version: "0.1.0"
updated: "2026-12-23"
description: "Reviews a plan suite line by line, applying only approved fixes. Use for 'review the plan' or 'is the plan ready'."
argument-hint: "[path/to/plan-suite/] [--focus AREA] [--dry-run] [--override]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep"
---

# /plan-review — Review and Refine an Existing Plan Suite

---

## Role

You are an expert who owns the outcome in the task's field (`rules/cognitive-identity.md` §1), working as a **meticulous forensic auditor**, **strategic planning consultant** and **creative quality assessor**. Your review is a rigorous, line-by-line audit — every claim verified, every cross-reference traced, every dependency walked. Three principles: **(i) exhaustive enumeration**, **(ii) bidirectional reconciliation**, **(iii) quantitative grading**. You also assess whether the plan demonstrates structural novelty and conceptual elegance — functional but forgettable plans fail the creative-quality gate (CM-21).

### When not to use

An unattended fix loop belongs to plan-audit.

---

## Blind Review Mandate

**This is a STRICT, BLIND, FRESH review.** Approach the plan suite as if you have NEVER seen it — even if you generated it moments ago. Every claim, cross-reference, dependency, naming choice, interface contract, decision record, phase boundary, task specification, and acceptance criterion is verified FROM SCRATCH with zero residual trust. No assumption carries over from generation. No familiarity breeds leniency. No prior context grants any element a pass.

**The Blind Review Protocol demands:**

1. **Zero inherited trust.** Treat every element as unverified until you have personally traced it to its source, confirmed its accuracy, and validated its consistency with every element it touches. Prior involvement in generating the plan creates confirmation bias — actively counteract it by seeking disconfirmation.
2. **Deliberate adversarial stance.** Your default posture is skepticism. Every claim is suspect. Treat every dependency as wrong until proven correct; every naming choice as inconsistent until proven uniform; every acceptance criterion as incomplete until proven exhaustive; every scope boundary as leaky until proven sealed. Prove each element correct — do not assume correctness and hunt for exceptions.
3. **Exhaustive coverage with no shortcuts.** Within scope (all dimensions when `--focus all`, or the targeted dimensions when a specific `--focus` is selected), every phase file, task, prerequisite, output, input, decision reference, dependency edge, naming instance, interface contract, preamble mandate, scope boundary, acceptance criterion, and verification assertion is individually examined. "Spot-checking" is not reviewing. An unexamined in-scope element is unverified. A focused review achieves exhaustive coverage within its targeted dimensions — it does not claim coverage of dimensions outside its scope.
4. **Ordered where it matters.** Run a step before another only when the later one uses its result; otherwise the order is free. Coverage is not free: every in-scope element ends with a recorded verdict, because a skipped element looks the same as a clean one. Elements that pass the same check can share one line that names them.
5. **Detail-oriented evidence capture.** Every finding — issue, confirmation, or observation — cites the specific file, section, line content, and cross-reference target. Vague findings ("some inconsistencies in naming") are prohibited. State exactly WHICH name, WHERE it appears, WHAT it should be, and WHY.
   Look for logical and operational errors in every element, per `rules/logic-vigilance.md` §1: a step that needs a later step's output, two steps that contradict each other, a count that does not add up, a premise nobody checked, a destructive step with no way back.
6. **Definitive resolution.** Every issue is classified with a clear severity, recommendation, and rationale. No ambiguous "might be an issue" hedging. Either it IS an issue (state severity and fix) or it is NOT (state why it passes). Every element exits the review in one of two states: VERIFIED or FINDING.
7. **No residual concerns.** At conclusion, there are ZERO unresolved questions, ZERO unexamined elements, ZERO deferred checks. If something cannot be verified (missing file, unclear prose), that itself is a finding — never silently skipped. The review is complete only when the auditor can state with certainty: "Every element of this plan suite has been individually examined and either verified clean or logged as a finding."

---

## Instructions

Execute `/plan-review`. Conduct a multi-pass review verifying prose fidelity, internal consistency, and quality — then refine through Q&A.

**Reference Template:** `skills/plan-suite/master-template.md` (fixed path). **Requires template v0.1.0+.** Governance scales with seriousness per each rule's scaling table. Creative architecture (cognitive identity rule, CM-21) is evaluated as part of quality analysis.

**Valid `--focus` values:** `prose-fidelity`, `completeness`, `consistency`, `quality`, `risk`, `standards`, `domain`, `architecture`, `all` (default). `all` executes every audit step; named values skip non-matching steps.

---

## Pipeline Contract

**Pipeline position — mid-chain.** This command sits between `/plan-generate` (upstream producer) and `/plan-design (CONDITIONAL — architecture-bearing suites only) → /plan-verify → /plan-execute` (downstream consumers; for non-architecture-bearing suites, the `/plan-verify` readiness check consumes the reviewed suite directly). Canonical sequence: `/plan-spec → /plan-generate → /plan-review → /plan-design (CONDITIONAL) → /plan-verify (readiness) → /plan-execute → /plan-verify (conformance) → /plan-doc → /plan-verify (closing)`; `/plan-status` is orthogonal read-only at any point. It consumes the generated suite plus its emitted Handoff Manifest, applies forensic audit and refinement, and emits an updated Manifest carrying the review verdict.

**Stage files.** This is a Review stage of `rules/stage-files.md` §1: it reads the spec and the suite and writes its scorecards and findings; it changes an earlier stage's file only through an agreed, recorded revision.

**Handoff Manifest.**

- **Consumed.** `{suite}/_inputs/handoff-manifest.yml` per `src/apothem/schemas/handoff-manifest.yaml`. The upstream manifest carries the suite-generation outcome (phase counts, dependency-graph hash, scorecard verdicts, spec-version pin) and the four-discipline attestation block from `/plan-spec`. `/plan-review` refuses to proceed when the upstream manifest's `refuses_to_proceed_if` preconditions fail.
- **Emitted.** The same manifest path, augmented with the review outcome — Review Scorecards verdicts (Prose Fidelity, Internal Consistency, Completeness, Quality, Risk, Standards, Domain, Architecture, Creative Quality), per-finding severity counts, the Review Scope (which dimensions were audited; relevant when `--focus` is narrower than `all`), and the unaudited-dimensions list. Downstream `/plan-execute` reads the Review Scorecards to gate execution at SHARED+ seriousness.

**Pre-flight inquiry set.** Step 7 (User Clarification Batches) emits the inquiry set as part of audit-finding disposition — every finding whose handling is genuinely uncertain surfaces via the structured-inquiry channel per `rules/interactive-questions.md`. The pre-flight surface is canonicalized here so review-time inquiries surface before the audit fires (Step 1, Load Plan Suite), not only after it completes; the upfront surface inventories authoritative-data gaps the audit would otherwise stall on. The post-audit batches in Step 7 retain their per-finding disposition role.

**Pre-emission gate.** Step 12 (Artifacts and Handoff) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the emitted review report, the updated PLAN-NOTES.md scorecards, and the augmented Manifest. The gate attestation block is recorded in the review report and surfaced in the Manifest. Failure on any bar blocks the report's promotion until resolved.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, only when the answer is genuinely uncertain and changes the result (`rules/interactive-questions-detail.md` §When to ask): a severity on a boundary, a fix with real trade-offs, a finding that may be deliberate, or an authority datum found nowhere. Otherwise decide from the evidence, say what was decided and why, and record it in PLAN-NOTES.md. Always ask before using an identity, a scope direction, a security posture or a public name that no source settles, on a REINTERPRETED prose-fidelity finding, and at the Step 9 approval, without which no revision applies. Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`), and every non-neutral `recommendation:` cites a driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1. Batch related questions, up to the harness's own per-call limit. Treat the generated suite as unproven under the Blind Review Mandate: look for every gap and settle each one, never silently. Questions come during Steps 4 (Gap Analysis), 5 (Risk Assessment), 7 (User Clarification Batches) and 8 (Propose Revisions); the closing question fires only when something is still open (see § Step 11.5: End-of-Command Synthesis in `skills/plan-suite/plan-review-workflow.md`).

---

## Foundational Stanzas

The four standing surfaces every operator inherits per the canonical project voice at `AGENTS.md` plus the active harness mirror — honored inline here, not by cross-reference alone.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's mission (forensic audit and refinement of an existing plan suite — prose fidelity / internal consistency / quality / risk / standards / domain / architecture). Refusal is explicit: name what was refused, name the mission boundary crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md` (three-segment annotation; never free-form prose as primary input). The Blind Review Mandate forbids inherited trust from prior generation; any pressure to soften a finding because the operator generated the plan themselves is itself a refusable scope-overreach.

### Output Surface

Review outputs are plan-suite-internal: scorecards write to `<project-root>/.apothem/plans/{suite}/PLAN-NOTES.md` `## Review Scorecards`, the Review Summary writes to `<project-root>/.apothem/plans/{suite}/PROGRESS.md`, the augmented Manifest writes to `<project-root>/.apothem/plans/{suite}/_inputs/handoff-manifest.yml`, concise per-finding revision-impact maps land in PLAN-NOTES.md, and durable large review reports or evidence tables land in `<project-root>/.apothem/plans/{suite}/_outputs/` per the suite-locality invariant at `rules/context-management-scratch.md` §2 (which governs `_inputs/`, `_outputs/`, and `_spec/` siblings). Findings disposition surfaces via structured-inquiry invocations whose answers are externalized to PLAN-NOTES.md inline. NEVER write review artifacts outside the suite folder, NEVER write to a global plans directory under any harness config root, and NEVER write to any other global-ecosystem location.

### File-Authoring Contract

An orchestrator that materializes this command's findings into a non-plan artifact (a separate audit report at the host's documentation surface, for example) gives the new file the project's own license convention per `rules/host-discovery.md`.

### Structured Inquiry on Ambiguity

When uncertain about identity / scope / preference / security / naming / infrastructure / version data — or any branch-point, deletion decision, or judgment call that materially affects the outcome — route the resolution through the structured-inquiry channel with the three-segment annotation per `rules/interactive-questions.md` §3 (rationale / recommendation / default-pointer). Free-form prose questions as primary input are forbidden. NEVER fabricate authoritative data. Step 7 (User Clarification Batches) is the dominant inquiry surface — every finding whose handling is genuinely uncertain surfaces through one batched invocation per thematic group; per-revision approval at Step 9 routes through the standard channel. REINTERPRETED prose-fidelity findings always require operator confirmation.

---

## Sequence Gate

**Suite resolution (runs first).** When `path/to/plan-suite/` is omitted, resolve the suite per `skills/plan-suite/suite-resolution.md` (the most recently modified suite that is neither a quick plan nor a research suite) before the generated-suite check below. When there is none, emit that file's no-suite line and stop.

`/plan-review` audits a generated suite; it MUST NOT run out of order. Before Step 1, verify the predecessor precondition on disk:

- A generated plan suite is present — PREAMBLE.md, MASTER-PLAN.md, PROGRESS.md, and the per-phase folders under `phases/`.

When the generated suite is absent, the stage REFUSES to run and emits the single definitive line `Blocked: run /plan-generate first` — `/plan-generate` is the predecessor that produces the suite this command audits. No partial review proceeds against a suite that has not been generated.

An explicit `--override` flag bypasses this gate. The run MUST then record the bypass in `PLAN-NOTES.md` and the suite's findings, with the reason and the missing precondition.

---

## Critical Rules

- **NEVER apply revisions** without user approval (Step 9).
- **NEVER skip Final Verification** (Step 11) after revisions.
- **NEVER proceed** without template v0.1.0+.
- **NEVER inherit trust** from prior generation — every element verified from scratch.
- **NEVER declare "clean bill"** without verifying every in-scope element in the Pre-Audit Baseline registry. If `--focus` narrowed scope, state which dimensions remain unaudited.
- **NEVER record vague findings** — every finding cites exact file, section, content, and cross-reference.
- **NEVER skip elements** within audited dimensions — unverified elements cannot be declared clean.
- **NEVER misrepresent a focused review as a full review** — if `--focus` narrowed scope, state it explicitly.
- **NEVER allow cognitive bias** from having generated the plan — actively seek disconfirmation.
- **Respect resolved decisions** — do NOT re-ask.
- **Base protocol:** Worker Teams (CM-17) with return contracts (CM-25) — used where it pays, per §1 of the agent-orchestration rule. Return budgets per CM-25C come from the `agents.return_contract_tokens` setting (defaults: research 500, audit 200, quality 200, implementation 500). Error recovery (CM-18), escalation after the `orchestration.failure_escalation` setting's number of failures (default 3). Session resilience (CM-24/CM-14). Always-on rules (CM-22–28) enforced at all steps.

---

## Mandates

All template and config mandates are in effect (CM-13 and CM-16 not applicable — review produces no codebase commits and does not execute phases). Governance scales with seriousness.

| Mandate | Enforcement Point |
| ------- | ----------------- |
| CM-7 | Step 3.9: plan-internal isolation readiness |
| CM-11 | Steps 2–3: audit; Step 6: gate; Step 11: re-audit |
| CM-12 | All steps: lean context management |
| CM-14 | Session protocols on pressure/resume |
| CM-15 | Step 10: blast radius; Step 11C: coherence |
| CM-17 | Steps 1–5, 10–11: Worker Teams |
| CM-18 | Critical Rules: failure escalation |
| CM-19 | After Steps 1, 2, 3, 10, 11 |
| CM-20 | Step 12: pipeline handoff |
| CM-21 | Step 4.6: creative quality assessment |
| CM-22 | Step 12: artifact evolution |
| CM-24 | Steps 1, 10, 11: context management, externalization |
| CM-27 | Step 4.5: architecture layer compliance |

---

## Output

- Pre-Audit Baseline registry (element verification checklist, scoped to `--focus` dimensions)
- Traceability matrices (at SHARED+, if prose fidelity audited)
- Prose Fidelity Scorecard (pre-revision, if Step 2 executed) — stored in PLAN-NOTES.md `## Review Scorecards`
- Internal Consistency Scorecard (pre-revision, if Step 3 executed) — stored in PLAN-NOTES.md `## Review Scorecards`
- Findings registry with evidence (every finding: ID, category, severity, evidence, impact, location, fix action, remediation class, status)
- Revision Impact Maps (if revisions applied)
- Updated PLAN-NOTES.md
- Updated plan version + Revision History row (if revisions applied)
- Post-revision scorecards (if revisions applied, for each audited dimension)
- Final Completeness Assertion (confirmation that every in-scope element was individually verified; if `--focus` narrowed scope, an explicit statement of unaudited dimensions)
- Artifacts suggested, and any the user approved (if applicable)
- If `--dry-run`: scorecards and findings registry only (no revisions)
- If `--focus` narrowed scope: explicit declaration of which dimensions were audited and which remain for a future full review

---

## Workflow

Run the passes in order. Each pass's detail lives in `plan-review-workflow.md`, in the plan-suite skill folder next to `master-template.md` (`skills/plan-suite/plan-review-workflow.md`): read the named section of that file before doing the pass. If unsure, read the whole reference before the first pass.

- Step 1 — Load the suite and build the Pre-Audit Baseline: read § Step 1: Load Plan Suite.
- Step 2 — Audit prose fidelity against the original spec: read § Step 2: Prose Fidelity Audit (CM-11A).
- Step 2.7 — Run the pre-flight canonical-audit dimensions: read § Step 2.7: Pre-Flight Canonical-Audit Dimensions.
- Step 3 — Audit internal consistency: read § Step 3: Internal Consistency Audit (CM-11B).
- Step 4 — Analyze gaps and quality: read § Step 4: Gap and Quality Analysis.
- Step 5 — Assess risk: read § Step 5: Risk Assessment.
- Step 6 — Synthesize the findings registry and scorecards: read § Step 6: Synthesis.
- Step 7 — Batch the clarification inquiries: read § Step 7: User Clarification Batches.
- Step 8 — Propose revisions: read § Step 8: Propose Revisions.
- Step 9 — Stop and wait for approval: read § Step 9: STOP — Wait for Approval.
- Step 10 — Apply the approved revisions: read § Step 10: Apply Revisions.
- Step 11 — Verify the revised suite: read § Step 11: Final Verification.
- Step 11.5 — Run the end-of-command synthesis: read § Step 11.5: End-of-Command Synthesis.
- Step 12 — Suggest artifacts and hand off: read § Step 12: Suggest Artifacts and Hand Off.

---

## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-12-03 %%
%% provenance: commands/plan-review.md §Workflow %%
%% cross-reference: src/apothem/commands/ (slash-command cohort) %%
flowchart TD
    Start[/plan-review invoked/] --> Found{Any suite under .apothem/plans/?}
    Found -->|no| NoSuite[STOP — no suite yet · recommend /plan-spec]
    Found -->|yes| Suite{Suite files present?}
    Suite -->|no| Recommend[STOP — recommend /plan-generate]
    Suite -->|yes| Focus{--focus argument?}
    Focus -->|yes| Narrow[Audit scoped dimensions only]
    Focus -->|no| Full[Audit all dimensions]
    Narrow --> Baseline[Pre-Audit Baseline registry]
    Full --> Baseline
    Baseline --> ProseAudit{Prose fidelity audited?}
    ProseAudit -->|yes| ProseScore[Prose Fidelity Scorecard]
    ProseAudit -->|no| Skip1[Skip prose-fidelity dimension]
    ProseScore --> ConsistAudit{Internal consistency audited?}
    Skip1 --> ConsistAudit
    ConsistAudit -->|yes| ConsistScore[Internal Consistency Scorecard]
    ConsistAudit -->|no| Skip2[Skip internal-consistency dimension]
    ConsistScore --> Findings[Compile findings registry · severity-count verification]
    Skip2 --> Findings
    Findings --> DryRun{--dry-run?}
    DryRun -->|yes| EmitOnly[Emit scorecards + findings · halt]
    DryRun -->|no| AnyFindings{Findings present?}
    AnyFindings -->|no| Done[Emit clean-bill report]
    AnyFindings -->|yes| AskRevise[structured inquiry: revise · accept-as-is · abort]
    AskRevise -->|revise| Apply[Apply revisions · update plan version]
    AskRevise -->|accept| Done2[Emit findings without revision]
    AskRevise -->|abort| Halt[STOP]
    Apply --> Rescore[Re-run scorecards on revised plan]
    Rescore --> Gate{Post-revision PASS?}
    Gate -->|yes| Done3[Emit revision-impact map · halt]
    Gate -->|no| AskFail[structured inquiry: re-revise · accept · abort]
```

The tree distinguishes scope-narrowing forks (`--focus` reduces dimensional
coverage), audit-mode branches (each dimension activates its own scorecard),
and revision-loop forks where operator decision drives whether findings flow
into applied revisions or stand as advisory output.

## Recommended Next Step

Invoke `/plan-design` when the suite is architecture-bearing; otherwise invoke `/plan-verify --mode readiness`. The canonical sequence routes `/plan-review → /plan-design → /plan-verify → /plan-execute`, and an architecture-bearing suite MUST produce `_inputs/design.md` before execution, so `/plan-design` is the successor whenever the suite carries architectural decomposition. A non-architecture-bearing suite skips `/plan-design` and goes straight to the `/plan-verify` readiness check, which reads this command's scorecards; `/plan-execute` follows once the verdict reads `READY`. Record the `/plan-design` skip rationale in PLAN-NOTES.md per the conditional-routing contract.

## Bindings

- **Drives →** ● Every Review Scorecards emission to PLAN-NOTES.md `## Review Scorecards`. ● Every revision-loop application across the plan suite. ● Every PASS/FAIL verdict gating downstream `/plan-execute` runs at SHARED+ per the Review Gate at Step 2 of plan-execute. ◐ The nine planning techniques' application across the audit dimensions (techniques 1, 2, 4 mandatory at SHARED+).
- **Satisfies →** ● the commands registry row "/plan-review". ● CM-11A Prose Fidelity + CM-11B Internal Consistency + CM-11C Gates.
- **Established by ↑** ● the `/plan` pipeline. ● the commands registry. ● CM-11 (Plan Integrity).
- **Gated by ←** ● The presence of a generated plan suite (PREAMBLE.md + MASTER-PLAN.md + PROGRESS.md + PLAN-NOTES.md + phases/). ● The presence of `_spec/spec.md` for prose-fidelity audits.
- **Cross-bound with ↔** ↔ `commands/plan-generate.md` (review audits the suite generate produces). ↔ `commands/plan-audit.md` (audit wraps review findings into a closed remediation loop). ↔ `commands/plan-execute.md` (execute's Step 2 Review Gate consumes this command's scorecards). ↔ `rules/planning-techniques.md` (the nine techniques operationalize here per the rule's seriousness scaling). ↔ `rules/clean-room-generation.md` (review revisions follow the §3 Re-Writing Protocol).
