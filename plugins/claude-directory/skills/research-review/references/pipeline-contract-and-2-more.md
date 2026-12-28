## Pipeline Contract

**Pipeline position.** **Stage 11 of 13.** The sequence is `/research-ideate → /research-spec → /research-theory → /research-sources → /research-synthesis → /research-proposal → /research-design → /research-experiment → /research-analysis → /research-paper → /research-review → /research-publish → /research-disseminate`. This stage consumes the paper deliverable the paper stage wrote and emits the peer-review critique the publish stage acts on before it assembles the submission package.

**Handoff Manifest.**

- **Consumed.** The paper deliverable at the host-natural location the paper stage recorded (`paper/`, resolved per `rules/host-discovery.md`) plus, for evidence cross-checking, `{suite}/_inputs/synthesis.md` (the SOTA map and gap statement the paper's novelty claim rests on), `{suite}/_inputs/study-design.md` and `{suite}/_inputs/preregistration.md` (the frozen plan the paper's method must match), and `{suite}/_outputs/analysis.md` (the confirmed results the paper reports). The Handoff Manifest at `{suite}/_inputs/handoff-manifest.yml` per `templates/handoff-manifest.yaml` is read for the predecessor stage's attestation block.
- **Emitted.** `{suite}/_outputs/review-report.md` — the seven-axis reviewer scorecard (novelty · rigor · reproducibility · clarity · ethics · statistical review · reporting-guideline conformance), the severity-triaged required-revision list (HIGH / MEDIUM / LOW, each with a concrete-driver rationale), the reproducibility-package and re-run verdict, the citation-integrity audit, and the overall verdict (`accept` · `minor-revision` · `major-revision` · `reject`). The manifest's `invocation_sequence` increments, `downstream` names `/research-publish`, and the verification attestation records the per-finding refute-by-default outcomes and the HIGH-finding count.

**Pre-flight inquiry set.** Phase 1 (Ingest) emits the typed inquiry set per `rules/authority-inquiry.md` when the target venue and its standard are unstated and the paper does not name one (the novelty and rigor bars are venue-relative), when the paper's claimed contribution is ambiguous enough that the novelty axis cannot be scored without user approval, or when an ethics concern (undisclosed human-subjects handling, a conflict of interest the paper omits) requires the user to confirm scope before the critique proceeds. Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel, with the three-segment option annotation per `rules/interactive-questions.md` §3, when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. Scope-direction and any ethics-blocking inquiry block emission until answered.

**Pre-emission gate.** Phase 5 (Validation Gate) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate `_outputs/review-report.md` before the manifest update. The gate attestation block is recorded inside the emitted report. Failure on any bar blocks promotion until resolved per the iterate-on-failure protocol at the gate rule's §3.

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (critiquing the paper against the venue bar, scoring the seven axes, and emitting a severity-triaged required-revision list). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE reviewing in suite mode when the paper deliverable is absent or the predecessor Sequence Gate is unsatisfied — route back to `/research-paper` first; in `--paper` mode, REFUSE when no readable paper is supplied. REFUSE rewriting the paper to fix a finding: this stage critiques and prescribes revisions; the author's revision pass is a separate action, and a reviewer who silently patches the manuscript has stopped reviewing it. REFUSE accepting a claim because the paper asserts it confidently — confidence is not evidence; every passed claim traces to the manuscript's own data or a cited source (refute-by-default).

### Output Surface

In suite mode the review report lands at `{suite}/_outputs/review-report.md` per the suite-locality invariant at `rules/context-management-scratch.md` §2, never inside the paper deliverable and never inside `.apothem/plans/` outside the suite. In `--paper` mode there is no suite: the report lands where the Mode section's output location sets (`.apothem/plans/` at the project root, or the `--out` path). NEVER write a suite-mode review outside the suite folder; NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location.

### File-Authoring Contract

This stage authors no code and no host-natural deliverable — it reads the paper and the suite's evidence artifacts and writes one report. Every finding traces to a reproducible locus: the report records the manuscript section, line, figure, or table the defect sits in, and the suite artifact whose evidence the finding cross-checks against, so the author re-finds each defect without re-reading the whole paper (R2, R4).

