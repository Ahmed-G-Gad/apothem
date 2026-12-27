# Integrity Signals

Reference surface for the [`research-suite`](../SKILL.md) skill, read by
`/research-review` in its consistency audit, by `/research-sources` when it doubts a
source, and by the `academic-reviewer` skill. Houses the patterns that warrant an
editor's attention, the screens that detect them, and the words that keep a signal
from becoming an accusation. Loads selectively, beside `SKILL.md`, by section.

## Contents

- [Three Tiers of Wording](#three-tiers-of-wording)
- [Citations and Retractions](#citations-and-retractions)
- [Text, Image and Data Signals](#text-image-and-data-signals)
- [Statistical Screens](#statistical-screens)
- [Paper Mills and Review Manipulation](#paper-mills-and-review-manipulation)
- [Questionable Research Practices](#questionable-research-practices)
- [Responsible Release](#responsible-release)
- [Language Bank](#language-bank)
- [Escalation to the Editor](#escalation-to-the-editor)
- [Bindings](#bindings)

This surface adds operational detail to an existing rigor mandate: it
operationalizes **R4 — Citation integrity** and serves **R6 — Ethics & conflicts**. It
introduces no new R-mandate; R1–R10 is a closed set of ten. Severity tags follow
[`study-type-checks.md`](study-type-checks.md).

## Three Tiers of Wording

- **Verified issue**, directly shown or reliably confirmed: "the manuscript reports X,
  which creates concern Y".
- **Risk signal**, a pattern that warrants attention and is not proof: "risk signal
  that requires clarification", or "the editor should verify" when an outside check
  can settle it.
- **Not evaluated**: "the material is insufficient to determine X".

"Fraud", "misconduct", "cartel" and "plagiarism" are never written as findings unless
the evidence is decisive. Never infer intent, and never diagnose from style,
nationality, affiliation or topic.

## Citations and Retractions

**Citation integrity.** A source supports the claim that cites it; clusters follow the
topic. Heuristic thresholds, which are signals and not proof: self-citation above about
10% warrants scrutiny, and above about 25% to one author's work is stronger. Watch for
misattribution; preprints offered as consensus; claims inherited through secondary
sources; and sneaked references, which inflate a third party's counts. Write: "risk
signal for citation padding; the editor should request pruning and a relevance audit."
[MAJOR]

**Retractions.** Verify central or suspicious references through the publisher's page,
Crossmark, Crossref, PubMed and Retraction Watch; PubPeer is a signal only. Absence in
one source is not a clean record. Claim a retraction only when confirmed, and never
imply a clean literature that was not checked: "I did not identify a retraction notice
in the sources checked, but this is not a comprehensive audit." Confirmed: the work is
removed as support, or its use is explained. [MAJOR]

**Predatory venues.** Low-quality outlets that dominate the references, false DOI
patterns, and special-issue clusters. Verify before calling an outlet predatory.

## Text, Image and Data Signals

- **Text.** Plagiarism is another's words or ideas without attribution and needs
  evidence. Text recycling reuses one's own text and can be acceptable in methods when
  it is transparent. Duplicate publication is the same work published twice without
  disclosure. Salami slicing fragments one study with no justification. Report visible
  signs only (a shift in style, uncited overlap, duplicate figures, near-identical
  earlier studies) and recommend a similarity check.
- **Images.** Duplicated panels; mirrored, rotated or spliced images; repeated
  backgrounds; identical noise; contrast changed until the interpretation changes;
  cropping that hides context; blot and gel irregularities; one channel used twice.
  Write: "possible duplication; request the original uncropped images and acquisition
  metadata." [CRITICAL] when central.
- **Data.** Impossibly clean data; identical summaries across unrelated variables;
  denominators that disagree; p-values that do not match their statistics; tables that
  contradict each other; unrealistic recruitment; a sample size that shifts; perfect
  classification on a noisy task; no missing values where some are expected. Request
  corrected tables and source data. [MAJOR] or [CRITICAL]

## Statistical Screens

Each result is a risk signal. Typing and rounding errors trigger them too, so confirm a
tool's scope before using it and let a hit direct a request for source data.

| Screen | What it tests |
| ------ | ------------- |
| statcheck | Whether the test statistic, degrees of freedom and p-value agree |
| GRIM | Whether a mean is possible for the sample size, for integer data |
| GRIMMER | The same for standard deviations and variances |
| SPRITE | Which raw distributions fit a reported mean and spread on a bounded scale |
| Carlisle's method | Whether baseline variables in a trial are too similar or too different for chance |
| TIVA | Whether the variance of the p-values is implausibly low |

## Paper Mills and Review Manipulation

None of these is proof alone: tortured phrases (paraphrases of standard terms that no
one in the field uses; the Problematic Paper Screener catalogues them); a templated
structure that does not fit the study; generic or irrelevant data, figures or
references; sneaked references; signs of authorship for sale; and suggested reviewers
who cluster and use non-institutional addresses. When signals cluster, recommend an
integrity screen and verification of data and authorship in the confidential note.
[CRITICAL] when central, otherwise [MAJOR]. Signs of peer-review manipulation belong
only in the confidential note.

## Questionable Research Practices

- *p-hacking*: uncorrected multiplicity, selective models, late swaps of the outcome.
- *HARKing*: post-hoc hypotheses presented as if stated in advance. *THARKing*:
  post-hoc hypotheses disclosed as such, which is acceptable. *SHARKing*: the covert
  form (Hollenbeck and Wright, 2017).
- Signs: hypotheses that mirror unexpected findings; confirmatory language with no
  preregistration; prespecified hypotheses dropped in silence.
- Also outcome switching, optional stopping, subgroup fishing, data dredging, and
  undisclosed tool use against policy.

Unverified, write: "clarify which analyses were prespecified and label post-hoc
analyses exploratory." [MAJOR]

**Spin.** Nulls overstated; secondary outcomes put ahead of a failed primary one; small
effects called important with no threshold; limitations buried; causal wording on a
design that is not causal. Remedy: rewrite around the primary result, its uncertainty
and its limits. [MAJOR]

## Responsible Release

Threat model; misuse scenarios; access controls; redaction; disclosure; monitoring;
benefit against risk. Discuss governance and readiness, and never reproduce operational
detail that enables harm.

## Language Bank

| Situation | Write | Avoid |
| --------- | ----- | ----- |
| Citation cluster | "risk signal for citation padding" | "citation cartel" as a fact |
| Image similarity | "possible duplication; request originals" | "fabricated image" |
| Inconsistent data | "internal inconsistency; request source data" | "data are fabricated" |
| Text similarity | "text-overlap risk signal; run a similarity check" | "plagiarized" without evidence |
| Templated or tortured phrasing | "paper-mill risk signal; consider an integrity screen" | "a paper-mill product" as a fact |

## Escalation to the Editor

Escalate in the editor-only note when raw data, images or code should be requested;
ethics documents need verification; a conflict is unclear; a similarity,
citation-relevance or statistical screen is warranted; central data appear impossible;
paper-mill signals cluster; or a specialist reviewer is needed. Pattern: "I do not have
enough evidence to allege misconduct, but [signals] warrant editorial verification; my
confidence is [1-5]/5 until [materials] are checked."

## Bindings

- **Drives →** ● The integrity findings and the confidential note of `academic-reviewer`. ● The consistency audit of `/research-review`. ● The doubt recorded against a source by `/research-sources`.
- **Satisfies →** ● The [`research-suite`](../SKILL.md) skill's reference-surface obligation (integrity detail loads selectively, beside the router).
- **Established by ↑** ● [`research-suite/SKILL.md`](../SKILL.md) (the knowledge surface this reference extends). ● [`references/rigor-mandates.md`](rigor-mandates.md) (the R4 and R6 mandates this surface operationalizes).
- **Cross-bound with ↔** ↔ [`references/external-paper-checks.md`](external-paper-checks.md) (§7 numeric sweep and §9 citation spot-check). ↔ [`references/reporting-standards.md`](reporting-standards.md) (disclosures and oversight). ↔ [`references/figure-integrity.md`](figure-integrity.md) (experimental images). ↔ `agents/citation-auditor.md` (reference existence and status).
