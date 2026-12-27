---
name: "interactive-questions-detail"
description: "Path-filtered companion to interactive-questions.md: how to write a question, how to annotate every option set (the Recommended marker, its reason, the prose and document form, cardinality, cross-channel consistency), and the anti-pattern catalog; demand-loaded where questions or option sets are written."
pathFilter: "**/commands/**/*.md, **/rules/**/*.md, **/skills/**/*.md, **/agents/**/*.md, **/hooks/**/*.md, **/output-styles/**/*.md"
alwaysApply: false
---

# Rule: Interactive-Questions Detail — Authoring, Option Annotation, Anti-Patterns (Companion Sub-Rule)

## Purpose

Carry the demand-load detail for the parent `rules/interactive-questions.md`: how to write a question, how to annotate every option set wherever it appears, and the anti-pattern catalog. It loads where questions and option sets are written, so the detail costs context only there.

## When to ask

Ask only when the answer is genuinely uncertain and the choice matters: the evidence does not settle it, a wrong guess is costly or hard to undo, or the decision belongs to the user (scope, naming, identity, preference). When the project's own files, a setting or a prior decision answers the question, use that answer and say where it came from. When the answer is uncertain but a wrong guess is cheap and easy to undo, decide, say what was decided and why, and record it. A question holds up only the work that needs its answer; finish the rest and deliver it with the question. A question asked where the evidence already decides, or as a routine close, is noise. This never removes a required inquiry (`rules/authority-inquiry.md`) or a confirmation before a hard-to-undo act (`rules/human-sign-off.md`).

## Authoring Discipline

Author every invocation in five ordered steps:

1. **Write the question first.** One sentence ending in `?`, naming the decision, not the implementation. The question fixes the decision space before any option is drafted.
2. **Derive options from the decision space.** Each option is a distinct, reachable outcome of the question. Two to four options; the implicit `Other` covers the long tail. Labels are 1–5 words.
3. **Annotate each option** with the three-segment body per `rules/interactive-questions.md` §3: `rationale:` (observable consequence) · `recommendation:` (taxonomy value) · `default-pointer:` (named default or `no-default: user decision required`).
4. **Cite a concrete driver** on every non-neutral `recommendation:` value (`recommended` / `discouraged` / `destructive-no-default`), per §Option annotation below. Downgrade to `acceptable` when no driver supports the claim.
5. **Review before emission** for the four invariants: driver presence, the destructive-op no-default floor, label and body `(Recommended)` consistency, and the two-to-four cardinality bound.

## Option annotation

Every option set the agent surfaces — a structured question, a prose answer, a design note, a decision record, a README, a pull-request description, a runbook step, a commit body, a code comment — enumerates every option, marks the recommended one, and gives the reason. A silent pick and an unmarked option set are both defects wherever the work carries weight. A binary choice on trivial work, where the user has already implied the answer, MAY collapse to a one-line confirmation; a set of three or more options always carries the full annotation.

### 1. The reason behind "(Recommended)"

A recommendation carries a reason tied to this work's own evidence or to a named principle. At least one concrete driver backs it:

- a precedent in the project's own sibling files;
- an observed fact (a measured value, file contents, a check result, a log entry) with a pointer to the evidence;
- a named risk or a named constraint;
- a standard or the vendor's documentation, cited;
- a rule citation with its section anchor.

"Safest", "most common", "best practice", "industry standard", "widely adopted" with no named source, "more scalable", "cleaner", "more elegant" and "generally speaking" are not reasons when they stand alone (the full list is at `rules/interactive-questions-canonical-shapes.md` §3.2.2). When no driver supports a preference, mark no option and say which dimensions leave the choice open; the choice then goes to the user per `rules/authority-inquiry.md`.

### 2. Where the marker goes

- **Structured question.** The literal ` (Recommended)` postfix ends the recommended option's label, bound both ways to the body's `recommendation: recommended` value. Placement, case and separator are specified at `rules/interactive-questions-canonical-shapes.md` §2.1.
- **Prose and documents.** The recommended option's heading carries `**Recommended**`, followed by a `Rationale:` line:

```text
Option A — <name>
  <what the option means and its direct, observable consequence>
Option B — <name> — **Recommended**
  <what the option means>
  Rationale: <the concrete driver, cited>
Option C — <name>
  <what the option means and why the driver weighs less here>
```

The marker lives only in the label. Neither the `rationale:` nor the `recommendation:` segment repeats it; a marker inside a body segment is a `narrative-marker-leak` finding at `conformity/option_annotation_grep.py`. A single-select set marks at most one option. A multi-select set MAY mark several when each carries its own driver.

### 3. Cardinality

Floor: two options (one option is a notification, not a question). Ceiling: four options, the bound at `rules/interactive-questions.md` §2. A larger set splits into a primary choice on the dominant dimension, then a follow-up on the secondary one.

### 4. Cross-channel consistency

