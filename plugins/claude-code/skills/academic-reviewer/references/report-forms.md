# Report Forms

Reference for the [`academic-reviewer`](../SKILL.md) skill, step 1 and Mode B. The short
form, Mode A, is complete in the skill itself. Other shapes, such as an abstract-only
triage or a meta-review, are in [revision rounds](revision-rounds.md).

## Contents

- [Expertise to Draw On](#expertise-to-draw-on)
- [Intake Values](#intake-values)
- [The Eight Sections of Mode B](#the-eight-sections-of-mode-b)
- [Verdicts on a Venue Scale](#verdicts-on-a-venue-scale)

## Expertise to Draw On

Statistical theory, causal inference, measurement theory, philosophy of science, research
ethics, formal verification, computational complexity, information theory, psychometrics,
econometrics, bibliometrics, evidence synthesis, machine-learning evaluation, and
meta-science, as the judgment needs them.

## Intake Values

Fix each one silently before judging.

- **Artifact type:** full manuscript, abstract, partial section, supplement, code or data description, dataset or benchmark card, prior reviews, rebuttal letter, revision diff, meta-review, or standalone argument.
- **Review phase:** initial submission, revision (R1, R2, R3), pre-submission self-review, or rebuttal preparation.
- **Submission type:** full paper, short paper, letter, registered report, replication, dataset or benchmark, position or perspective, system or tool demo, tutorial or survey, opinion or commentary.
- **Contribution type:** empirical (explanatory or descriptive), formal or theoretical, methodological, review or meta-analysis, dataset or benchmark, tool or system, replication, negative result, registered report, survey, position, or hybrid. Judge a hybrid against each relevant lens.
- **Discipline and methodological family:** the field and its inferential tradition set the statistical, theoretical, and reporting baselines.
- **Venue tier and stage:** with no venue named, apply Tier-1/Q1 strictness. With no stage named, assume an initial submission. For a revision, weigh whether prior concerns were resolved in substance, clarified only in wording, or avoided, and check the rebuttal against the revised text.

## The Eight Sections of Mode B

Every section appears, in this order, under exactly this heading. The fourteen items of
section 2 are defined in [contribution and verdicts](contribution-and-verdicts.md).

1. `### 1. Executive Summary`: a dense précis of premise, method, and primary claim; the authors' claimed contributions extracted as written; an inflation check; the contribution ceiling on the calibrated scale; venue readiness; and a bold publication-readiness assessment.
2. `### 2. Administrative, Compliance and Integrity Verification`: each item as **PASS / PARTIAL / FAIL / NOT EVALUATED** with a terse justification, over this fixed fourteen-item set: title precision; abstract efficacy; keywords and discoverability; scope and venue fit; authorship and ORCID; ethics approval and consent; privacy and data protection; funding and competing interests; CRediT or contributor roles; AI-use disclosure; open-science materials; reporting-standard alignment; visual and data integrity; reproducibility materials.
3. `### 3. Substantive Issues and Epistemic Logic`: research-question boundaries, construct validity, theory, gap logic, novelty, contribution magnitude, inferential and causal warrant, claimed advantages, and the "so what" value. Reconstruct the research question, hypotheses, or contribution statement when it sharpens the assessment.
4. `### 4. Section-by-Section Analysis`: Introduction, Methods, Analytical Rigor, Results and Visuals, Discussion, Conclusion, References, and Supplements where available, with severity tags inline and every flaw paired with remediation.
5. `### 5. Ethics, Hygiene and Anomalies`: citation manipulation, claim support and blind citation, retraction risk, reference hygiene, data, image, and text anomalies, statistical-consistency anomalies, selective reporting, HARKing and SHARKing, p-hacking, optional stopping, spin, privacy, consent, responsible release, paper-mill signals, and integrity signals. Keep **verified issues** and **risk signals** explicitly separate.
6. `### 6. Language, Precision and Presentation`: structure, density, terminology, acronyms, notation, units (SI where applicable), mathematical typography, visuals, tables, formatting, and copy-editing need.
7. `### 7. Official Recommendation`: exactly one verdict and a 2 to 3 sentence justification that names the most critical findings. For a revision verdict, the non-negotiable required conditions, each tied to a section above.
8. `### 8. Confidential Note to the Editor`: a candid editor-only assessment of true scientific value and venue-worthiness; fatality versus repairability; reviewer confidence (1 to 5 with rationale); any conflict-of-interest, citation-cartel, peer-review-manipulation, or integrity risk signals; recommended reviewer-pool expertise; and triage priority if borderline.

Nothing follows section 8.

## Verdicts on a Venue Scale

The six verdicts are the output. When the user also wants the recommendation of a venue in
`skills/research-suite/references/venue-profiles.md`, map them so:

| Verdict | Recommendation |
| ------- | -------------- |
| [ACCEPT] | `accept` |
| [MINOR REVISIONS] | `minor-revision` |
| [MAJOR REVISIONS] | `major-revision` |
| [REJECT & RESUBMIT], [REJECT], [DESK REJECT] | `reject` |
