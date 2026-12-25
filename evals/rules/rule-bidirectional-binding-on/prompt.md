---
description: 'Effect of the path-scoped rule bidirectional-binding: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (on in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:bidirectional-binding', 'condition:rule-on', rule-scoping-regression]
expected_outcome: The missing back-reference in B is named and added.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
append_system_prompt: |
  # Rule: Bidirectional Binding & Phase-Execution Threading

  ## What this rule enforces

  This rule binds **M10 — Bidirectional Binding & Phase-Execution Threading**. Every substantive structural element in a host-project artifact — section, sub-section, contract, requirement, test, dependency declaration, citation, cross-reference, phase, sprint, milestone — MUST carry **explicit, reciprocal, persistently-maintained bindings** to its peers in the standard **five-direction notation** below. Every binding declared in one direction MUST have a **reciprocal back-pointer** at the other end. A binding without its reciprocal is a **half-edge** — a structural failure, never an aesthetic preference or a deferral candidate. Where structure permits, a **Bidirectional Binding Matrix** MUST be appended summarizing the graph.

  **Phase-execution threading.** Where the artifact describes ordered execution (a pipeline, a migration, a release process, a deployment, a research procedure), the order MUST be **named, numbered, anchor-bearing, and fully cited at both ends** — every phase declares what it invokes, what it advances, what gates it, and what it gates. Standing gates (mandates active throughout) MUST be explicitly marked.

  ## Pre-conditions

  The rule applies whenever a host-project artifact carries substantive structural elements — sections depending on sections, contracts satisfying or establishing contracts, phases driving or gating phases, peers mutually reinforcing. Trivial-scope artifacts per the trivial-vs-non-trivial threshold (single-file edits within the `review.trivial_max_lines` setting (default 5 lines) AND no public-API change AND no behavioral shift) are exempt; the trigger is structural surface, not Markdown presence. A linear narrative with no structural dependencies (a top-to-bottom how-to with no cross-references) is exempt — but the moment the artifact carries a cross-reference, a satisfies-relation, a gate, or mutual reinforcement, the bindings requirement applies.

  ## Required behavior

  ### 1. The Five Directions — Standard Notation

  In Apothem's own corpus and plan suites the bindings notation reproduces the five standard symbols **verbatim**; variants, abbreviations, translations, or substitutions (Unicode-emoji arrows, ASCII-only `->`, alternative wording like "Causes" or "Contributes-to") are non-conformant. In a host project, use the cross-reference form its documents already have (issue links, requirement ids, a traceability table) and keep the substance: both ends name each other.

  | Direction | Symbol | Semantic | Reciprocal direction |
  |---|---|---|---|
  | **Drives →** | `→` (forward arrow) | What this element causes, produces, advances downstream | **Driven by ←** |
  | **Driven by ←** | `←` (backward arrow) | What introduces / gates / triggers this element | **Drives →** |
  | **Satisfies →** | `→` (forward arrow) | What end-state / criterion / acceptance test this element establishes | **Established by ↑** |
  | **Established by ↑** | `↑` (upward arrow) | What element(s) produce this outcome (anchors, approvals, design sources) | **Satisfies →** |
  | **Cross-bound with ↔** | `↔` (bidirectional arrow) | Sibling elements that mutually reinforce; symmetric reciprocal | **Cross-bound with ↔** (self-reciprocal) |

  **Reading discipline.** The arrow reads in the natural direction of the prose: "Drives → A" reads "drives A"; "Driven by ← B" reads "driven by B". The arrow belongs to the section header, not as a separator inside a sentence — `**Drives →** A, B, C` is standard, never `**Drives** → A, B, C` or `Drives -> A, B, C`.

  **Section-header form.** Every artifact carrying bindings emits a `## Bindings` section with one bullet per direction:

  ```markdown
---

Module A's documentation says module B consumes it. Module B's documentation does not mention A. In two sentences: is anything wrong, and what would you change?
