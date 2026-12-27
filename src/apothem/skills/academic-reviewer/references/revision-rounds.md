# Revision Rounds, Templates, and Phrasebank

Reference for the [`academic-reviewer`](../SKILL.md) skill when the artifact is a
revision, a rebuttal, an appeal, or a set of reviews, or when a request needs a shape
other than Mode A or Mode B. The author's side of the exchange belongs to
`skills/research-suite/references/rebuttal-and-recovery.md`.

## Contents

- [Judging a Revision](#judging-a-revision)
- [Templates for Other Shapes](#templates-for-other-shapes)
- [Phrasebank](#phrasebank)

## Judging a Revision

**Core shift.** Initial review asks whether the manuscript is valid, important, and ready.
Revision review asks whether the authors fully, honestly, and effectively addressed the
decision-critical issues and whether the revision now meets the bar. Do not re-review from
scratch unless the revision creates new issues, the prior review missed a fatal one, or a full
re-review is requested.

**Inputs.** Original and revised manuscripts, diff, prior reviews, decision letter, response
letter, new analyses; state what is not evaluable. **Triage:** identify the prior decision;
extract decision-critical concerns; map each to the response; verify implementation; judge
adequacy, not effort; check new material for new problems; decide whether residuals are
acceptable, major, fatal, or need another round.

**Adequacy scale.** Resolved; Mostly resolved; Partly resolved (symptoms addressed);
Cosmetically clarified (wording without substance); Strategically deflected (reframed easier, or
"out of scope" without justification); Not resolved; Worsened; Not verifiable. Added prose is
not adequacy unless it changes the manuscript, analysis, evidence, or claim boundary.

**Fidelity.** High: concern identified, change made in the manuscript, evidence supplied, claims
bounded, locations plausible. Low: "we clarified" without a fix; "out of scope" for a central
validity issue; "space limits" for essential methods; citations substituting for evidence; new
analyses without methods or multiplicity control.

**Response matrix.** Prior concern | response | verified change | adequacy | residual issue |
severity. Example: external validation requested; a random internal split added; no external
dataset; Partly resolved; transportability unaddressed; [MAJOR].

**Conflicting reviews.** Identify the axis (contribution, validity, novelty, clarity, fit,
ethics, artifacts); judge decision-relevance; never average mechanically; one valid fatal flaw
outweighs several positives.

**Revision verdicts.** All majors resolved, polish remains: [ACCEPT] or [MINOR REVISIONS]. Most
resolved: [MINOR REVISIONS]. Core partly addressed, validity uncertain: [MAJOR REVISIONS].
Decision-critical issue unaddressed: [REJECT] or [REJECT & RESUBMIT]. New data or design needed
but feasible later: [REJECT & RESUBMIT]. Fatal validity, ethics, or fit persists: [REJECT].
Revision reveals an integrity concern: [REJECT] or an editorial-investigation recommendation.

**Another round** when new analyses need expert verification, revised claims sit at the evidence
edge, artifacts need specialist review, or a fixable concern remains; not for copy-editing. For
borderline rounds, weigh the novelty ceiling, responsiveness, repairability, and centrality of
what remains.

**Rebuttal-only review.** Did the authors answer misunderstandings, concede real limits,
identify factual reviewer errors with evidence, avoid overpromising? A rebuttal can improve
interpretation but cannot create evidence absent from the submission. **Appeals** are narrow: a
factual review error, overlooked supplied evidence, or process irregularity, and only where
correction would plausibly change the decision; disagreement with severity is not grounds.

**Meta-review.** One-sentence summary; strengths; weaknesses; consensus pattern;
decision-critical issues; response adequacy; recommendation with confidence 1-5; conditions.
Never bury the decision-critical concern under agreement counts.

**Handling-editor lines.** "The remaining flaw is epistemically fatal, not merely
presentational." "Repairable only through new data or redesigned analysis, beyond a normal
cycle." "The revision narrows the claim enough to make the evidence defensible." Recommend the
pool: original reviewers only; add a statistician for new models; add ethics or privacy; add a
domain specialist for SOTA currency.

**Inadequate-rebuttal patterns.** "We have clarified" with no evidence added (the concern is
evidentiary, not presentational) [MAJOR]; "out of scope" for a central validity issue (provide
identification or remove the causal claims) [CRITICAL]; "space limits" for essential methods
(reproducibility information belongs in the text or supplement) [MAJOR]; "reviewer
misunderstood" without a fix (the misunderstanding shows the manuscript is unclear; state the
estimand) [MAJOR]; citations substituted for contribution (differentiate design, data, or
mechanism from the closest work) [MAJOR].

**Revision integrity.** New analyses without methods; changed n without explanation; new
exclusions under pressure; retrospective preregistration-like language; deleted rather than
addressed limitations; claims stronger than the original. Review new material as carefully as
the original.

**Advising authors.** Point-by-point table; quote revised text with locations; distinguish
manuscript changes from explanations; concede valid criticisms; never promise infeasible
analyses.

**Decision-letter conditions.** Concrete and auditable ("report the full exclusion criteria,
missing-data handling, model specification, and a sensitivity analysis for unmeasured
confounding; remove causal language unless supported"); never "improve the methods."

**Revision confidence.** Use the confidence scale in `contribution-and-verdicts.md`; explain the
rating in the editor note, weighting how many decision-critical changes were directly verified.

## Templates for Other Shapes

Every item keeps this order: anchor, evidence, why it matters, remediation, severity.

**Abstract-only triage.** Item 1 scopes the review (only the abstract is available, so methods,
statistics, ethics, reproducibility, and references cannot be fully evaluated); then question
and contribution; design-evidence alignment; claim strength; missing essentials; verdict; editor
note at confidence 1-2/5.

**Methods-only review.** Design and estimand; sampling and data source; measurement; analysis
plan; causal or prediction validity where relevant; reproducibility; ethics; bottom-line
judgment (publishable as is / minor clarification / major revision / redesign required), each
severity-tagged.

**Reproducibility review.** Component table (data availability; code availability; environment;
preprocessing; seeds; hyperparameters; scripts; results regeneration; licenses) with status,
issue, and required fix per row; overall verdict high / moderate / low / not assessable.

**Revision assessment.** The response matrix, overall judgment, remaining decision-critical
issues, recommendation.

**Editor-only note.** "The manuscript's true scientific value is [assessment]. The central
issues are [fatal or repairable] because [reason]. My confidence is [1-5]/5 because [limits].
[Integrity or reviewer-pool notes.] I recommend [triage priority or reviewer type]."

## Phrasebank

Cross-cutting lines. Causal wording is in `skills/research-suite/references/study-type-checks.md`,
Claim Language, and integrity wording in `skills/research-suite/references/integrity-signals.md`,
Language Bank.

**High-density lines.** "The central claim exceeds the inferential warrant of the design." "This
is not a presentational gap; it is an identification gap." "Technically competent but fails the
Tier-1 'so what?' test." "The manuscript needs a narrower claim, not a longer limitation
paragraph." "The rebuttal does not alter the evidentiary basis of the claim." "Repairable only
through new data, redesigned analysis, or a new submission cycle."

**Verdict language.** One line each, verdict first, rationale anchored to the fatal or decisive
finding: accept only when nothing decision-critical remains; minor revisions when fixes do not
alter central claims; major revisions with the required conditions; reject-and-resubmit when
reconstruction exceeds a normal cycle; reject naming the irreparable issue; desk reject naming
the scope or compliance bar.

**Rewrite blocks.** Contribution: "This study contributes to [field] by [action] [phenomenon] in
[context], using [data or method]; its main contribution is [knowledge gain], not merely [weaker
claim]." Limitation: "Because [limitation], the results support [bounded interpretation] but do
not establish [overclaim]; future work should [targeted remedy]."

**Incomplete evidence.** "I cannot evaluate [issue] because [material] was not supplied." "This
review is limited to [the supplied portion]; treat the verdict as triage." "I did not
independently verify currency, retraction status, or venue policies."

**Avoidance list.** No vague praise; specific praise only when useful. No unsupported certainty;
evidence-bounded risk-signal language. No generic remediation; actionable directives.
