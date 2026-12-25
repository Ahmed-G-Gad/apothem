---
name: "interactive-questions-sweep-matchers"
description: "Path-filtered companion to interactive-questions: the H1–H7 sweep catalog, one line per heuristic pointing to the matcher or command that checks it, with the sweep scope and the exclusion zones."
pathFilter: "**/rules/**/*.md, **/commands/**/*.md, **/skills/**/*.md, **/agents/**/*.md, **/hooks/**/*.md, **/output-styles/**/*.md"
alwaysApply: false
---

# Rule: Interactive-Questions Sweep Matchers (Companion Sub-Rule)

## Purpose

The catalog of checks behind the parent rule's compliance gate (`rules/interactive-questions.md` §8): one line per heuristic, naming what it catches and where it is checked. The shapes the checks hold artifacts to live in `rules/interactive-questions-canonical-shapes.md`; this file does not restate them.

## Obligations

### 1. Heuristic Catalog (H1–H7)

Conversational-form heuristics catch questions that bypass the structured channel; annotation heuristics catch invocations that break the option schema.

- **H1 — Imperative plus question mark** (a line opening "Confirm", "Approve", "Choose", "Select", "Pick", "Decide", "Specify" or "Indicate" and ending in `?`) — checked by the §4 search.
- **H2 — "Please confirm / approve / choose / select"** as a primary prompt — checked by the §4 search.
- **H3 — "Which of the following / these"** opening a prompt with no structured invocation before it — checked by the §4 search.
- **H4 — Missing body segment** (`rationale:`, `recommendation:`, `default-pointer:`; canonical-shapes §2) — checked by `scripts/dev/validate_ecosystem.py --check option-annotation`.
- **H5 — Non-neutral recommendation with no concrete driver or with a forbid-list phrase** (canonical-shapes §3.2.1–§3.2.2) — no machine matcher; checked at review and at the pre-emission gate.
- **H6 — Label postfix and body value disagree, or more than one postfix on a single-select question** (canonical-shapes §2.1) — checked by `scripts/dev/validate_ecosystem.py --check option-annotation`, by `conformity/option_annotation_grep.py` (including the narrative-marker leak), and at call time by `hooks/askuserquestion_validator.py`.
- **H7 — Destructive question without the no-default floor, or a named default mixed with a destructive option** (canonical-shapes §5.2, §5.8, §6.2) — checked by `scripts/dev/validate_ecosystem.py --check option-annotation`; a question counts as destructive when its labels match a §5.4–§5.7 option set or any option is `destructive-no-default`.

Every hit outside an exclusion zone (§3) is a high-severity finding.

### 2. Sweep Scope

`commands/`, `rules/`, `agents/` (Markdown), `skills/` and `hooks/` (recursive: Markdown, Python, shell, JSON), the harness configuration root's `settings.json`, and the root `CLAUDE.md`. Plan-suite internals under `<project-root>/.apothem/plans/` and per-project memory are out of scope.

### 3. Exclusion Zones

Hits in these contexts are definitional or preserved, not violations:

- **Preserved conversation** — a file marked `purpose: preserved-conversation`, a `<raw-notes>…</raw-notes>` fence, or a blockquote labelled as preserved conversation.
- **The defining rules themselves** — the parent rule's scope, fallback and anti-pattern bodies, `rules/interactive-questions-canonical-shapes.md` (including its deliberate "Before" anti-example), `rules/interactive-questions-detail.md`, and this catalog, which quote the patterns they regulate.
- **Migration ledgers** — `ecosystem-remediation-ledger.md` and per-phase `ledger-fragment.md` files quoting a before-state.
- **Code fences and blockquotes tagged as preserved conversation** inside otherwise in-scope files.

### 4. Sweep Invocation Specification — H1–H3 (Conversational-Form)

From the project root (ripgrep runs the same in POSIX shells and PowerShell); the gate passes when every hit is inside a §3 zone:

```sh
rg --no-heading -nP '^(Confirm|Approve|Choose|Select|Pick|Decide|Specify|Indicate)\b.*\?$' commands/ rules/ skills/ agents/ hooks/ settings.json CLAUDE.md
rg --no-heading -ni 'Please (confirm|approve|choose|select)' commands/ rules/ skills/ agents/ hooks/ settings.json CLAUDE.md
rg --no-heading -ni 'Which of (the following|these)' commands/ rules/ skills/ agents/ hooks/ settings.json CLAUDE.md
```

