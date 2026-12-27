---
name: "interactive-questions-canonical-shapes"
description: "Path-filtered companion to interactive-questions: a worked example per question shape, the three-segment option schema and label postfix, the recommendation taxonomy and its drivers, the fallback shape, the destructive-operation option sets and the default-pointer convention."
pathFilter: "**/commands/**/*.md, **/rules/**/*.md, **/skills/**/*.md, **/agents/**/*.md, **/hooks/**/*.md"
alwaysApply: false
---

# Rule: Interactive-Questions Shapes (Companion Sub-Rule)

## Purpose

The exact shapes, with one worked example each, for `rules/interactive-questions.md`. The parent owns the obligation to ask and the shape table; `rules/interactive-questions-detail.md` owns when to ask and why an option is recommended. Downstream artifacts copy the fenced blocks here as templates.

## Obligations

### 1. Worked Examples

#### 1.1 Worked Example — Single-Select

Three mutually exclusive outcomes; the user's pick is the only gate on promotion.

```yaml
question:     Is the consolidated draft ready to promote, or should it iterate further?
header:       Draft
multiSelect:  false
options:
  - label:    Accept (Recommended)
    description:
      rationale:         Promotion writes the draft to its versioned output path.
      recommendation:    recommended — the review summary shows zero open unknowns and zero contradictions.
      default-pointer:   Accept — safe because the output path is versioned and the draft can be regenerated.
  - label:    Iterate
    description:
      rationale:         Named sections get a targeted revision; the rest is kept.
      recommendation:    acceptable
      default-pointer:   Accept — the review flags no section as weak.
  - label:    Reject
    description:
      rationale:         Restart from the raw input.
      recommendation:    discouraged — the review reports more than half the input captured, so iteration is viable.
      default-pointer:   Accept — the review does not indicate an unsalvageable draft.
```

#### 1.2 Worked Example — Multi-Select

Several options may carry the postfix; the label/body bind holds per option. With no agreed default subset, every option carries `default-pointer: no-default: user decision required`; with one, every option names it.

```yaml
question:     Which optional components should ship with this release?
header:       Components
multiSelect:  true
options:
  - label:    Migration helper (Recommended)
    description:
      rationale:         Automates schema upgrades for long-running deployments.
      recommendation:    recommended — 40% of active deployments still run the old schema per the deployment report.
      default-pointer:   no-default: user decision required
  - label:    Metrics exporter
    description:
      rationale:         Exposes runtime metrics; useful only where a metrics sink exists.
      recommendation:    acceptable
      default-pointer:   no-default: user decision required
```

### 2. Three-Segment Option Annotation — Full Schema

Every option's description holds exactly three segments, in order:

1. **rationale:** one sentence — what the option does and its direct, observable effect.
2. **recommendation:** one §3.1 value, with a concrete-driver why-clause when non-neutral (§3.2): `recommended` (advised), `acceptable` (pick freely), `discouraged` (valid but inferior here), `destructive-no-default` (irreversible; no default).
3. **default-pointer:** the safe default with its reason, or exactly `no-default: user decision required` (§6). Destructive operations always use the no-default form.

#### 2.1 Label Postfix Convention — Formal Specification

| Rule | Specification |
|------|---------------|
| Postfix string | Literal `(Recommended)`, capital R, matching the native tool's own convention. No abbreviations (`(Rec)`), variants (`(recommended)`, `[Recommended]`) or translation. |
| Separator and placement | Exactly one space before it, at the end of the `label`, nothing after it. `Accept (Recommended)` is compliant; `Accept(Recommended)` is not. |
| Bidirectional bind | The label carries the postfix if and only if the body value is exactly `recommended`. |
| Cardinality | `multiSelect: false`: at most one postfix. `multiSelect: true`: one per independently recommended option. Zero postfixes is compliant when no option dominates. |
| Label-only | The marker (and the prose `**Recommended**`) never appears in a body segment; a marker inside the body is a `narrative-marker-leak` that `conformity/option_annotation_grep.py` flags. |
| Destructive options | Never carry the postfix (§5.8). |

##### 2.1.1 Runtime Call-Time Validator

`hooks/askuserquestion_validator.py` checks the live question at call time against §2.1, with the marker forms of `conformity/option_annotation_grep.py`. **Well-formedness** findings — wrong case or brackets, a marker on a destructive label, two markers on a single-select question — are advisory and block only under the strict opt-in (`APOTHEM_CONFORMITY_STRICT=1` or `--strict`). An unmarked single-select question with two or more options gets an advisory **nudge**, never a block. The validator fails open.

#### 2.2 Invariants — Failure Modes

