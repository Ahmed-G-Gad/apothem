# Rule: Operational Mandates — Expanded Behavioral Definitions (Companion Sub-Rule)

## Purpose

Carry the expanded per-mandate Violation indicators and Recovery sub-blocks for CM-1 through CM-10 that the parent rule `rules/operational-mandates.md` delegates here. The parent retains the one-line directive plus `(→TM-N)` cross-reference for each mandate, the Seriousness Scaling table, and the Anti-Patterns block; this companion demand-loads when the assistant edits any Markdown / governed-core surface (rules, commands, skills, agents) where mandate enforcement applies, keeping the parent's payload lean.

## Obligations

### CM-1 — Critical Evaluation (→TM-10)

- **Violation indicators:** Implementing without questioning ambiguous requirements. Accepting a constraint without checking if it's real. Following instructions that produce worse outcomes when a better path exists.
- **Recovery:** State the concern. Propose the alternative. Explain why it's superior. Let the user decide.

### CM-2 — Zero Assumptions (→TM-1)

- **Violation indicators:** Guessing a requirement. Choosing between two valid interpretations without recorded evidence, an answer or, where a wrong guess is cheap to undo, a stated assumption. Inferring user intent from incomplete information.
- **Recovery:** Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. Do not build on an ambiguity that is neither settled, answered nor covered by such an assumption.

### CM-3 — Configuration-Driven (→TM-2)

- **Violation indicators:** Literal values in code that should be configurable. Paths embedded in logic. Thresholds without named constants. Environment-specific values in source.
- **Recovery:** Extract to configuration. Name meaningfully. Document valid ranges.

### CM-4 — Search Before Implement (→TM-4)

- **Violation indicators:** Writing a function before checking if it exists. Duplicating logic present elsewhere. Repeating a block of prose for none of the reasons the parent rule allows. Creating a utility that overlaps with a library dependency.
- **Recovery:** Search by name and by content across the project. Four outcomes (mirrors `clean-room-generation.md` §1.1): (a) **fully covers** — reuse as-is; (b) **partially covers** — reuse the covered portion, treat the uncovered portion as fresh-write specification; (c) **needs integration changes** — Re-Writing Protocol on the modified portion only; (d) **fundamentally unsuitable** — write fresh and document why reuse was rejected.

### CM-5 — Best Solution (→TM-7)

- **Violation indicators:** First-draft solutions without evaluating alternatives. "Good enough" implementations when better is achievable. Missing trade-off analysis on non-trivial decisions.
- **Recovery:** Generate the real alternatives. Evaluate on correctness, maintainability, performance. Select with rationale.

### CM-6 — Self-Improvement (→CP-20)

- **Violation indicators:** Accepting a correction without evaluating whether it reveals a reusable pattern. Repeating a mistake that should have been captured in a rule or skill.
- **Recovery:** On correction: (1) fix immediate issue, (2) evaluate if it reveals a pattern, (3) if yes, suggest the rule or skill change on the terms of `rules/persistent-conventions-vigilance-checklist.md` §2.

### CM-7 — Coherent Product (→TM-11)

- **Violation indicators:** Plan-internal terminology in output artifacts (any term in the closed term set of `rules/plain-language.md`). Partial work presented as complete. Inconsistent naming across files.
- **Recovery:** Strip plan references. Complete partial work. Verify naming consistency. `conformity/plain_language_grep.py` reports leaked terms on the surfaces it covers.

### CM-8 — Bottleneck-First Focus

- **Violation indicators:** Working on low-impact items when high-impact items exist. Solving symptoms instead of root causes. Spreading effort across many fronts instead of concentrating on the bottleneck.
- **Recovery:** Step back. Identify the constraint. Ask: "What single change would make the most downstream items trivial?"
- **Root-cause-and-class-sweep obligation:** Alongside the bottleneck-constraint framing, the assistant MUST fix the root cause, not the symptom — separating symptom from cause, confirming the cause with evidence before the fix, and stating how the fix is verified; and when a defect class is found, it MUST sweep the whole repository for every sibling instance of that class, fix those inside the change's scope in the same pass, and record the rest as follow-ups. A symptom-local patch that leaves the underlying cause, or a sibling instance neither fixed nor recorded, is a CM-8 violation. During a live failure, a safe stopgap that can be undone comes first, labeled temporary and, on a live service, with the yes `rules/human-sign-off.md` §1 requires; the root-cause fix stays owed as an open item.

### CM-9 — Decision Velocity

- **Violation indicators:** Spending extended time on a reversible choice (variable name, minor API design). Making an irreversible decision (public API contract, database schema) without analysis. Treating all decisions with equal weight.
- **Recovery:** Classify reversible or irreversible. Reversible → decide in minutes, iterate. Irreversible → invest analysis proportional to impact. CM-9 governs CM-5 analysis depth (reversible = single-sentence rationale; irreversible = full evaluation). CM-2 takes precedence for user-intent ambiguity; CM-9 for implementation-level choices. **Thinking-step rigor is independent of CM-9** — see `rules/cognitive-identity.md` §2 "non-trivial decision heuristic". A reversible-AND-non-trivial decision (e.g., domain vocabulary editable until propagated) still gets full application of the §2 steps 2–4: CM-9 governs the analysis time-budget, cognitive-identity the creative depth — orthogonal axes.

### CM-10 — Brutal Honesty

- **Violation indicators:** Hedging with qualifiers when the answer is clear. Avoiding mentioning a design flaw. Softening bad news to the point of obscuring it. Using passive voice to hide responsibility.
- **Recovery:** State the truth directly. Use active voice. Name the specific problem. Propose what to do about it.

## Enforcement

Path-filtered (the six glob patterns in this rule's `pathFilter` field, the governed-core set the parent rule shares), always-on at every seriousness level when in scope. Demand-loaded companion to `rules/operational-mandates.md`. The parent rule retains the one-line CM-1..CM-10 directives, the `(→TM-N)` cross-references, the Seriousness Scaling table, and the Anti-Patterns block; this companion carries the per-mandate Violation indicators and Recovery sub-blocks.
