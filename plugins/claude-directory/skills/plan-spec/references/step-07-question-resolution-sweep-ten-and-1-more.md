### Phase 6 — Question-Resolution Sweep (Ten Disciplines D1–D10) — Mandatory Gates G0–G5

The ten disciplines govern every structured-inquiry invocation across the six mandatory gate points. A gate is a check for what is still open; it asks only when a genuinely uncertain question that changes the spec remains, and otherwise passes with its decisions recorded:

- **D1 Questionable Identification.** Ten trigger categories: authority datum absent · requirement ambiguity · constraint under-specification · ordering indeterminacy · contradiction · option-set decision · implicit assumption · expertise-envelope limit · scope boundary · consequence-acceptance. Skipping = P0.
- **D2 Invocation Convention.** Every question specifies kind / options / rationale / impact / resolve-by-gate per the standard-channel rule's §3 three-segment body.
- **D3 Mandatory Gate Points G0–G5.**
  - **G0** Consideration-Log-Complete (standing).
  - **G1** Pre-structural-drafting.
  - **G2** Mid-drafting on-discovery.
  - **G3** Pre-amendment.
  - **G4** Pre-emission.
  - **G5** Handoff.
  - Skipping G1 / G2 / G5 = P0; skipping G3 / G4 = P1.
- **D4 Deferral Discipline — five conditions.** Any deferral requires ALL of: (i) explicit user action via the structured-inquiry channel; (ii) consequence disclosure; (iii) placeholder installation `<USER-CONFIRM:kind=...; defer-reason=...; defer-timestamp=<ISO-8601>; deferred-by-command=plan-spec/>`; (iv) deferral routing to downstream via the Handoff Manifest; (v) a resolve-by-gate marker. Missing any = silent defaulting = P0.
- **D5 Question-Resolution Audit.** Every invocation, and every questionable decided from evidence without asking, logged with the full schema (Question ID · Trigger category · Source verbatim · Question asked · Options presented · User's selection · Gate · Severity · Resolution status · Consequence). Silent-defaulted rows are forbidden.
- **D6 Command-Specific Instantiation.** This command realizes the binding by emitting the appendix at G5.
- **D7 Handoff Manifest Specification.** YAML-fronted; schema-enforced; emitted at G5 (command exit). Required fields: `command`, `repository`, `mission`, `created_at` (ISO-8601), `invocation_sequence`, `downstream` (target command or `none (standalone invocation)`), `p0-unresolved: 0`, `p1-unresolved: 0`, `placeholders: []`, `appendices`. Downstream refuses to proceed if the manifest is missing, malformed, or violates the P0/P1 invariant. A falsified manifest = P0 integrity failure.
- **D8 Anti-Patterns.** Twelve forbidden patterns: silent defaulting · silent inference · silent placeholder-filling · silent fabrication · silent probably-what-user-meant · silent deferral-to-next · silent option-narrowing · silent question-suppression · silent assumption-cascade · silent out-of-scope absorption · silent persona-substitution · silent answer-pre-selection. Each is a discipline failure.
- **D9 Bidirectional Binding** of the Resolution Mandate per `rules/bidirectional-binding.md`.
- **D10 Resolution Invariant.** Every questionable / ambiguity / under-specification / implicit assumption / contradiction / tension / unresolved option / authority-datum gap / expertise-envelope limit MUST be definitively resolved, by recorded evidence that settles it or via the structured-inquiry channel, before the command exits and before any downstream command consumes its output.

**Question-Resolution Audit deliverable.** Per Appendix E schema; every row corresponds to an actual structured-inquiry call or to a decision with its evidence named.

### End-of-Command Synthesis

Just before G5 Handoff Manifest emission, fire ONE structured inquiry in the form below, only when an item is still open: genuinely uncertain, able to change the result, and not already settled by the user. With none, ask nothing: state in the report that nothing is open and list the decisions made without asking, each with its reason. The invocation MUST satisfy `rules/interactive-questions.md` §2 (canonical schema) + §3 (three-segment body) + §4.1 (closed recommendation taxonomy) + the H4/H6 invariants from `rules/interactive-questions-sweep-matchers.md` (every option carries all three body segments; the `(Recommended)` label postfix bidirectionally binds the body `recommendation: recommended` value):

- `question:` `These items are still uncertain and could change the spec: <items, each with its current decision>. How should they be handled before handoff?`
- `header:` `End synthesis`
- `multiSelect:` `false`
- Option `Keep as decided (Recommended)`:
  - `rationale:` Each listed item keeps the decision already recorded for it; the spec goes to /plan-generate.
  - `recommendation:` recommended — cites class 6 observed-state: each listed item has a recorded decision with its evidence, so the user corrects only what is wrong.
  - `default-pointer:` no-default: user decision required (each listed item can change the result).
- Option `Change now`:
  - `rationale:` The user changes one or more listed items; the agent records the changes in PLAN-NOTES.md and re-runs Phases 4–6 on the affected parts before handoff.
  - `recommendation:` acceptable
  - `default-pointer:` no-default: user decision required.
- Option `Defer`:
  - `rationale:` User notes findings but defers resolution to a later cycle; agent appends `[Deferral — out-of-scope: <description>; tracking: <PLAN-NOTES.md or follow-up issue>]` per `rules/disclosure-ledger.md`.
  - `recommendation:` acceptable
  - `default-pointer:` no-default: user decision required.

The selection routes the post-synthesis flow: `Keep as decided` proceeds to G5 Manifest emission unchanged; `Change now` captures the user's changes at the synthesis record in PLAN-NOTES.md and re-runs Phases 4–6 on affected loci; `Defer` appends the deferral marker to the disclosure ledger and emits G5 with the deferral routed via the Manifest's `deferrals` field per `rules/disclosure-ledger.md`.
