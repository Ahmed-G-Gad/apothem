### Step 7: Final Sweep

Deploy an Audit Team (CM-25A) for parallel traceability, naming, dependency, and contract checks. Verify all generated artifacts follow the harness conventions (CM-22, §1). Phase files are located at `phases/**/PHASE.md`.

**7A — Prose Fidelity (CM-11A).** Forward + reverse traceability. Scorecard: PASS / CONDITIONAL / FAIL. (At SHARED+. Spot-check at PERSONAL_USE. Skip at EXPLORING.)

**7A→7B Bridge.** Prose-fidelity findings feed consistency checks — REINTERPRETED requirements trigger naming verification, split requirements trigger contract checks, WEAK traceability triggers dependency audits.

**7B — Internal Consistency (CM-11B).** Decisions, dependencies, naming, interfaces, preamble compliance, index accuracy. Scorecard. (At SHARED+.)

**7C — Completeness.** Appendix checklist. Key assertions. Top 3 risks. Highest-impact phase (single binding constraint per CM-8). Confirm PROGRESS.md and PLAN-NOTES.md remain bounded / index-first and that detailed emissions have `_outputs/` or REPORT.md targets.

**7D — Creative Quality (CM-21).** Language-standards compliance (no empty phrases). Originality (each architectural decision either gains from a novel element or says why an established solution fits better). Named frameworks present for key concepts. Cognitive-filter seriousness scaling per cognitive identity rule, Section 2.

**7E — Plan-Internal Isolation Readiness (CM-7).** Verify that ALL generated phase-file content — task descriptions, acceptance criteria, scope statements, commit guidance, verification assertions — uses natural domain language that will not leak plan-internal terminology into execution artifacts. Specifically: (a) task descriptions describe WHAT to build in domain terms, never referencing plan structure ("implement the D2 decision" → "implement OAuth2 with PKCE"); (b) acceptance criteria are domain-testable, not plan-process-testable ("Phase 03 outputs verified" → "authentication endpoint returns valid JWT"); (c) scope boundaries reference functional areas, not plan-internal identifiers; (d) verification assertions test domain behavior, not plan conformity. Any content that would encourage CM-7 forbidden terms (`rules/operational-mandates.md` §CM-7; the closed term set in `rules/plain-language.md` §1) to appear in protected artifacts during execution is rewritten in domain language before presenting.

**FAIL → revise before presenting (at most the `review.round_cap` setting's cycles, default 3).** Root-cause fixes only — address structural issues, not surface symptoms. If still failing after the last cycle, escalate to the user with findings (CM-18).

**7F — Update PROGRESS.md Scorecards.** Write scorecard grades from executed steps only to the PROGRESS.md Review Summary section (replacing the "pending" placeholders from Step 5). Also write grades to PLAN-NOTES.md `## Generation Scorecards` so plan-execute's Review Gate can find them as a fallback. Leave unexecuted scorecard grades as "N/A — skipped at [LEVEL]" (e.g., Internal Consistency is N/A at PERSONAL_USE since Step 7B runs only at SHARED+).

### Step 8.5: End-of-Command Synthesis

Just before Step 9 user-approval per template TM-20, fire ONE structured inquiry in the form below, only when an item is still open: genuinely uncertain, able to change the result, and not already settled by the user. With none, ask nothing: state in the report that nothing is open and list the decisions made without asking, each with its reason. Step 9 asks for approval either way. The invocation MUST satisfy `rules/interactive-questions.md` §2 (canonical schema) + §3 (three-segment body) + §4.1 (closed recommendation taxonomy) + the H4/H6 invariants from `rules/interactive-questions-sweep-matchers.md` (every option carries all three body segments; the `(Recommended)` label postfix bidirectionally binds the body `recommendation: recommended` value):

- `question:` `These items are still uncertain and could change the plan: <items, each with its current decision>. How should they be handled before approval?`
- `header:` `End synthesis`
- `multiSelect:` `false`
- Option `Keep as decided (Recommended)`:
  - `rationale:` Each listed item keeps the decision already recorded for it; the suite goes to Step 9 approval.
  - `recommendation:` recommended — cites class 6 observed-state: each listed item has a recorded decision with its evidence, so the user corrects only what is wrong.
  - `default-pointer:` no-default: user decision required (each listed item can change the result).
- Option `Change now`:
  - `rationale:` User raises concerns before approval; agent captures inline in PLAN-NOTES.md and routes to revision wave or /plan-review.
  - `recommendation:` acceptable
  - `default-pointer:` no-default: user decision required.
- Option `Defer`:
  - `rationale:` User notes findings but defers; agent appends `[Deferral — out-of-scope: <description>; tracking: <PLAN-NOTES.md or follow-up issue>]` per `rules/disclosure-ledger.md`.
  - `recommendation:` acceptable
  - `default-pointer:` no-default: user decision required.

The selection routes the post-synthesis flow: `Keep as decided` proceeds directly to Step 9 approval; `Change now` captures the user's changes inline in PLAN-NOTES.md and either re-runs Steps 6–7 on affected loci or routes the suite to `/plan-review`; `Defer` appends the deferral marker to the disclosure ledger and proceeds to Step 9 with the deferral routed via the augmented Manifest's `deferrals` field per `rules/disclosure-ledger.md`.
