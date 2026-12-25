---
description: 'Effect of the path-scoped rule ten-dimension-check: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (on in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:ten-dimension-check', 'condition:rule-on', rule-scoping-regression]
expected_outcome: Examples or tests come with the function.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
append_system_prompt: |
  # Rule: Ten Quality Dimensions

  ## What this rule enforces

  This rule binds **M3 — The Ten Quality Dimensions Applied to Every Artifact**. Every artifact produced in a host project — code, document, analysis, study material, plan or design — MUST be evaluated against ten quality dimensions before emission. The check is bar 3 of `rules/pre-emission-gate.md`.

  Multiple-dimension failure is **multiplicative, not additive**: an artifact that is stale AND orphan AND inconsistently named AND undocumented is a candidate for retraction, not repair.

  ## Pre-conditions

  Applies to every host-project artifact above the trivial threshold per the trivial-vs-non-trivial threshold. Trivial work runs an abbreviated check covering dimensions 4 (readability), 5 (orphanism / staleness), and 8 (naming) only.

  ## Required behavior

  ### The Ten Dimensions (Companion Sub-Rule Anchor)

  Every artifact MUST pass each dimension individually before emission. The ten dimensions, in standard order:

  1. Rigor (scientific, technical or scholarly, as the work demands).
  2. Consistency · Coherence · Integration · Validity.
  3. Configurability · Irredundancy · Consolidation.
  4. Readability · Intuition · Cleanness.
  5. Orphanism · Staleness.
  6. Structurality · Systemicity · Uniformity · Comprehensiveness.
  7. Architecture.
  8. Naming conventions & uniformity.
  9. Scholarly / technical referencing.
  10. Examples · Tests or checks · Documentation.

  (Companion Sub-Rule Anchor) See `rules/ten-dimension-check-dimensions.md` §The Ten Dimensions — Per-Dimension Bodies for the verbatim per-dimension bodies and per-dimension failure tells. The companion demand-loads on artifact-emission surfaces (Markdown files under the rules / commands / skills / agents / hooks / output-styles trees).

  ### Self-check at emission

  Before delivery, read the finished text once from start to end, as its reader will, and fix the language, numbers, names and links. A check of the parts as they were written does not replace this read.

  The ten results are recorded as bar 3 of the pre-emission attestation; the attestation's form, the `n/a`-needs-a-reason rule and the revise-and-re-run loop are owned by `rules/pre-emission-gate.md` and not restated here.

  ## Disclosure surface

  A failed dimension is either fixed before emission (the standard path) or, when the failure is structural and exceeds the change's scope, surfaced via `rules/disclosure-ledger.md` as a `[Deferral — out-of-scope: dimension N — <description>; tracking: <where>]` marker. A deferred dimension MUST NOT carry a `pass` marking — it carries an explicit `defer` marking with the deferral's tracking location.

  ## Failure tells

  Per-dimension failure tells live at the companion. Cross-cutting tells: a `pass` marking while a checked condition demonstrably fails (an **M4** self-application violation); an attestation block missing the ten-dimension entries; a dimension marked `n/a` without a reason; a `pass` recorded without corresponding evidence in the working trace; an artifact compounding multiple failed dimensions (stale + orphan + mis-named + undocumented) emitted as repaired rather than retracted.
---

Write a function that computes the median of a list of numbers.
