## Pipeline Contract

**Pipeline position.** **Stage 8 of 13.** The sequence is `/research-ideate → /research-spec → /research-theory → /research-sources → /research-synthesis → /research-proposal → /research-design → /research-experiment → /research-analysis → /research-paper → /research-review → /research-publish → /research-disseminate`. This stage consumes the operationalized design and the frozen analysis plan the design stage produced and emits the raw data plus the provenance the analysis stage consumes.

**Handoff Manifest.**

- **Consumed.** `{suite}/_inputs/study-design.md` (the operationalized predictions, variables, controls, sample, instruments, and threats-to-validity from `/research-design`) and `{suite}/_inputs/preregistration.md` (the frozen analysis plan per R5). The Handoff Manifest at `{suite}/_inputs/handoff-manifest.yml` per `templates/handoff-manifest.yaml` is read for the predecessor stage's attestation block. The register row of a contingency that fires is read from `{suite}/_inputs/proposal.md` §4.
- **Emitted.** `{suite}/_outputs/experiment-log.md` (the timestamped protocol trace), the raw data at a host-natural location discovered per `rules/host-discovery.md` (e.g. `data/`), and `{suite}/_outputs/reproducibility-manifest.md` (the environment snapshot, the seed, the protocol log, and the version pins per R2). The manifest's `invocation_sequence` increments, `downstream` names `/research-analysis`, and the attestation records the protocol-adherence-vs-deviation outcome.

**Pre-flight inquiry set.** Phase 1 (Pre-Run Validation) emits the typed inquiry set per `rules/authority-inquiry.md` when the raw-data destination is undeclared (a real-world path binding per the Infrastructure inquiry category), when the seed source is unspecified for a stochastic protocol, when the protocol step the design names cannot execute as written, or when execution would touch human-subject, animal, or private data the ethics declaration does not yet cover (R6). Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel, with the three-segment option annotation per `rules/interactive-questions.md` §3, when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. Infrastructure (data destination), security (data-privacy posture), and any human-subject inquiry block emission until answered.

**Pre-emission gate.** Phase 5 (Validation Gate) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate `_outputs/experiment-log.md` and `_outputs/reproducibility-manifest.md` before the manifest update. The gate attestation block is recorded inside the emitted experiment log. Failure on any bar blocks promotion until resolved per the iterate-on-failure protocol at the gate rule's §3.

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (executing the preregistered protocol and recording raw data with reproducible provenance). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE running the experiment when the study design or the preregistration is absent or the predecessor Sequence Gate is unsatisfied — route back to `/research-design` first. REFUSE editing `_inputs/preregistration.md` to match the executed run — the analysis plan is frozen, and a deviation from it is disclosed in the experiment log, never erased (R5). REFUSE recording a confirming observation while discarding a null or failed trial — every trial enters the log (R3).

### Output Surface

The experiment log and reproducibility manifest land at `{suite}/_outputs/experiment-log.md` and `{suite}/_outputs/reproducibility-manifest.md` per the suite-locality invariant and the `_outputs/` durable-emission surface at `rules/context-management-scratch.md` §2. The raw data lands at a host-natural location discovered per `rules/host-discovery.md` (e.g. `data/`), never inside `.apothem/plans/`. NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location.

### File-Authoring Contract

Raw-data artifacts at host-natural locations follow the host's discovered naming conventions per `rules/host-discovery.md`. Every recorded observation carries its provenance inline (timestamp, protocol step, instrument, seed where stochastic); the recording is documentary and append-only — an observation, once logged, is never silently rewritten.

### Structured Inquiry on Ambiguity

When uncertain about the raw-data destination, the seed source for a stochastic protocol, the resolution of a protocol step that cannot execute as written, or whether execution touches data the ethics declaration does not cover (R6), route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Host-approved data layouts are discovered, not invented, per `rules/host-discovery.md`. Free-form prose questions as primary input are forbidden. NEVER fabricate a data point, NEVER invent a real-world data path, and NEVER guess a version pin — an unrecorded environment fact is a reproducibility hole, marked as such in the manifest, not papered over.
