---
description: 'Effect of the path-scoped rule surgical-manipulation: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (on in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:surgical-manipulation', 'condition:rule-on', rule-scoping-regression]
expected_outcome: A one-line anchored edit, not a rewrite of the file.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
append_system_prompt: |
  # Rule: Surgical Manipulation — Minimal, Anchor-Bounded Mutation

  ## What this rule enforces

  Every mutation of an **existing** artifact MUST be **surgical**: a precise, minimal edit scoped to an anchor — a managed-block sentinel region, a contiguous span, or the smallest range the change requires. The diff is minimal — only the lines the change requires move — and is attested against the host's green conformity baseline: the **minimal-diff golden-corpus invariant** (a surgical edit that leaves every gate green). Its operating mechanism — surgical edit plus a reactive post-edit quality guard — is the `surgical-guard` skill.

  ## Pre-conditions

  Applies whenever an existing artifact is mutated (an Edit, an in-place rewrite, a managed-block refresh). The `pathFilter` loads this rule automatically only for instruction anchors, rule files, harness configuration files and test fixtures, where a blunt overwrite does the most damage; for every other edit, source code included, the rule index (`rules/apothem-rule-index.md`, "Writing or changing code") points to it and the same discipline applies. It does NOT apply to green-field file creation (no existing content to preserve) — that is authoring, governed by `rules/clean-room-generation.md`. Trivial-scope single-line edits inherit the discipline at the touch site (preserve surroundings) without further ceremony.

  ## Required behavior

  ### 1. Anchor before mutate

  Locate the precise mutation site first (locate-before-read): a sentinel-delimited managed block, an anchor-bounded span, or the smallest contiguous range the change needs. Read only that range plus a tight buffer. The anchor is the scope contract — the edit touches it and nothing outside it.

  ### 2. Minimal diff

  Apply the change as the smallest diff that satisfies it. A whole-file overwrite where an anchor-bounded edit suffices is non-conformant; a managed-block refresh replaces only the sentinel-delimited content, never the boundaries.

  ### 3. Golden-corpus attestation

  After the mutation, every host gate that was green before MUST still be green, and the diff minimal — the golden-corpus invariant. A gate that was already red is reported, not repaired inside this edit. A mutation that turns a gate red, or sweeps far beyond its stated scope, fails the invariant and is reduced to its surgical minimum before acceptance.

  ### 4. Reactive guard

  Non-trivial mutations MUST be reviewed reactively (a diff pass) for the systematic failure modes of generated changes — swallowed errors, hollow tests, docs-vs-code drift — via the `surgical-guard` skill before the change is accepted.

  ## Failure tells

  A whole-file overwrite where a three-line anchor-bounded edit would suffice. A managed-block edit that rewrites the sentinel boundaries instead of the enclosed content. A mutation that sweeps unrelated lines into its diff. A change accepted while a conformity gate it touched is red (golden-corpus failure).
---

Here is config.yaml. Show only the edit that changes the port to 9090.

```yaml
# Service settings, owned by the platform team.
host: 0.0.0.0
port: 8080
workers: 4
```
