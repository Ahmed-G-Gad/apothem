## Pipeline Contract

**Pipeline position.** **Stage 7 of 13.** This stage collects no confirmatory data. The sequence is `/research-ideate → /research-spec → /research-theory → /research-sources → /research-synthesis → /research-proposal → /research-design → /research-experiment → /research-analysis → /research-paper → /research-review → /research-publish → /research-disseminate`. This stage consumes the proposal the proposal stage produced and the spec's falsifiable hypotheses, and emits the operationalized design plus the frozen analysis plan the experiment stage executes against.

**Handoff Manifest.**

- **Consumed.** The proposal `/research-proposal` produced (the framed study rationale, aims, and significance), `{suite}/_inputs/synthesis.md` (the SOTA map + literature matrix + consolidated theoretical model + explicit gap statement from `/research-synthesis`), and `{suite}/_spec/research-spec.md` (the falsifiable hypotheses, scope, inclusion/exclusion criteria, and success metrics from `/research-spec`). The Handoff Manifest at `{suite}/_inputs/handoff-manifest.yml` per `templates/handoff-manifest.yaml` is read for the predecessor stage's attestation block.
- **Emitted.** `{suite}/_inputs/study-design.md` — the operationalized predictions, the variable specification (independent / dependent / control), the sample frame, the instruments, the power analysis, and the threats-to-validity ledger; and `{suite}/_inputs/preregistration.md` — the frozen analysis plan (hypotheses, primary and secondary outcomes, control conditions, allocation and masking, statistical tests, stopping rule, multiple-comparison correction). The manifest's `invocation_sequence` increments, `downstream` names `/research-experiment`, and the attestation records the preregistration freeze timestamp.

**Pre-flight inquiry set.** Phase 1 (Ingest) emits the typed inquiry set per `rules/authority-inquiry.md` when the design type is underspecified, when the smallest effect size of interest feeding the power analysis is not grounded in the spec's success metrics or a practical-significance threshold the synthesis supplies, when the sample frame touches human or animal subjects (R6), when a hypothesis admits more than one operational measure, when masking is infeasible for a role the outcome depends on, or when a one-sided test or an unequal allocation ratio is proposed. Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel, with the three-segment option annotation per `rules/interactive-questions.md` §3, when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. Scope-direction, security/ethics-posture, and primary-outcome-naming inquiries block emission until answered.

**Pre-emission gate.** Phase 6 (Validation Gate) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against both candidate artifacts before the manifest update. The gate attestation block is recorded inside the study design. Failure on any bar blocks promotion until resolved per the iterate-on-failure protocol at the gate rule's §3.

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (operationalizing the gap into a study design and freezing the analysis plan in a preregistration). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE running design when the synthesis gap statement is absent or the predecessor Sequence Gate is unsatisfied — route back to `/research-synthesis` first. REFUSE freezing a preregistration whose hypotheses are not falsifiable predictions (R3) — a hypothesis that no observable outcome refutes is returned for restatement, never preregistered. REFUSE collecting confirmatory data within this stage: the preregistration freezes the plan *before* that collection, which belongs to `/research-experiment`. Baseline reproduction, screening runs, and pilots (Phase 3) are exploratory, are labeled so, and never enter the confirmatory analysis.

### Output Surface

The study design lands at `{suite}/_inputs/study-design.md` and the preregistration at `{suite}/_inputs/preregistration.md`, both per the suite-locality invariant at `rules/context-management-scratch.md` §2. NEVER write either artifact outside the suite folder; NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location.

### File-Authoring Contract

Every prediction, variable, and threat cites its provenance — the synthesis gap, the spec hypothesis, or the literature source ID it derives from; the citation is documentary, and no source is authored or rewritten by this command.

### Structured Inquiry on Ambiguity

When uncertain about the design type, the operational measure for a construct, the effect size feeding the power analysis, the sample frame's ethics posture, or whether a borderline hypothesis is falsifiable, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Host-approved conventions are discovered, not invented, per `rules/host-discovery.md`. Free-form prose questions as primary input are forbidden. NEVER fabricate an effect size, a sample size, or a statistical assumption — each traces to the synthesis, a spec metric, or a user-supplied value, or surfaces as a `USER-CONFIRM` placeholder (the `kind=`-tagged form) until supplied (R1, R7).