High-severity sweep findings (`rules/interactive-questions-sweep-matchers.md`): a missing body segment (H4); a postfix and body value out of step, or two postfixes on a single-select question (H6); a non-neutral recommendation without a driver (H5, §3.2); a destructive operation without the no-default floor (H7, §5.2).

#### 2.3 Worked Examples — Anchor

§1.1 and §1.2 are the schema examples; §4.2 is the fallback form; §6.4 is the destructive form; §5.9 is the guard form.

### 3. Recommendation Taxonomy

#### 3.1 Closed Four-Value Set

`{recommended, acceptable, discouraged, destructive-no-default}`. Every `recommendation:` resolves to exactly one.

#### 3.2 Concrete-Driver Citation Requirement

Every non-neutral value (`recommended`, `discouraged`, `destructive-no-default`) cites at least one concrete driver; `acceptable` needs none.

##### 3.2.1 Driver Taxonomy

1. **Locked decision** — a resolved decision by its identifier (a decision-log row, a review outcome).
2. **Named risk** — a cataloged risk by its identifier.
3. **Named constraint** — an invariant, compliance requirement or service-level clause by its identifier.
4. **Open-question posture** — a deferred decision by its identifier and state.
5. **Rule citation** — a rule path plus the section anchor that states the binding clause.
6. **Observed state** — a measured fact (metric, file contents, gate result, log entry) with a pointer that reproduces it.

More than three drivers signals an underdetermined call: `acceptable` in disguise.

##### 3.2.2 Vague-Rationale Forbid List

Never a sole justification: opinion without measurement ("better", "safer", "faster"); consensus without a named source ("industry standard", "best practice"); quality claims without a metric ("more scalable", "more maintainable", "more robust"); aesthetic claims without a convention ("cleaner", "more idiomatic"); concessive hedges ("generally speaking", "in most cases", "usually"). "Safer, generally speaking" is not a driver; "rollback is trivial because the prior file is kept" is.

##### 3.2.3 Downgrade Path

With no concrete driver, downgrade to `acceptable`, drop the postfix, and make the rationale neutral. Downgrading is the safe default when evidence is thin.

##### 3.2.4 Worked Example — Before / After

```yaml
# Before (non-compliant): "safer and cleaner" is on the forbid list
- label:    Rewrite from scratch (Recommended)
  description:
    rationale:         A rewrite removes accumulated defects.
    recommendation:    recommended — this is safer and cleaner.
    default-pointer:   Rewrite from scratch — the cleaner option.
# After (compliant): an observed-state fact plus a rule citation
- label:    Rewrite from scratch (Recommended)
  description:
    rationale:         A rewrite removes accumulated defects.
    recommendation:    recommended — 14 untracked TODO markers and 6 unreachable branches in the dependency graph; `rules/clean-room-generation.md` §3 asks for quality elevation.
    default-pointer:   Rewrite from scratch — the measured defect density supports it.
```

##### 3.2.5 Mitigation Anchor

Drivers give the user reasons to weigh; H5 flags a non-neutral value with no §3.2.1 driver or with a §3.2.2 phrase.

#### 3.3 Extension Protocol

A fifth value needs a documented reason the four cannot capture, a §3.1 entry and matching sweep updates; ad-hoc values are non-compliant.

### 4. Harness Fallback — Full Specification

When the harness offers structured inquiry neither directly nor through deferred-tool discovery, structured prose replaces it.

#### 4.1 Detection Logic

Fallback fires only when the pre-flight probe record shows `direct-surface-outcome = absent` and `deferred-resolution-outcome ∈ {absent, not-applicable}`; otherwise the tool stays. Cite the probe record; do not re-infer. A user's statement that the harness lacks the tool has the same effect.

#### 4.2 Fallback Prose Shape

A one-sentence question ending in `?`; a header of at most 12 characters on its own line; one option per line as `- <label>: <three-segment body>`; then `Reply with the label of your choice.` (multi-select: `Reply with the labels of your choices, comma-separated.`). Postfixes and bodies carry over; destructive fallbacks use the §5 sets, the §5.2 floor and the single-label line.

```text
[FALLBACK — structured-inquiry channel unavailable]

Is the consolidated draft ready to promote, or should it iterate further?

Draft

- Accept (Recommended): rationale: Promotion writes the draft to its versioned output path. recommendation: recommended — the review shows zero open unknowns. default-pointer: Accept — the output path is versioned.
- Iterate: rationale: Named sections get a targeted revision. recommendation: acceptable. default-pointer: Accept — no section is flagged weak.

Reply with the label of your choice.
```

The H4–H7 matchers sweep the fallback form too; it is not an exemption.

#### 4.3 Explicit-Flag Mandate

