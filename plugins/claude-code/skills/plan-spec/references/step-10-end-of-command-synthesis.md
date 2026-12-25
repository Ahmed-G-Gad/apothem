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
  - `rationale:` Operator notes findings but defers resolution to a later cycle; agent appends `[Deferral — out-of-scope: <description>; tracking: <PLAN-NOTES.md or follow-up issue>]` per `rules/disclosure-ledger.md`.
  - `recommendation:` acceptable
  - `default-pointer:` no-default: user decision required.

The selection routes the post-synthesis flow: `Keep as decided` proceeds to G5 Manifest emission unchanged; `Change now` captures the user's changes at the synthesis record in PLAN-NOTES.md and re-runs Phases 4–6 on affected loci; `Defer` appends the deferral marker to the disclosure ledger and emits G5 with the deferral routed via the Manifest's `deferrals` field per `rules/disclosure-ledger.md`.
