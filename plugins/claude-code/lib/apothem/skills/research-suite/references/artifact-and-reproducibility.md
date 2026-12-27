# Artifacts and Reproducibility

Reference surface for the [`research-suite`](../SKILL.md) skill, read by
`/research-review` on its reproducibility axis, by `/research-publish` when it
checks what will be released, and by the `academic-reviewer` skill. Houses the
evidence that code, data, a simulation, a proof or a system can be checked by
someone else. Loads selectively, beside `SKILL.md`, by section.

## Contents

- [Terms](#terms)
- [Evidence Ladder](#evidence-ladder)
- [Could Someone Else Reproduce It](#could-someone-else-reproduce-it)
- [Availability Statements](#availability-statements)
- [Preregistration and Registered Reports](#preregistration-and-registered-reports)
- [Artifact Review](#artifact-review)
- [Software, Simulation, Formal and Security Work](#software-simulation-formal-and-security-work)
- [Work Without Computation](#work-without-computation)
- [Analyst Discretion](#analyst-discretion)
- [When a Defect Is Critical](#when-a-defect-is-critical)
- [Bindings](#bindings)

This surface adds operational detail to an existing rigor mandate: it
operationalizes **R2 — Reproducibility**, with the availability rules serving
**R8 — Open, findable outputs**. It introduces no new R-mandate; R1–R10 is a
closed set of ten. The short pointer list for a paper nobody reruns is in
[`external-paper-checks.md`](external-paper-checks.md) §8. Severity tags follow
[`study-type-checks.md`](study-type-checks.md).

## Terms

*Reproducibility*: an independent analyst obtains the same results from the same
data, code and methods. *Replicability*: an independent study tests whether the
finding recurs with new data or a new implementation. *Robustness*: the finding
persists under reasonable alternative specifications. *Reuse*: others can understand
the artifact and use it for new work under a clear licence. Some communities swap
the first two; follow the venue's definitions and note the mapping.

## Evidence Ladder

| Rung | What the paper offers | Reading |
| ---- | --------------------- | ------- |
| None | No statement | A major defect for empirical work |
| Verbal | "Available on request" | Usually insufficient without an ethical or legal reason |
| Partial | Some files | Name what is missing |
| Versioned | A repository with a DOI or commit hash, a licence and documentation | Acceptable for most work |
| Executable | Environment, scripts, seeds, expected outputs, tests | Strong |
| Independently verified | Another party obtained the results | Strongest |

## Could Someone Else Reproduce It

From the manuscript and its declared supplements alone? Name each missing element:
seeds; the whole preprocessing pipeline and its order (fitting it before the split
is also leakage); exclusion criteria and their order; how splits were made; the
search space and the selected hyperparameters; software versions and dependencies;
hardware; proprietary components; manual curation; decisions taken after results;
the data dictionary; analysis scripts; deviations; lockfiles or containers.

## Availability Statements

- **Data.** Repository, DOI or accession; data dictionary; variable definitions and
  units; raw or analysis-ready; inclusion flow; missingness codes; preprocessing
  scripts; licence; restrictions with their reason and a controlled-access route;
  de-identification; takedown. Restricted access is acceptable when privacy,
  consent, law, community governance or safety justifies it, with the most openness
  that remains possible: synthetic or de-identified examples, a codebook, the access
  procedure and scripts. [MAJOR] when absent.
- **Code.** A repository plus a permanent snapshot (DOI, tag or commit hash);
  licence; README; a dependency file (`requirements.txt`, `environment.yml`,
  `Dockerfile`, `pyproject.toml`); scripts in pipeline order; preprocessing code;
  seeds; runtime and hardware; tests; outputs linked to tables; versions for
  software, models and interfaces. Red flags: code promised after acceptance; an
  unversioned repository; hidden preprocessing; a hosted model with no version.
- **Materials and protocols.** The study protocol or analysis plan; instruments,
  guides and stimuli; randomization scripts; treatment manuals; codebooks; consent
  materials where they can be published; documented deviations.
- **Citation.** Cite datasets and software as scholarly objects: maintainer, title,
  version, persistent identifier, access date for a resource that changes, licence.
  "We used Python and public data" is inadequate.

Directives, not generalities: add the missing statement with identifiers, access and
reuse terms; provide or label the protocol; complete the environment; report seeds or
justify nondeterminism; expose the path from raw data to analysis; behind a
proprietary barrier offer a substitute (codebook, synthetic data, controlled access);
add licences.

## Preregistration and Registered Reports

Check the registration's address, registry, date and status; whether it came before
data collection or analysis; primary apart from secondary outcomes; deviations and
their reasons; exploratory labels; and adherence to Stage 1 for a registered report.
Identifiers include OSF, AsPredicted, ClinicalTrials.gov, PROSPERO, ISRCTN and a
statistical analysis plan. Compare outcomes, exclusions, covariates and subgroups
with the protocol; an unexplained deviation is major or critical by how central it
is. Do not demand preregistration in every field; weigh it for confirmatory,
clinical, intervention or high-stakes claims.

The TOP guidelines cover verifiability through data, code, materials,
preregistration and replication. FAIR covers metadata, persistent identifiers,
access and licences. Do not force open release where ethics requires restriction.

## Artifact Review

Give each area PASS, PARTIAL or FAIL: availability (link, version, licence,
snapshot); installability; reproduction of tables and figures; documentation; a
visible path from raw to clean data; complete configuration; tests; maintenance. The
ACM badges, version 1.1, are Available, Functional, Reusable, Results Reproduced (a
different team, the authors' artifacts) and Results Replicated (a different team, an
independent artifact); confirm the venue's own ladder. Related checklists include the
machine-learning reproducibility checklist and DOME for supervised learning in the
life sciences.

Never imply that an artifact was opened, run or inspected when it was not. Write:
"the manuscript states that code is available, but I did not independently inspect or
execute the repository."

## Software, Simulation, Formal and Security Work

- **Software and tools.** Problem and users; architecture; comparison with existing
  tools; installability; runtime and scale; reliability and security; usability
  evidence for user-facing claims; case studies that are not trivial; documentation,
  tests, licence and maintenance. A tool with no evidence that it improves outcomes
  over alternatives needs a task-based evaluation, a benchmark or a user study.
  [MAJOR]
- **Simulation and computational models.** Reproducible equations or algorithms;
  parameters justified by theory, data or sensitivity; initial and boundary
  conditions; generator and seeds; number of runs; sensitivity to structure;
  calibration against observed data for an empirical claim; propagation of
  uncertainty; code. Red flags: arbitrary untested parameters; simulation offered as
  empirical validation without calibration; one illustrative run as a general result.
- **Formal and theoretical work.** Precise, non-circular definitions; explicit,
  plausible assumptions; scoped theorems; complete proofs or correct lemma citations;
  edge cases and counterexamples; consistent notation; claims within the proven
  results. For theory of computation, optimization, verification, cryptography and
  learning theory, add assumption economy, tightness against lower bounds, and correct
  complexity and reduction arguments, with machine-checkable artifacts (`Coq`, `Lean`,
  `Isabelle`, `Agda`) where feasible. An unstated assumption used in a proof is stated,
  defended, and the theorem re-scoped. [MAJOR]
- **Security, privacy and safety.** Threat model; attack surface; baselines against
  known attacks; responsible disclosure; formal privacy definitions where claimed;
  red-team evaluation; mitigation of misuse; release strategy. A capability with
  plausible misuse and no threat model or release rationale needs a safety analysis
  before publication. [CRITICAL]
- **Cost.** Asymptotic complexity, memory, wall-clock time, hardware and precision,
  training and inference compute, search budget, and scaling beyond toy sizes. Energy
  or carbon figures only with their assumptions. An accuracy gain at impractical cost
  is not a general advance.

## Work Without Computation

For qualitative, historical, legal or interpretive work, reproducibility means that
a reader can retrace the reasoning: traceable evidence, available sources, precise
citation, archival identifiers, translation method, an audit trail of the
interpretation, reflexivity, and data protection. It does not mean that two readers
reach the same interpretation.

## Analyst Discretion

Guard against the garden of forking paths: disclose exploratory analyses, failed
experiments, alternative specifications, stopping rules, exclusions,
transformations and changed outcomes. Threats include outcome switching, selective
reporting, flexible exclusions, optional stopping, choosing favourable benchmarks,
and tuning prompts on test data. When the discretion is material, a multiverse or
specification-curve analysis is the strongest remedy. [MAJOR]

## When a Defect Is Critical

- The main contribution is a dataset, benchmark, tool, model or pipeline with no
  artifact access or documentation.
- The analysis cannot be judged from prose, and no code or protocol exists.
- Readiness for deployment is claimed with no evidence a reader can inspect.
- Key results depend on undisclosed preprocessing or proprietary data with no
  substitute.
- A supplied artifact contradicts the manuscript, verified directly.

## Bindings

- **Drives →** ● The reproducibility axis of `/research-review`. ● The release checks of `/research-publish`. ● The reproducibility review template and the fourteenth administrative check of `academic-reviewer`.
- **Satisfies →** ● The [`research-suite`](../SKILL.md) skill's reference-surface obligation (artifact detail loads selectively, beside the router).
- **Established by ↑** ● [`research-suite/SKILL.md`](../SKILL.md) (the knowledge surface this reference extends). ● [`references/rigor-mandates.md`](rigor-mandates.md) (the R2 and R8 mandates this surface operationalizes).
- **Cross-bound with ↔** ↔ [`references/external-paper-checks.md`](external-paper-checks.md) (§8, the short pointer list). ↔ [`references/submission-readiness.md`](submission-readiness.md) (availability statements before submission). ↔ [`references/learned-model-evaluation.md`](learned-model-evaluation.md) (leakage and disclosure for models). ↔ [`references/integrity-signals.md`](integrity-signals.md) (what an unexplained mismatch is called).