### Structured Inquiry on Ambiguity

When uncertain about the target venue and its standard, whether a claimed contribution clears the novelty bar, whether an ethics concern blocks the critique, or whether a finding's severity is HIGH or MEDIUM at the margin, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Host-approved conventions (the venue, the citation style, the reproducibility expectations) are discovered from the paper and the suite artifacts, not invented, per `rules/host-discovery.md`. Free-form prose questions as primary input are forbidden. NEVER fabricate a finding — every required revision cites the manuscript locus it targets and the standard it fails against, or it is not a finding (R4).

## Mandates

| Discipline | Rule | Enforcement point |
| ---------- | ---- | ----------------- |
| Authoritative sources (R1) | `rules/ten-dimension-check.md` | Every passed claim traces to the manuscript's own data or a cited primary source; confidence is never accepted as evidence. |
| Reproducibility (R2) | `rules/ten-dimension-check.md` | Phase 3 re-derives the key numbers from `_outputs/analysis.md`; a result with no reproducibility path is HIGH. |
| Falsifiability (R3) | `rules/definitiveness.md` | Hypotheses scored as testable, refutable predictions; an unfalsifiable claim is a rigor defect. |
| Citation integrity (R4) | `rules/ten-dimension-check.md` | Phase 3 audits every citation against the source ledger; a phantom or mismatched citation is HIGH (dim 9). |
| Plan frozen before evidence (R5) | `rules/disclosure-ledger.md` | Confirmatory claims trace to the frozen plan; an unplanned test reported as confirmatory is a rigor defect. |
| Ethics & conflicts (R6) | `rules/authority-inquiry.md` | The ethics axis confirms human/data-privacy handling and COI declarations; an absent required declaration is HIGH. |
| Evidence strength (R7) | `rules/definitiveness.md` | An effect reported without its uncertainty is a finding; a bare p-value reported as the result is a rigor defect; Phase 2 checks the claim types and recurring appraisal errors of `external-paper-checks.md` §11, and what the study's own type has to show per `study-type-checks.md`, or `learned-model-evaluation.md` when a trained model carries the claim. |
| Authoritative inquiry | `rules/authority-inquiry.md` | Phase 1 blocks emission until the venue-standard and ethics-blocking inquiries resolve. |
| Structured inquiry | `rules/interactive-questions.md` | Every venue approval and severity-margin choice routes through the channel; free-form prose questions forbidden. |
| Adversarial verification | `agents/fact-checker.md` | Phase 4 re-derives every finding refute-by-default before it enters the required-revision list. |
| Blind re-audit | `rules/planning-techniques.md` | `--blind` runs the §6 anchoring-bias-breaking pass; findings reconciled against any prior review at Phase 4. |
| Agent orchestration | `rules/agent-orchestration.md` | Phase 3 Audit Team fan-out honors the single-message parallel-launch invariant and the return contract sized by the `audit` entry of the `agents.return_contract_tokens` setting (default 200 tokens). |
| Option annotation | `rules/interactive-questions-detail.md` | The overall verdict carries the recommended marker plus a concrete-driver rationale; each finding carries its driver. |
| The discipline's reporting standard (R9) | `skills/research-suite/references/discipline-profile.md` | Phase 2 scores the manuscript against the reporting standard the profile records; an absent or incomplete required checklist is HIGH. The guideline for each study type is listed in `skills/research-suite/references/reporting-standards.md`. Phase 3 checks the reproducibility package's completeness against `skills/research-suite/references/artifact-and-reproducibility.md`. |
| Rebuttal and recovery | `skills/research-suite/references/rebuttal-and-recovery.md` | `--rebuttal` triages every comment and checks the revised manuscript against the letter; `--recover` classifies the rejection and records one route. |
| Visual leverage | `rules/visual-leverage.md` | Phase 5 visual leverage — the seven-axis scorecard table + finding-severity table, each with the diagram metadata header. |
| Pre-emission gate | `rules/pre-emission-gate.md` | Phase 5 runs all fifteen bars against the report before the manifest update. |
