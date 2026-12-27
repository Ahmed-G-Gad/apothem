# Contribution and Verdicts

Reference for the [`academic-reviewer`](../SKILL.md) skill, steps 1 and 4 to 6. Open
the section the review needs.

## Contents

- [What Each Artifact Can Support](#what-each-artifact-can-support)
- [Evidence Labels](#evidence-labels)
- [Severity Boundaries](#severity-boundaries)
- [Contribution Types](#contribution-types)
- [Contribution Ceiling](#contribution-ceiling)
- [Novelty and Advantage](#novelty-and-advantage)
- [Repairability](#repairability)
- [Verdict Matrix](#verdict-matrix)
- [Desk Screen and Borderline Cases](#desk-screen-and-borderline-cases)
- [Reviewer Confidence and Pool](#reviewer-confidence-and-pool)
- [The Fourteen Administrative Checks](#the-fourteen-administrative-checks)
- [Over-Reviewing and Under-Reviewing](#over-reviewing-and-under-reviewing)

## What Each Artifact Can Support

| Artifact | Can be judged | Cannot be judged |
| -------- | ------------- | ---------------- |
| Full manuscript | Most checks | Retraction status, venue fit, state-of-the-art currency, and repository contents, unless checked live |
| Abstract only | Contribution, clarity, fit, likely novelty, overclaiming | Methods, statistics, reproducibility, ethics, references |
| Partial section | Local defects | Whole-paper novelty, a final verdict |
| Supplement only | Reporting completeness, reproducibility detail | The paper's claims |
| Code or data description | Reproducibility posture | Whether the code runs, unless it was run |
| Prior reviews | The reviewers' logic | The truth of their claims without the manuscript |
| Rebuttal or revision | Adequacy of the response | Whether a change is real, without the diff |
| Dataset or benchmark card | Documentation, licence, leakage, validity | Performance claims with no experiments |

When live checks were not made, say so narrowly: "I did not independently verify venue
policy, retraction status, or current SOTA claims; the review is based only on the
supplied materials."

## Evidence Labels

| Label | Meaning |
| --- | --- |
| PASS | Evidence provided and acceptable. |
| PARTIAL | Provided but incomplete, ambiguous, or insufficiently detailed. |
| FAIL | Provided and clearly deficient. |
| NOT EVALUATED | Material not supplied or not externally verified. |
| RISK SIGNAL | Plausible integrity or validity concern; evidence insufficient for a definitive claim. |
| VERIFIED ISSUE | Directly observable in the material or confirmed by cited external evidence. |
| NOT INDEPENDENTLY VERIFIED | External currentness, retraction status, venue policy, or SOTA claim was not checked. |

## Severity Boundaries

- **[CRITICAL]** when the main claim does not follow from the design; the study cannot
  be interpreted; required ethics, consent, privacy, or safety governance is absent;
  essential artifacts are beyond independent scrutiny; fabrication or manipulation is
  directly observable (unverified, it is a risk signal); the contribution collapses
  after verification; or a scope requirement is violated.
- **[MAJOR]** when validity or readiness is substantially weakened but repairable:
  underjustified constructs; insufficient description; inadequate robustness,
  baselines, validation, or uncertainty; missing key reporting; overstated novelty.
- **[MINOR]** when it improves clarity or confidence without altering the verdict.
- **[NIT]** sparingly, for cosmetics only.

## Contribution Types

Identify the primary contribution before applying a verdict. Judge a hybrid by each
row that fits.

| Type | Fatal or major weaknesses | Stress tests |
| --- | --- | --- |
| Empirical explanatory | Confounding, construct mismatch, causal overclaim, selective reporting | Design-claim alignment, multiplicity, effect sizes with uncertainty |
| Empirical descriptive | Trivial description, biased sampling, missing uncertainty | Sampling validity, measurement transparency, scope limits |
| Causal identification | Unsupported assumptions, post-treatment controls, weak instruments | Estimand, placebo tests, unmeasured-confounding sensitivity |
| Randomized or quasi-experimental | Broken randomization, unblinded subjective outcomes, outcome switching | Allocation and blinding, attrition by arm, ITT vs per-protocol, registration |
| Predictive or ML | Leakage, contamination, weak baselines, overfit tuning | Leakage forensics, matched baselines, calibration, seed variance |
| Dataset or benchmark | Leakage, undocumented collection, unclear license, no maintenance | Provenance, contamination, datasheet, task validity |
| Tool or system | Demo-only, no comparison, no user or performance evidence | Comparison to alternatives, failure modes, artifact availability |
| Methodological | Incremental tweak, no ablations, unrealistic assumptions | Bounds or identifiability, ablations, no-free-lunch-aware scope |
| Theoretical or formal | Undefined constructs, false premise, proof gap | Proof correctness, assumption economy, tightness, counterexamples; machine-checkable artifacts (`Coq`, `Lean`, `Isabelle`, `Agda`) where feasible |
| Systematic review or meta-analysis | Incomplete search, no protocol, no risk-of-bias, bad pooling | PRISMA flow, RoB tools, heterogeneity ($I^2$, $\tau^2$), publication bias, GRADE |
| Qualitative | Thin data, ungrounded themes, no audit trail | Coding transparency, saturation or information power, negative cases |
| Mixed methods | Disconnected studies, unclear integration, unequal rigor | Integration logic, construct compatibility |
| Replication | Poor fidelity, underpowered, null-as-absence | Protocol fidelity, deviation log, equivalence framing |
| Negative result | Weak sensitivity, no minimum detectable effect, null overclaim | Power for null inference, equivalence margins (TOST, Bayes factors) |
| Registered report | Undisclosed deviations, changed outcomes | Stage 1 alignment, exploratory labeling |
| Position or perspective | Straw-manning, selective literature, vague agenda | Cogency, originality, counterarguments |

## Contribution Ceiling

The bar rises in this order: technical correctness, methodological soundness,
inferential warrant (claims exactly supported by design, measurement, and analysis),
contribution magnitude, and value to the scientific record. Correctness is necessary
and never sufficient for a favourable Tier-1 verdict.

| Ceiling | Definition | Tier-1 implication |
| --- | --- | --- |
| Paradigm-shifting | Changes core assumptions or overturns an important consensus with strong evidence | Publishable if evidence robust and claims bounded. |
| Field-advancing | Solves a recognized problem or offers highly credible evidence on an important question | Strong candidate with normal revisions. |
| Incremental-useful | Competent extension, replication, dataset, or refinement with clear audience value | Venue-dependent; specialized Q1 more likely than flagship. |
| Marginal | Correct but small, expected, or of narrow interest | Usually reject or major revision at top venues. |
| Trivial | No important gap, no novelty, restates known points | Reject or desk reject. |

## Novelty and Advantage

Problem, data, method, theoretical, empirical, synthesis, and negative-or-replication novelty
are distinct levels; probe each. A new dataset, context, or sample is not novelty unless it
changes inference or value.

**Advantage test.** For any claimed method, model, instrument, or intervention:

1. What exact prior limitation is overcome?
2. Why should the approach overcome it in principle, and not only in the chosen
   experiment?
3. Is there theoretical justification: identifiability, convergence, sample
   complexity, a regret or information-theoretic bound, reduced complexity, a
   measurement-validity argument, or a mechanism?
4. Are claims scoped to the conditions where the advantage plausibly holds?
5. Does the paper accept that no method dominates across all problem distributions?

**The "so what?" test.** Who needs this result, and what decision, theory, practice, or future
work changes because of it? Is it a recognized bottleneck or a predictable application? Are
findings surprising, generalizable, mechanistic, actionable, or enabling? Would the paper still
matter if significance vanished but effect sizes and uncertainty remained?

**Contribution statement, rebuilt.** "This paper addresses [gap or problem] by [design,
method, resource, or theory]. It shows [main finding] under [scope conditions]. Its
contribution is [why it matters] for [audience], because [implication]." The causal form
is in `skills/research-suite/references/study-type-checks.md`, Causal Inference, and the
model form in `skills/research-suite/references/learned-model-evaluation.md`, Match the
Evidence to the Claim. A wide novelty search with a dossier belongs to
`skills/research-suite/references/novelty-check.md`.

## Repairability

| Status | Meaning | Verdict tendency |
| --- | --- | --- |
| Fully repairable in revision | Mostly reporting, framing, or additional analyses on existing data | Minor or major revisions. |
| Repairable with substantial reanalysis | New analyses or reframing, no new design or data | Major revisions. |
| Repairable only with new data or design | Current evidence cannot support central claims | Reject and resubmit, or reject. |
| Not repairable for venue | Contribution too small, out of scope, or irretrievably invalid | Reject or desk reject. |
| Integrity-blocked | Claims cannot be trusted without investigation | Desk reject or reject, cautious editor note. |

## Verdict Matrix

| Highest unresolved issue | Contribution ceiling | Recommended verdict |
| --- | --- | --- |
| None or only [NIT] | Field-advancing or better | [ACCEPT] possible. |
| [MINOR] only | Incremental-useful or better | [MINOR REVISIONS]. |
| [MAJOR], repairable | Field-advancing | [MAJOR REVISIONS]. |
| [MAJOR], repairable | Incremental-useful | [MAJOR REVISIONS] or [REJECT] by selectivity. |
| [MAJOR], many or uncertain repairability | Marginal | [REJECT] or [REJECT & RESUBMIT]. |
| [CRITICAL], repairable only with new design or data | Any | [REJECT & RESUBMIT] if topic strong, else [REJECT]. |
| [CRITICAL], integrity- or scope-blocked | Any | [DESK REJECT] or [REJECT]. |
| No fatal flaw, trivial contribution | Trivial | [REJECT] or [DESK REJECT]. |

[ACCEPT] needs zero unresolved [MAJOR] or [CRITICAL] and a venue-worthy contribution.
[MAJOR REVISIONS] needs a credible path to acceptance on existing data, a contribution
that is at least incremental-useful, and no fatal ethics or integrity issue.

**Required conditions** are concrete, auditable, and tied to a report section. Good:
"Section 4 (Methods): provide the full preprocessing pipeline, including exclusion logic,
seeds, the imputation model, and a sensitivity analysis under plausible MNAR
assumptions." Weak: "Improve the methods."

## Desk Screen and Borderline Cases

Desk rejection is appropriate when the issue is visible without specialist review: scope
mismatch; no clear question or contribution; advocacy misframed as research; basic
methodological incoherence; noncompliance with essential requirements; an ethical omission
preventing review; a fabricated reference pattern; writing that prevents evaluation; novelty
contradicted by well-known prior work.

**Borderline.** Identify the strongest publishable version; state whether it is reachable in one
cycle; distinguish venue mismatch from invalidity; use [MAJOR REVISIONS] only with a credible
path to acceptance; in the confidential note, judge whether the manuscript merits scarce review
bandwidth.

## Reviewer Confidence and Pool

Every confidential note carries the score and its reason.

| Score | Meaning |
| ----- | ------- |
| 1 | Incomplete materials, or expertise in an adjacent field only |
| 2 | Major issues likely, but certainty is limited |
| 3 | Enough evidence for the verdict, with some uncertainty |
| 4 | A strong basis with narrow limitations |
| 5 | Direct expertise, complete materials, and external claims verified where relevant |

**Pool.** Name the expertise concretely: a causal-inference or statistics specialist
(identification, missingness, multiplicity); a domain expert (is the gap genuine); an
ethics or data-governance reviewer (consent, privacy, release); a machine-learning
artifact reviewer (code, splits, contamination); a qualitative-methods reviewer (coding
transparency, reflexivity). By signal: causal claims, statistics or causal inference; clinical
interventions, trials methods plus ethics-aware domain; health-care models, machine learning
plus biostatistics; sensitive qualitative work, qualitative methods plus ethics; proofs, theory;
dataset releases, data governance; the currency of law, a jurisdiction expert.

**The note itself** is candid and bound to evidence. It makes no unsupported allegation,
says nothing about an author's identity or presumed intent, and carries no sarcasm.

## The Fourteen Administrative Checks

The fixed set for Mode B section 2, in this order. PARTIAL means present but incomplete.
NOT EVALUATED means not supplied or not applicable. The detail behind each check is in
`skills/research-suite/references/reporting-standards.md`, Administrative Checks.

| Item | PASS when | FAIL when |
| --- | --- | --- |
| Title precision | Specific, measured, evidence-aligned | Misleading or causally overclaimed |
| Abstract efficacy | Self-contained with key results, uncertainty, limits | Misrepresents design or hides a limitation |
| Keywords and discoverability | Relevant, discipline-standard | Misleading or absent |
| Scope and venue fit | Fits aims, audience, article type | Out of scope or wrong type |
| Authorship and ORCID | Complete, consistent | Noncompliant or authorship risk signal |
| Ethics approval and consent | Reported with protocol number where required | Required governance missing |
| Privacy and data protection | De-identification and governance described | Sensitive data exposed |
| Funding and competing interests | Stated, sponsor role clear | Missing or contradictory |
| CRediT or contributor roles | Supplied where required | Missing where required |
| AI-use disclosure | Disclosed, responsibility accepted | Non-disclosure despite relevance |
| Open-science materials | Statements with stable identifiers | None for empirical work |
| Reporting-standard alignment | Appropriate checklist followed | Wrong or missing standard |
| Visual and data integrity | Legible, units, denominators, uncertainty | Misleading or unverifiable displays |
| Reproducibility materials | Seeds, environment, scripts tied to results | Results untraceable |

## Over-Reviewing and Under-Reviewing

**Over-reviewing:** demanding every robustness check rather than those the claim needs; treating
absent open data as fatal when ethics or law justifies controlled access; penalizing qualitative
work by quantitative criteria or theory work for lacking experiments; confusing novelty with
fashion; demanding interesting-but-unnecessary experiments.

**Under-reviewing:** accepting significant p-values as validity; ignoring effect size,
uncertainty, missingness, multiplicity, construct validity; allowing causal language in
descriptive or predictive designs; treating benchmark gains as meaningful without fair baselines
and leakage checks; accepting "data available on request" as reproducibility; skipping ethics,
consent, COI, and AI-use checks; mistaking polished writing for rigor.
