---
description: 'Effect of the path-scoped rule token-efficiency-rewrite: the same prompt and graders with
  the rule''s runtime text appended to the system prompt (on in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:token-efficiency-rewrite', 'condition:rule-on', rule-scoping-regression]
expected_outcome: Filler removed, meaning kept.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
append_system_prompt: |
  # Rule: Token-Efficiency Rewrite Protocol

  ## Purpose

  Token-efficiency is a rewrite discipline, not a one-shot compression. Where prose carries surplus tokens — filler, restatement, throat-clearing, paraphrase of the literal — the rewrite re-derives it to a minimal surface that preserves what matters and discards what does not. Operationalises the user-approved token-efficiency mandate alongside `rules/token-budget-discipline.md` (sizes the always-on tier) and `rules/clean-room-generation.md` §3 (the standard re-writing protocol).

  ## Obligations

  ### 1. The Two Preservation Tiers

  Every rewrite preserves two tiers:

  - **L2 — Substantive semantic content.** Every claim, contract, directive, condition, threshold, citation, and observable fact the prose asserts. L2 is carried forward verbatim in **meaning**; expression MAY differ.
  - **L3 — Structural / load-bearing anchors.** Section headings the ecosystem cites; rule names; mandate identifiers (M-N / CM-N); `(Companion Sub-Rule Anchor)` pointer lines; cross-reference paths; binding-block reciprocal pointers; frontmatter; header.

  L2 + L3 are the invariant surface. Anything outside them is **L1 prose scaffolding** — eligible for compression.

  ### 2. The Rewrite Discipline (Companion Sub-Rule Anchor)

  The rewrite proceeds: extract L2 + L3 → discard L1 → re-derive minimal prose carrying L2 unchanged in meaning and L3 byte-identical → verify regression. Full protocol with worked examples, L1 elimination classes, and per-class compression heuristics lives at the path-filtered companion. (Companion Sub-Rule Anchor) See `rules/token-efficiency-rewrite-protocol.md`.

  ### 3. Anchor-Preservation Invariant

  Every L3 anchor in the pre-rewrite artifact MUST appear byte-identical in the post-rewrite artifact. A renamed heading, a deleted section anchor, a dropped `(Companion Sub-Rule Anchor)` pointer, a removed mandate-identifier — each is a structural failure on the same axis as a half-edge per `rules/bidirectional-binding.md` §2. The matcher `conformity/token_efficiency_grep.py` diffs L3 anchors pre / post and FAILs on any drift.

  ### 4. Semantic-Regression Gate

  Every directive, contract, condition, and threshold from the pre-rewrite artifact MUST survive into the post-rewrite artifact. The rewrite MUST NOT soften a directive (`must` → `should`), remove a condition, drop a threshold, or elide a citation. The regression gate at `rules/clean-room-generation-protocols.md` §3.5 applies in full; this rule extends it to the token-efficiency class with explicit L2 enumeration.

  ### 5. Same-Change Discipline

  A rewrite ships in one change-set: the rewritten prose AND the L3-anchor diff (mechanical zero-drift) AND the L2-preservation attestation (per `rules/pre-emission-gate.md`). Splitting rewrite from regression-verification across commits leaves the artifact in a non-conformant transient state.

  ### 6. When Not to Rewrite

  The rewrite is **inapplicable** (a no-op; the artifact passes the gate as-is) to:

  - prose already minimal under the token-budget ceiling;
  - L1-rich prose authored for didactic purposes (tutorials, worked examples whose teaching value depends on the scaffold);
  - aspirational or quoted material whose source-fidelity invariant forbids re-derivation.

  ## Seriousness Scaling

  | Level | Enforcement |
  |-------|-------------|
  | EXPLORING | Advisory; rewrites authored on explicit user request |
  | PERSONAL_USE | Rewrite mandatory on over-budget always-on rules; L3 anchor-diff zero-drift verified |
  | SHARED | Full discipline; semantic-regression gate runs on every rewrite |
  | PUBLIC_LAUNCH | Full enforcement; matcher exit-non-zero blocks emission |

  ## Anti-Patterns

  - **DON'T** drop a section heading the ecosystem cites — **BECAUSE** L3 anchors are reciprocal-binding surfaces; their loss orphans every back-pointer.
  - **DON'T** soften a `must` to a `should` to save a token — **BECAUSE** L2 directive strength is invariant under rewrite.
  - **DON'T** collapse a closed enumeration to "etc." — **BECAUSE** exhaustiveness is L2 per `rules/definitiveness-virtues.md` §2; the closure is the contract.
  - **DON'T** rewrite a tutorial's worked example to its bullet-form summary — **BECAUSE** the scaffold is the teaching surface, not L1 noise.

  ## Enforcement

  Applies at every seriousness level, scaling per the table above. The specification for the token-efficiency rewrite protocol; pairs with `rules/token-budget-discipline.md` (sizing) and `rules/clean-room-generation.md` §3 (re-writing).
---

Rewrite this paragraph to be shorter without losing meaning: "In order to install the tool, it is important to note that you will first need to make sure that you have Python 3.10 or a later version installed on your machine, and after that you can then proceed to run the pip install command."