Every fallback emits both the literal line `[FALLBACK — structured-inquiry channel unavailable]` right before the prompt and one `fallback-invocations` row in the session's remediation ledger with `timestamp` (ISO 8601 UTC), `surface-id` (or `adhoc-<short-uuid>`), `detection-outcome`, `question-text`, `options-labels`, `multiSelect` and `probe-record-path`. Either without the other is a high-severity violation.

#### 4.4 Invariant — Fallback Is the Sole Permitted Free-Form Prompt

Outside §4.1's condition, a free-form prose question as primary input is a violation (H1–H3); the §4.2 shape with its §4.3 marker is the only exception.

### 5. Per-File Destructive-Op Confirmation — Option Sets

Every destructive operation that needs a person's yes (`rules/human-sign-off.md` §1) asks per file, with no batching, unless the user's request already named that file.

#### 5.1 Option Set

At least two options: the destructive action (`destructive-no-default`, with a driver) and a non-destructive alternative (`recommended` or `acceptable`, with a driver). Add a third or fourth only when the decision has that shape.

#### 5.2 Default Floor

Every option carries `default-pointer: no-default: user decision required`. No pre-selection, highlighting or ordering that puts the destructive option first.

#### 5.3 Logging Mandate

The operation, its options, the user's answer and the resulting file change are recorded in the session's remediation record.

#### 5.4 Option Set — Delete

`{Retire, Keep, Defer, Explain-first}`. **Retire** removes the file (`destructive-no-default`; driver such as zero inbound references). **Keep** leaves it (`acceptable`, or `recommended` when keeping leaves a later retire open). **Defer** flags it for later. **Explain-first** gathers evidence (dependency graph, usage trace) and asks again.

#### 5.5 Option Set — Rename

`{Rename-as-proposed, Keep-current, Propose-alternative, Defer}`. **Rename-as-proposed** is destructive at the path level (driver: why the new name is better, such as the naming convention). **Propose-alternative** takes the user's name through the free-text answer and asks again for that file.

#### 5.6 Option Set — Move

`{Move-as-proposed, Keep-current, Propose-alternative, Defer}`. **Move-as-proposed** is destructive at the path level (driver: why the move keeps every reference reachable).

#### 5.7 Option Set — Revert Uncommitted Modifications

`{Discard, Keep, Stash-for-later, Defer}`. **Discard** drops the uncommitted edits (`destructive-no-default`; driver such as an inconsistent partial state a clean re-run recovers). **Stash-for-later** sets them aside in version control. **Defer** stops and asks again first.

#### 5.8 Invocation-Shape Invariants

- **No multi-select.** `multiSelect: true` is non-compliant on a destructive question; one question resolves one decision on one file, in a loop over files.
- **Floor and postfix.** Every option keeps the §5.2 floor (H7 checks it), and the ` (Recommended)` postfix never marks a destructive option; it may mark a non-destructive option whose body value is `recommended`.

#### 5.9 Option Set — Plans-Locality Guard

The sets `hooks/messages/pretooluse-write-plan-guard.md` and `hooks/messages/pretooluse-bash-plan-guard.md` render when a plan-shaped write would land outside the project's `.apothem/plans/` tree: hard-block for a target under a harness configuration root's `.plans/`, soft-flag for another global location with a plan-shaped name or content.

##### 5.9.1 Hard-Block Variant — 2-Option Set

```yaml
question:    "The write target '<rejected-path>' is under a global plans directory; the project root is '<project-root>'. Redirect to the project-local plans directory or cancel?"
header:      "Plan guard"
multiSelect: false
options:
  - label:       "redirect-to-project-plans (Recommended)"
    description:
      rationale:       Rewrites the target under '<project-root>/.apothem/plans/', keeping its position within the suite.
      recommendation:  recommended — rule citation: the plans-locality rule; observed state: the target is global while the project has its own plans directory.
      default-pointer: redirect-to-project-plans — the redirected write is project-local and can be undone by deleting or moving one folder.
  - label:       "cancel"
    description:
      rationale:       Blocks the write; the user may revise the path or use `/plan-spec --quick`.
      recommendation:  acceptable
      default-pointer: redirect-to-project-plans — cancel fits when the write needs review first.
```

For Bash the label is `rewrite-redirect-to-project-plans` and the question reads "Bash command would write … via shell redirection"; bodies are otherwise identical.

##### 5.9.2 Soft-Flag Variant — 3-Option Set