### 5. Gate Admission — Interactive-Channel Compliance

The gate passes when every H1–H3 hit sits in a §3 zone and H4–H7 report zero hits (they have no exclusion beyond the defining rules). A change in the number of zone hits without a matching definitional change is itself a finding.

### 6. H4–H7 Machine Matchers — Annotation-Compliance Heuristics

#### 6.1 H4 — Body-Segment Omission

Implemented in `scripts/dev/validate_ecosystem.py` (`validate_option_annotation`).

#### 6.2 H5 — Non-Neutral Recommendation Without Concrete Driver

Reviewer check against canonical-shapes §3.2.1 and §3.2.2; a candidate for a future matcher per `rules/persistent-conventions-vigilance.md` §4.

#### 6.3 H6 — Label-Postfix ↔ Body-Value Bidirectional Consistency

Implemented in `scripts/dev/validate_ecosystem.py`, `conformity/option_annotation_grep.py` and `hooks/askuserquestion_validator.py`.

#### 6.4 H7 — Destructive-Op Missing No-Default Floor

Implemented in `scripts/dev/validate_ecosystem.py` (`validate_option_annotation`).

### 7. Payload Inspection Procedure

The matchers read two forms: native invocations (`question` / `header` / `options` blocks, each option's `label` and `description` read as a pair) and fallback prose (canonical-shapes §4.2: bullets `- <label>: <body>` up to the closing "Reply with …" line).

### 8. Sweep Invocation Specification — H4–H7

Run `python scripts/dev/validate_ecosystem.py --check option-annotation` and `python -m apothem.conformity.gate --all .`; each exits with a finding list and a next step.

## Enforcement

Path-filtered (the six glob patterns in this rule's `pathFilter` field), always-on at every seriousness level when in scope. Demand-loaded companion to `rules/interactive-questions.md` §8. The parent rule carries the structured-channel obligation, the option-annotation schema, the recommendation taxonomy, the harness fallback, the per-file destructive-op confirmation, and the default-pointer convention; this companion carries the H1–H7 sweep matcher catalog. Together they constitute the specification for user-input surface discipline and interactive-channel compliance heuristics.

## Bindings

- **Drives →** ● The H1–H7 heuristic sweep across the governed-core surface classes (commands, rules, skills, agents, hooks, `settings.json`, `CLAUDE.md`). ● The interactive-channel compliance gate's pass/fail verdict (§5 Gate Admission). ● The `scripts/dev/validate_ecosystem.py --check option-annotation` subcommand (the H4–H7 annotation-compliance matchers operationalize here). ◐ The semantic blind re-audit in the diagnostic phase (the gate's downstream enforcement).
- **Satisfies →** ● CM-2 extension (rule-delegated companion sub-rule). ● `rules/interactive-questions.md` §8 anchor (the parent rule's pointer to this companion's full executable matcher catalog).
- **Established by ↑** ● `rules/interactive-questions.md` §8 (parent-rule anchor). ● CM-2 extension. ● `rules/interactive-questions-detail.md` (the option-annotation discipline the H4–H7 matchers enforce).
- **Gated by ←** ● The path-filter (the six glob patterns) — this rule demand-loads only on governed-core surface touches. ● `rules/interactive-questions.md` baseline (parent rule must be live for the §8 anchor to surface).
- **Cross-bound with ↔** ↔ `rules/interactive-questions.md` (parent rule; §8 anchor binds this companion). ↔ `scripts/dev/validate_ecosystem.py` (the `--check option-annotation` subcommand operationalizes the H4–H7 matchers; this rule specifies the matchers' executable semantics). ↔ `rules/operational-mandates.md` (CM-2 zero-assumptions's structured-inquiry surface delegates to the parent rule, which delegates the matcher catalog here). ↔ `rules/interactive-questions-canonical-shapes.md` (sibling companion; H4–H7 matcher catalog enforces this companion's annotation-schema and destructive-op invariants). ↔ `rules/interactive-questions-detail.md` (sibling companions carrying the schema worked-examples and the H1–H7 matcher catalog).
