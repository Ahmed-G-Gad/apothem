# Reporting Standards

Reference surface for the [`research-suite`](../SKILL.md) skill, read by
`/research-review` on its reporting-guideline axis, by `/research-design` and
`/research-publish` when they fix or check a study's checklist, and by the
`academic-reviewer`, `research-architect` and `manuscript-architect` skills.
Houses which published standard fits which study type, what the common ones
demand, the administrative checks, and the ethics frameworks. Loads selectively,
beside `SKILL.md`, by section.

## Contents

- [How to Use a Standard](#how-to-use-a-standard)
- [Standards and Where They Live](#standards-and-where-they-live)
- [Extensions for Artificial Intelligence](#extensions-for-artificial-intelligence)
- [Standard by Study Type](#standard-by-study-type)
- [What the Common Standards Demand](#what-the-common-standards-demand)
- [Administrative Checks](#administrative-checks)
- [Ethics Frameworks and Oversight](#ethics-frameworks-and-oversight)
- [Verification Venues and Open Practice](#verification-venues-and-open-practice)
- [Currentness](#currentness)
- [Bindings](#bindings)

This surface adds operational detail to an existing rigor mandate: it
operationalizes **R9 — The discipline's own reporting standard**, with the oversight
rules serving **R6 — Ethics & conflicts**. It introduces no new R-mandate; R1–R10 is
a closed set of ten. The facts below were last checked on 2026-12-27. The live
version governs: open the issuing body's page before a checklist is applied in full.
Severity tags follow [`study-type-checks.md`](study-type-checks.md).

## How to Use a Standard

A reporting standard does not make weak science strong, but poor reporting makes
strong science impossible to verify. Ask four questions: which standard fits the
study type; are its required elements present; are the omissions cosmetic or do they
impair validity; and does the venue add requirements?

## Standards and Where They Live

| Standard | Scope | Home |
| -------- | ----- | ---- |
| EQUATOR Network | Library of health-research guidelines, the first stop | <https://www.equator-network.org/reporting-guidelines/> |
| CONSORT 2025 and SPIRIT 2025 | Randomized trials (30 items) and trial protocols (34 items) | <https://www.consort-spirit.org/> |
| PRISMA 2020, with its protocol, search and scoping extensions | Systematic reviews (27 items) | <https://www.prisma-statement.org/> |
| STROBE | Observational studies | <https://www.equator-network.org/reporting-guidelines/strobe/> |
| STARD 2015 | Diagnostic accuracy (30 items) | <https://www.equator-network.org/reporting-guidelines/stard/> |
| TRIPOD+AI | Prediction models, learned or not | <https://www.tripod-statement.org/> |
| ARRIVE 2.0 | Animal research | <https://arriveguidelines.org/> |
| CARE | Case reports | <https://www.care-statement.org/> |
| CHEERS 2022 | Economic evaluations | <https://www.ispor.org/heor-resources/good-practices/cheers> |
| TIDieR | Description of an intervention | <https://www.equator-network.org/reporting-guidelines/tidier/> |
| SQUIRE 2.0 | Quality improvement | <https://www.squire-statement.org/> |
| COREQ and SRQR | Qualitative research | <https://www.equator-network.org/> |
| MDAR | Life-sciences materials, design, analysis and reporting | <https://doi.org/10.1073/pnas.2103238118> |
| JARS | Psychology, quantitative and qualitative tracks | <https://apastyle.apa.org/jars> |
| GRADE | Certainty of evidence | <https://www.gradeworkinggroup.org/> |
| RoB 2, ROBINS-I, QUADAS-2, AMSTAR 2 | Bias in trials, non-randomized studies, diagnostic studies, and the quality of reviews | <https://www.riskofbias.info/> |
| ICMJE | Authorship, disclosure, registration | <https://www.icmje.org/> |
| COPE | Publication ethics | <https://publicationethics.org/> |
| CRediT | Contributor roles | <https://credit.niso.org/> |

Easy to overlook: SAGER (sex and gender; unjustified pooling or conflating the two is
a reporting flag scaled to how central it is), RECORD (routinely collected health
data, on top of STROBE), GRIPP2 (patient and public involvement), and SAMPL
(statistical reporting).

## Extensions for Artificial Intelligence

When a health or clinical study centres on a learned model, an extension applies on
top of the base standard. A base and its extension carry separate versions.

| Extension | Applies to | Status when checked |
| --------- | ---------- | ------------------- |
| TRIPOD+AI | Prediction models | 2024, *BMJ* |
| TRIPOD-LLM | Studies of large language models | 2025, *Nature Medicine* 31:60-69; 19 main items and 50 subitems; a living guideline |
| STARD-AI | Diagnostic accuracy with a learned model | 2025, *Nature Medicine* 31:3283-3289; adds 14 items and modifies 4 of the 30 STARD items |
| PROBAST+AI | Risk of bias in prediction models | 2025, *BMJ* 388:e082505; 16 signalling questions for development and 18 for evaluation |
| CONSORT-AI and SPIRIT-AI | Trials and protocols of an intervention that contains a model | 2020; built on CONSORT 2010 and SPIRIT 2013 |
| DECIDE-AI | Early live clinical evaluation of decision support | 2022 |
| CLAIM | Medical imaging | Updated 2024 |
| REFORMS | Any science that rests on machine learning | 2024, *Science Advances* |

**Alignment gap.** The 2025 editions of CONSORT and SPIRIT carry no items for an
intervention that contains a model, and no aligned extension was found on the date
above. Apply the 2020 extension items beside the current base until one is
published. Those editions also carry no item on the use of such tools in the
study's own conduct or writing, so that disclosure rests on journal policy and the
authors. Raise it when a design uses a model to generate data, analyse data, or draft
text.

## Standard by Study Type

| Study type | Base | Add |
| ---------- | ---- | --- |
| Randomized trial | CONSORT 2025 | CONSORT-AI for a model-based intervention; RoB 2 |
| Trial protocol | SPIRIT 2025 | SPIRIT-AI |
| Observational | STROBE | RECORD for routine data; ROBINS-I for a causal claim |
| Diagnostic accuracy | STARD 2015 | STARD-AI; QUADAS-2 |
| Prediction model | TRIPOD+AI | PROBAST+AI; calibration |
| Language model in health care | TRIPOD-LLM | The contamination checks in `learned-model-evaluation.md` |
| Medical imaging with a model | CLAIM | The base standard of the design |
| Science based on machine learning | REFORMS | The leakage table in `learned-model-evaluation.md` |
| Systematic review | PRISMA 2020 | AMSTAR 2, risk-of-bias tools, GRADE |
| Animal research | ARRIVE 2.0 | |
| Case report | CARE | |
| Economic evaluation | CHEERS 2022 | |
| Quality improvement | SQUIRE 2.0 | |
| Intervention description | TIDieR | |
| Qualitative | COREQ or SRQR | |
| Psychology | JARS | |
| Life sciences | MDAR | |
| Data stewardship | FAIR | |

A field outside this table has its own standard or none; find it per
[`discipline-profile.md`](discipline-profile.md) and record the search when none
exists.

## What the Common Standards Demand

- **Trials (CONSORT 2025).** Registration; eligibility, interventions and outcomes;
  the sample-size rationale; sequence generation and concealment; masking;
  participant flow; numbers analysed by group; effects with uncertainty; harms;
  deviations. A model-based intervention adds intended use and its place in the care
  pathway, input handling, human interaction, error analysis, and the algorithm
  version. Missing concealment or unclear attrition [MAJOR]; an unregistered trial or
  outcome switching up to [CRITICAL]; missing adverse events [MAJOR] to [CRITICAL].
- **Systematic reviews (PRISMA 2020).** Question and eligibility; protocol and
  registration; the full search strategy; screening; extraction; risk of bias;
  synthesis; heterogeneity and sensitivity; certainty; the flow diagram; exclusions
  with reasons. No search strategy [MAJOR]; no risk-of-bias appraisal [CRITICAL] for
  synthesis claims; pooling of heterogeneous studies [CRITICAL] when central; no
  protocol [MAJOR] unless a scoping review justifies it.
- **Observational studies (STROBE).** Design named; setting, participants, variables
  and sources; bias and confounding; missingness; adjusted and unadjusted estimates;
  limitations. Ambiguous criteria or unjustified confounders [MAJOR]; causal claims
  without identification [CRITICAL].
- **Prediction (TRIPOD+AI).** Target population and intended use; outcome and
  horizon; predictors and their timing; missingness; sample-size justification;
  validation strategy; discrimination and calibration; the full specification or
  access to it. No external validation under a deployment claim [CRITICAL]; no
  calibration [MAJOR]; missing specification [MAJOR] to [CRITICAL]; the wrong split
  unit [CRITICAL].
- **Qualitative (COREQ, SRQR).** Reflexivity; selection; setting and method; the
  guide; transcription; coding; themes grounded in data with excerpts; negative
  cases; transferability. No coding description or excerpts [MAJOR]; identifiable
  quotations in a sensitive context [CRITICAL].

## Administrative Checks

- **Authorship.** A coherent list and affiliations; roles where the venue requires
  them; thanks for help that does not meet authorship; writing, statistical, sponsor
  and tool assistance disclosed. Mismatched expertise, inconsistent affiliations or a
  sponsor with no declared role are risk signals, not proof. Incomplete disclosure
  blocks accountability, so request the roles. [MAJOR]
- **Funding and competing interests.** The source; the sponsor's role in design,
  analysis, reporting and the decision to publish; financial ties, equity and patents;
  ownership of a tool or dataset under test. A conflict is not misconduct; the issue
  is disclosure and management. [MAJOR]
- **Use of AI tools.** Policies differ by venue and change, so open the current one.
  Check the use, the tool and its scope, the authors' acceptance of responsibility,
  exposure of confidential data, and verification of generated content. The common
  norm: a generative tool cannot be an author, and substantive use is disclosed with
  the authors fully responsible. The ICMJE Recommendations gained a separate section
  on this in January 2026. Nonexistent references, content that does not match the
  data, image artifacts and leftover chatbot text are signals for the editor, never a
  finding alone. Never accuse from style.
- **Visuals and tables.** Captions that stand alone; units and denominators; labelled
  axes and uncertainty; group sizes; no unjustified truncation or distortion. The full
  floor is in [`figure-integrity.md`](figure-integrity.md).
- **References.** Claims trace to sources that support them; retracted work is not
  cited as sound; preprints are labelled; identifiers and versions are right; no
  predatory outlet anchors a claim; self-citation is proportionate.
- **Title and abstract.** Lower the compliance rating for causality with no
  identification, impact claims with no outcome evidence, a missing sample size or
  central result, an unsupported "first", or an unqualified superlative.

## Ethics Frameworks and Oversight

- **Declaration of Helsinki, 2024 revision**, adopted 19 October 2024: the principal
  international statement for medical research with human participants and, per the
  World Medical Association, the only official version. It speaks of participants, not
  subjects, makes scientific integrity explicit, strengthens protection of vulnerable
  groups, and refers to the Declaration of Taipei for databases and biobanks.
  <https://www.wma.net/policies-post/wma-declaration-of-helsinki/>
- **Belmont Report**, 1979: respect for persons, beneficence, justice.
- **CIOMS 2016**: international ethical guidelines for health-related research.
- **The Common Rule and national equivalents**: confirm which regime applies.
- **Data-protection law** (for example the GDPR in the EU and EEA, HIPAA for covered
  entities in the US): lawful basis, special categories, transfers. It is separate
  from ethics approval and adds to it. A cross-border design can trigger several.
- **CARE principles**: collective benefit, authority to control, responsibility and
  ethics for Indigenous and community-controlled data.

A reviewer does not decide legal compliance. Frame a gap as an issue of research
governance and readiness to publish, and recommend that the editor confirm approvals
that are central and undocumented.

**Oversight checklist.** Approval number or exemption; consent or waiver; recruitment
and compensation; risk and benefit; safeguards for vulnerable groups; confidentiality
and de-identification; permission for secondary data; community governance;
adverse-event monitoring; responsible release. No ethics statement for low-risk
public data [MINOR] to [MAJOR]; no approval or waiver for identifiable human-subjects
research [CRITICAL]; no explanation of consent [MAJOR] to [CRITICAL]; sensitive data
without governance, or missing safeguards where risk is plausible, [CRITICAL].

**Privacy.** Identifiers and quasi-identifiers; re-identification risk in small
populations; sensitive attributes; minimization; the scope and withdrawal of consent;
controlled access; the residual risk of synthetic data; takedown; cross-border
transfer.

## Verification Venues and Open Practice

PubMed (biomedical), the EQUATOR Network (guidelines), OpenAlex and Crossref (all
fields), Web of Science and Scopus (subscription), Dimensions (part free), and
preprint servers, whose content is not peer reviewed and is labelled so. Repositories
include OSF, Zenodo, Dryad, Figshare and Software Heritage; check the record itself
when a paper names one.

Open practice is calibrated to the researcher's stage and the venue: preregistration,
registered reports, shared data and code with a clear licence, and the reporting
standard followed from the protocol on, not added at write-up.

## Currentness

Open the official page of the venue or the standard first, prefer primary sources,
check the update date, compare sources that conflict, cite the one used, and state the
limit. When it was verified: "I verified the current author instructions on the
venue's page on [date]." When it was not: "I cannot confirm the current version; the
comments below use general expectations." Never infer a venue's rules from memory when
a current source is needed: its aims and scope, article type, length limits, required
checklists, data, code and tool policies, ethics and conflict rules, anonymization,
artifact rules, review criteria and licences.

## Bindings

- **Drives →** ● The reporting-guideline axis of `/research-review`. ● The reporting-standard entry in a suite's discipline profile. ● The administrative table of `academic-reviewer`, the declarations of `manuscript-architect`, and the protocol of `research-architect`.
- **Satisfies →** ● The [`research-suite`](../SKILL.md) skill's reference-surface obligation (reporting detail loads selectively, beside the router).
- **Established by ↑** ● [`research-suite/SKILL.md`](../SKILL.md) (the knowledge surface this reference extends). ● [`references/rigor-mandates.md`](rigor-mandates.md) (the R9 and R6 mandates this surface operationalizes).
- **Cross-bound with ↔** ↔ [`references/discipline-profile.md`](discipline-profile.md) (where the chosen standard is recorded). ↔ [`references/study-type-checks.md`](study-type-checks.md) (what each design owes, beyond reporting). ↔ [`references/submission-readiness.md`](submission-readiness.md) (the checklist before submission). ↔ [`references/integrity-signals.md`](integrity-signals.md) (what an undisclosed gap is called). ↔ `skills/document-authoring/references/authorship-and-declarations.md` (how the declarations are written).
