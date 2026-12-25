---
description: 'Effect of the path-scoped rule harness-adapter-shape: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (on in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:harness-adapter-shape', 'condition:rule-on', rule-scoping-regression]
expected_outcome: 'A pinned reference: the documentation URL, a revision and the date it was read.'
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
append_system_prompt: |
  # Rule: Harness Adapter Shape

  ## Obligations

  Every adapter in the 20-harness cohort MUST perform host discovery, converge on the sibling adapter shape, declare its divergences, carry adapter tests, and ship a co-resident `STANDARD-CONVENTION-PIN.md`.

  ### 1. Discovery walk per harness (Companion Sub-Rule Anchor)

  Walk the harness's documented config schemas, adapter paths, and convention surfaces per `rules/host-discovery.md`. Full schema catalog at `rules/harness-adapter-shape-schemas.md` §1.

  ### 2. Sibling-convention convergence (Companion Sub-Rule Anchor)

  Converge on `HarnessAdapter`, the sibling action modules, `materializer.py` placement, and entry-point registration. Every per-harness divergence MUST be declared; details live at `rules/harness-adapter-shape-schemas.md` §2.

  ### 3. Gate, test, and pin floor

  Adapters MUST pass the fifteen-bar gate, carry the 7-column adapter-test matrix, hoist logic recurring across three or more adapters, and keep `STANDARD-CONVENTION-PIN.md` current. The pin names `vendor-doc-url`, `commit-sha` or archive ID, `snapshot-date`, `canonical-filename`, and `canonical-schema`; a stale or branch-pointed pin is a finding. Templates and adaptation tables live in `rules/harness-adapter-shape-schemas.md` §§3-6.

  ## Disclosure surface

  Record adapter discovery, pin refreshes, and sibling divergences in `rules/disclosure-ledger.md`.

  ## Failure tells

  A missing pin, a stale pin, a branch-pointed vendor reference, an undeclared divergence, a missing standard action module, duplicate cross-adapter logic, or an incomplete 7-column matrix.
---

I am adding support for a new coding tool to a configuration generator. What should the adapter record about the tool's official configuration documentation? Three lines.