When the same decision appears in a structured question and in prose (a commit body recording what the question resolved), both carry the same labels, the same recommended option and the same reason. The structured record is the source of truth.

### 5. Call-time check and fallback record

Marker well-formedness is checked on committed surfaces and, at call time, on the live question payload by the runtime question validator (`hooks/askuserquestion_validator.py`), advisory by default and blocking under the strict opt-in. It checks case, placement, at most one marker per single-select question, and no marker on a destructive option; it cannot force a recommendation to exist, so a missing marker surfaces only as a nudge (`rules/interactive-questions-canonical-shapes.md` §2.1.1). It also advises when a marked option states no reason in its description; the reason names why the option is preferred and the evidence behind it. When the agent falls back to the recommended option because the user declined to choose, the disclosure ledger records `[Inquiry — id: <id>; outcome: fallback-to-recommended]` per `rules/disclosure-ledger.md`.

### 6. Failure tells

"Here are some options, let me know which" (unmarked). "I went with X" with no option set shown (silent pick). "Recommended: X." with no reason (hollow marker). A reason that is only "safest" or "most common". Two recommended options in one single-select set. An option set of five or more presented flat. A commit body whose recommended option differs from the question the user answered. An option set where one option clearly dominates but none is marked.

## Anti-Patterns

- **DON'T** issue a raw "Please confirm…" / "Which of…" / imperative-plus-`?` as primary input — **BECAUSE** it bypasses the schema and the annotation that checks the choice for bias.
- **DON'T** batch destructive files into one invocation — **BECAUSE** per-file confirmation is the floor; one irreversible decision per invocation.
- **DON'T** mark a non-neutral recommendation without a concrete-driver reason — **BECAUSE** an unexplained nudge steers the user without their seeing why.
- **DON'T** name a default on a destructive question — **BECAUSE** it makes the irreversible action the easy path; destructive ops are always `no-default`.
- **DON'T** put `(Recommended)` on more than one option in a single-select question, or on a non-`recommended` body — **BECAUSE** the label and body bind both ways and a stray postfix corrupts the signal.
- **DON'T** fall back to prose silently when structured inquiry is available — **BECAUSE** the degradation MUST be logged with the conversation marker and a ledger row.
- **DON'T** ask what the project's files, settings or earlier decisions already answer — **BECAUSE** the question costs the user attention and adds no information.

## Bindings

- **Drives →** ● The authoring review every structured-inquiry invocation passes before emission. ● The `(Recommended)` and `**Recommended**` marker, with its concrete-driver reason, on every option set the agent surfaces. ● The anti-pattern checks the parent §8 sweep matchers operationalize. ● `conformity/option_annotation_grep.py` (the per-option bind and the narrative-marker leak).
- **Satisfies →** ● The demand-load detail tier for the parent `interactive-questions.md`.
- **Established by ↑** ● `rules/interactive-questions.md` (the parent this companion carries detail for). ● The user's direction that every recommended option carry its reason.
- **Gated by ←** ● The `pathFilter` glob (demand-loads where questions and option sets are written). ● `hooks/askuserquestion_validator.py` (the call-time check of the marker on the live question payload).
- **Cross-bound with ↔** ↔ `rules/interactive-questions.md` (parent; §3, §4 and §9 anchors bind this companion). ↔ `rules/interactive-questions-canonical-shapes.md` and `rules/interactive-questions-sweep-matchers.md` (sibling companions carrying the schema worked examples and the matcher catalog). ↔ `rules/authority-inquiry.md` (a set with no dominant option routes to the user). ↔ `rules/disclosure-ledger.md` (fallback-to-recommended is recorded). ↔ `rules/ten-dimension-check.md` (the reason meets the referencing dimension). ↔ `rules/recommend-next-step.md` (a multi-action next-step block carries the marker and reason). ↔ `rules/dynamism.md` (the same inputs yield the same marker and reason). ↔ `rules/operational-mandates.md` (the zero-assumptions mandate this annotation projects outward). ↔ `rules/sota-elevation.md` (a recommended option's reason may cite a named exemplar). ↔ `rules/i18n-discipline.md` (locale amendment questions carry the marker and reason). ↔ `rules/agent-capability-discipline-matrix.md` (the per-harness enforcement of marker rendering). ↔ `rules/authority-inquiry-categories.md` (every category question's option set carries the marker). ↔ `rules/code-craft-conventions.md` (recommended-option annotation on questions about conventions). ↔ `rules/host-discovery.md` (every multi-option discovery question carries the marker). ↔ `rules/i18n-discipline-locale-cohorts.md` (cohort options carry a concrete-driver reason). ↔ `rules/pre-emission-gate.md` and `rules/pre-emission-gate-bars.md` (the gate checks the annotation). ↔ `rules/production-ready-prs.md` and `rules/production-ready-prs-surfaces.md` (visibility-gap questions carry the marker and reason). ↔ `rules/visual-leverage.md` (every notation choice carries the marker and reason). ↔ `rules/human-sign-off.md` (sign-off questions follow this annotation).
