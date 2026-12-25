# Advancement Gate

Reference surface for the [`research-suite`](../SKILL.md) skill. Houses the
explicit definition-of-done gate a deliverable clears before it advances, and
the auditable runbook that records each clearance. Loads selectively, beside
`SKILL.md`, so the router's entry-point stays tight.

## Contents

- [The advance gate — definition of done](#the-advance-gate--definition-of-done)
- [Auditable runbook](#auditable-runbook)
- [Contribution parsimony and distinctness](#contribution-parsimony-and-distinctness)
- [Rigor scaled to venue ambition](#rigor-scaled-to-venue-ambition)
- [Sequential program and 1:1 mapping](#sequential-program-and-11-mapping)
- [Bindings](#bindings)

This surface adds operational detail to two existing rigor mandates — R7
(evidence strength fits the contribution type) and R5 (plan frozen before
evidence) — and introduces no new
R-mandate; R1–R10 is a closed set of ten. The advance gate is the point where
the evidence bar, the required artifacts and the integrity audits are checked
together, and where
the decision to promote a deliverable is recorded before the next one opens.

## The advance gate — definition of done

A deliverable advances only when it clears an **explicit** gate. The gate has
three clauses, and all MUST hold:

- **Evidence that fits the contribution type.** The bar depends on the
  contribution type recorded in the discipline profile
  ([`discipline-profile.md`](discipline-profile.md)):
  - a `method` MUST beat its comparators convincingly *and* significantly on
    the target metrics, with a meaningful effect size and its uncertainty,
    under the comparison protocol the discipline profile records and the
    general floor in
    [`references/empirical-comparison-rigor.md`](empirical-comparison-rigor.md).
    "Significantly" means by the inference that protocol uses, whether a test,
    an interval or a posterior. A method that claims to match its comparators
    while improving a second quantity (cost, safety, simplicity) clears the
    gate when it stays inside a margin fixed in the frozen plan and the second
    improvement meets the same bar. A significant-but-negligible margin, or a
    large-but-uncertain one, does not clear the gate;
  - a `mechanism` MUST carry a test that its rival explanations fail, with the
    effect size and its uncertainty where the test is inferential;
  - a `proof` MUST carry a checked proof, with every gap stated and no claim
    resting on an unproved step;
  - an `interpretation` MUST carry corroborated triangulation across
    independent sources, with the strongest disconfirming evidence answered;
  - any other contribution type (`empirical-finding`, `dataset-or-resource`,
    `design`, `position`, `synthesis` or `replication`) MUST meet the evidence
    its row in the discipline profile names; an `empirical-finding` is held
    to its own row, not to the comparator clause above.
- **Required artifacts present.** The evidence package MUST carry the raw
  records, the figures and the reproducibility manifest, plus whatever the
  type's evidence rests on: the computed statistics or checked proofs, and the
  comparator provenance where that evidence names comparators. A missing
  artifact blocks the advance as firmly as a failed threshold does.
- **Four integrity audits pass.** Before "done", each of these is run and
  recorded:
  1. **Re-run the numbers.** The reported numbers are regenerated from the
     recorded scripts and data, and they match.
  2. **Check compliance with the spec.** The work answers the frozen question
     and metric in `_spec/research-spec.md` and `_spec/mission.md`; it did not
     shortcut the metric, change the test set, or answer an easier question.
  3. **Check the references.** Every citation passes the five-way check in
     `agents/citation-auditor.md`.
  4. **Check that the method matches the code or protocol.** The method as
     written in the deliverable is the method that ran, step by step.

A deliverable that does not clear the gate is **redesigned and re-run**, never
advanced. There is no partial pass: a near-miss is a not-yet, and it routes
back to design. The redesign freezes a new plan and gathers new evidence; the
result that missed the bar is reported, never re-analysed until it passes. A
sound null result needs no redesign to be reported: it MAY advance as an
`empirical-finding` or a `replication`, held to that type's own row.

## Auditable runbook

Each gate clearance MUST be logged in a per-deliverable runbook so that every
advance is auditable after the fact. The runbook records:

- **The checks that passed** — each threshold clause and each required-artifact
  clause, with its pass state.
- **The supporting evidence** — as paths to the raw records, the statistics,
  and the figures, not as restated numbers, so the audit resolves to the
  primary artifact.
- **The advance decision** — the explicit promote-or-redesign verdict and the
  moment it was recorded.

For an autonomous campaign, the runbook IS the results journal of
[`references/autonomous-experiment-loop.md`](autonomous-experiment-loop.md):
the append-only journal that records each trial's identifier, metric, resource,
status, and description is the same auditable trace the gate reads. The manual
runbook and the autonomous journal are one surface under two entry paths.

## Contribution parsimony and distinctness

The gate also holds the shape of the claim itself:

- **Parsimony.** The contribution under study SHOULD be the minimal-yet-effective
  set of ablatable components and tunable parameters. Where the contribution
  has separable parts, ablations isolate each component's contribution, and a
  component whose removal costs nothing is pruned before the claim is made.
  Where it has none (a proof, a reading of sources, a single measurement), the
  claim rests on the fewest assumptions or steps that support it. Excess parts and excess
  knobs weaken the claim: each added component is a surface the comparator can
  attribute the gain to, and each added knob is a degree of freedom that
  invites post-hoc flexibility per R5.
- **Distinctness.** Each claimed contribution MUST be distinct and substantial —
  not an increment of another contribution in the same program, and not a
  near-duplicate of one. Two contributions that collapse into one under
  examination are one contribution, and the program states them as such rather
  than double-counting.

## Rigor scaled to venue ambition

The depth of the rigor floor scales to the target-venue ambition. That ambition
is set upstream at `/research-spec` and `/research-proposal`; the gate inherits
it and does not re-decide it. A higher-ambition target raises the bar the
evidence clause and the required-artifact set MUST meet, so the
reproducibility-evidence outputs SHOULD be prepared to directly scaffold the
deliverable's evidence package — the artifacts the gate collects are the same
artifacts the package ships, assembled once.

## Sequential program and 1:1 mapping

In a multi-deliverable program, deliverables clear the gate sequentially:

- Each result MUST map 1:1 to its target deliverable — one result, one
  deliverable, no result standing in for two claims.
- An advance MUST be recorded in the runbook before the next deliverable opens,
  so the program never runs two open gates at once and every advance has a
  fixed, ordered provenance.

## Bindings

- **Drives →** ● The promotion/advance decision at `/research-analysis`
  (Phase 5). ● The orchestration advance-gate lens in the `/research` wrapper
  (verify the stage attestation, not recompute the statistics). ● The
  accept-as-advance-gate verdict at `/research-review`.
- **Satisfies →** ● The [`research-suite`](../SKILL.md) skill's reference-surface
  obligation (the advancement gate loads selectively, beside the router).
- **Established by ↑** ● [`research-suite/SKILL.md`](../SKILL.md) (the knowledge
  surface this reference extends). ● [`references/rigor-mandates.md`](rigor-mandates.md)
  (the R7 and R5 mandates this surface operationalizes).
- **Cross-bound with ↔** ↔ [`references/empirical-comparison-rigor.md`](empirical-comparison-rigor.md)
  (the statistical thresholds the gate checks). ↔ [`references/discipline-profile.md`](discipline-profile.md) (the contribution type that sets the bar). ↔ `agents/citation-auditor.md` (the reference audit). ↔ [`references/autonomous-experiment-loop.md`](autonomous-experiment-loop.md)
  (its results journal is the autonomous runbook). ↔ [`references/comparator-provenance.md`](comparator-provenance.md)
  (a required artifact the gate confirms present).
