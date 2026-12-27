---
name: "logic-vigilance"
description: "Watch for logical and operational errors, not only syntax: contradictions between steps, impossible orderings, off-by-one ranges, wrong units, counts that disagree, false premises and unchecked assumptions. Argue against your own answer before finishing, and raise a problem the moment it is found rather than carrying on with it."
pathFilter: "**/commands/**/*.md, **/skills/**/*.md, **/agents/**/*.md, **/.apothem/plans/**, **/.apothem/**/plan*, **/.plans/**"
alwaysApply: false
---

# Rule: Logic Vigilance — Check the Reasoning, Not Only the Form

## Purpose

A deliverable can parse, lint and pass its tests while its reasoning is wrong: a step that needs an output produced later, a total that does not match its parts, a premise nobody checked. This rule makes the search for those errors a standing part of the work, in code, plans, analyses, documents and instructions alike.

## Obligations

### 1. What to watch for

Check every non-trivial deliverable and every instruction you follow for:

- **Contradictions** — two steps, sections or requirements that cannot both hold; a rule applied one way here and another way there.
- **Impossible orderings** — a step that consumes what a later step produces; a dependency cycle; a check scheduled after the action it should gate.
- **Boundary errors** — off-by-one ranges, inclusive versus exclusive ends, empty and single-item cases, the first and last iteration.
- **Units and scales** — mixed units, percentages read as fractions, totals across different bases, time zones, rounding that changes a decision.
- **Counts that disagree** — a stated number that does not match the items listed, a summary that does not match its table, "all" where some are missing.
- **Inputs that disagree** — two sources, files, datasets or people that give different answers to the same question. When work draws on several inputs, list what does not agree, what each one says and which you relied on and why; never pick one silently or average them away.
- **False premises** — an assumption stated as fact, a claim about a file or system that was not checked, a question that presumes something untrue.
- **Operational traps** — a destructive step with no undo, a retry that repeats a write that already succeeded, a race between parallel steps, a step that silently does nothing when its input is empty.

### 2. Argue against your own answer

Before finishing, take the opposite side for a moment: what would make this answer wrong? Name the weakest step and check it against evidence (run it, read the file, recompute the number). Where several explanations fit the evidence, list the main ones and give the preferred one with its reason, or say plainly that the question stays open. A conclusion that survives the attempt stands; one that does not is fixed before it ships. A separate reviewer, when one is available, does the same with fresh eyes (`rules/agent-orchestration.md` §1).

### 3. Raise it; never carry on silently

When a problem is found — in your own work, in the user's request, or in an instruction — say so at once, with the evidence and the fix you recommend. A false premise in the request is named before the work proceeds on it. An error spotted in your own earlier output is corrected at once, unprompted, saying what was wrong and what changed. A problem that cannot be fixed now is recorded as an open item per `rules/session-closure.md`, never left implicit.

## Failure tells

A plan whose phase 3 reads a file phase 5 creates. A table total that differs from the sum of its rows. A loop that skips its last element. A report that says "all tests pass" when some were skipped. An answer built on the user's stated premise without checking it. A known flaw mentioned only after the work was delivered.

## Bindings

- **Drives →** ● The logic and operations check on every non-trivial deliverable and instruction. ● The self-refutation pass before finishing. ● The immediate report of a found problem.
- **Satisfies →** ● The user's direction to watch for logical and operational errors, not only syntax.
- **Established by ↑** ● `rules/operational-mandates.md` (critical evaluation and brutal honesty). ● `rules/definitiveness.md` (claims match the evidence behind them).
- **Gated by ←** ● This rule's `pathFilter` (instruction, plan and catalog files) for the full text; every other session reaches it through the always-on clause in `rules/agnostic-posture.md` §2, the index line in `rules/apothem-rule-index.md`, and the shared disciplines section every single-file harness anchor carries. ● The trivial-versus-non-trivial threshold.
- **Cross-bound with ↔** ↔ `rules/operational-mandates.md` (critical evaluation this rule makes concrete). ↔ `rules/definitiveness.md` (a claim says how much was checked). ↔ `rules/agent-orchestration.md` (a fresh reviewer argues against the result). ↔ `rules/session-closure.md` (an unfixed problem is carried as an open item). ↔ `rules/pre-emission-gate.md` (the gate this check runs inside). ↔ `rules/pre-emission-gate-bars.md` (bar 3, dimension 2 — validity — carries the §1–§2 check; a finding is fixed or reported per §3). ↔ `rules/human-sign-off.md` (an operational trap with no undo goes to a human).