```yaml
question:    "The write target '<flagged-path>' is outside the project's .apothem/plans/ but looks like a plan. Redirect there, write as proposed, or cancel?"
header:      "Plan flag"
multiSelect: false
options:
  - label:       "redirect-to-project-plans (Recommended)"
    description:
      rationale:       Rewrites the target under '<project-root>/.apothem/plans/<basename>'.
      recommendation:  recommended — observed state: plan-shaped markers (filename or frontmatter) on a target outside the plans directory.
      default-pointer: redirect-to-project-plans — safe because plans at the project location stay with the project and can be moved later.
  - label:       "write-as-proposed"
    description:
      rationale:       Writes at the proposed path; right when the flag was a false positive.
      recommendation:  acceptable
      default-pointer: redirect-to-project-plans — choose this only when the file is not a plan.
  - label:       "cancel"
    description:
      rationale:       Blocks the write; no file is modified.
      recommendation:  acceptable
      default-pointer: redirect-to-project-plans — cancel fits when the write needs triage first.
```

For Bash the labels are `rewrite-redirect-to-project-plans` and `run-as-proposed`; bodies are otherwise identical.

### 6. Default-Pointer Convention — Worked Examples

Either the named form `default-pointer: <option-label> — <reason>` (the label is one of the options) or the no-default form. When every option is `destructive-no-default`, every option uses the no-default form; no pointer contradicts another.

#### 6.1 Safe-Default Naming

`default-pointer: <option-label> — <one-sentence reason citing a §3.2.1 driver>`. "Safe" is never a bare claim. The default is question-wide: every option names the same one, each with its own wording of the reason.

#### 6.2 No-Default Declaration

The exact string `default-pointer: no-default: user decision required`, with no variants; H7 searches for it. Non-destructive questions use it when the options are not comparable (strategic scope, subset triage, choices the user's context decides).

#### 6.3 Destructive-Op Invariant

Delete, rename, move, overwrite-without-retention and revert carry the no-default string on every option (§5.2, §5.8).

#### 6.4 Worked Examples — Contrast

```yaml
question:     How should the unreferenced module at `src/legacy/parser_v1.py` be retired?
header:       Retire file
multiSelect:  false
options:
  - label:    Retire
    description:
      rationale:         Removes the file from the working tree.
      recommendation:    destructive-no-default — observed state: zero inbound references in the dependency graph.
      default-pointer:   no-default: user decision required
  - label:    Keep
    description:
      rationale:         Leaves the file in place for a later review.
      recommendation:    acceptable
      default-pointer:   no-default: user decision required
```

No option carries the postfix: the only candidate is destructive, which §5.8 forbids. Compare §1.1, where a reversible choice names a default.

## Enforcement

Path-filtered (the five `pathFilter` globs), at every seriousness level. With the parent, `rules/interactive-questions-detail.md` and `rules/interactive-questions-sweep-matchers.md` (H1–H7), it completes the specification for user-input surfaces.

## Bindings

- **Drives →** ● Every authored structured question (the §1, §4.2, §5.9 and §6.4 blocks are templates). ● Every driver citation on a non-neutral recommendation (§3.2.1). ● Every fallback's prose shape and flag (§4.2, §4.3). ● Every destructive-op option set (§5.4–§5.7).
- **Satisfies →** ● The Zero Assumptions mandate's structured-inquiry surface, at the shapes tier. ● `rules/interactive-questions.md` (the parent's pointer to the full schema and examples).
- **Established by ↑** ● `rules/interactive-questions.md` (parent anchors §2–§7). ● `rules/interactive-questions-detail.md` (the option-annotation discipline the schema enforces).
- **Gated by ←** ● The path-filter (the five glob patterns). ● `rules/interactive-questions.md` baseline (the parent must be live for the anchors to resolve).
- **Cross-bound with ↔** ↔ `rules/interactive-questions.md` (parent; anchors §2–§7). ↔ `rules/interactive-questions-sweep-matchers.md` (H4–H7 enforce the schema and destructive-op invariants). ↔ `rules/operational-mandates.md` (the Zero Assumptions anchor delegates here through the parent). ↔ `commands/plan-execute.md` + `commands/plan-generate.md` + `commands/plan-spec.md` + `commands/plan-review.md` (their questions adopt these templates). ↔ `scripts/dev/validate_ecosystem.py` (`--check option-annotation` rests on this schema). ↔ `rules/dynamism.md` (the same decision space yields the same payload). ↔ `rules/interactive-questions-detail.md` (when to ask and why; this companion holds the shapes). ↔ `rules/sota-elevation-exemplars.md` (driver class 6). ↔ `hooks/messages/pretooluse-write-plan-guard.md` + `hooks/messages/pretooluse-bash-plan-guard.md` (they render the §5.9 sets). ↔ `rules/human-sign-off.md` (the per-target confirmation the §5 sets carry out).
