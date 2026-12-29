## Pipeline Contract

**Pipeline position.** **Stage 6 of 13.** The sequence is `/research-ideate → /research-spec → /research-theory → /research-sources → /research-synthesis → /research-proposal → /research-design → /research-experiment → /research-analysis → /research-paper → /research-review → /research-publish → /research-disseminate`. This stage consumes the synthesized gap and the theoretical framework and emits the plan-of-record the design stage operationalizes into a frozen study design. When the work has no funding or approval step, this stage is skipped with the reason recorded in the manifest's `research.skipped-stages`, and `/research-design` follows the synthesis.

**Handoff Manifest.**

- **Consumed.** `{suite}/_inputs/synthesis.md` (the SOTA map + explicit gap statement from `/research-synthesis`) and `{suite}/_inputs/theory.md` (the theoretical framework + impact-pathway anchor from `/research-theory`; absent when the manifest's `research.skipped-stages` records that stage as skipped, and the frame then comes from the spec and the synthesis). The Handoff Manifest at `{suite}/_inputs/handoff-manifest.yml` per `templates/handoff-manifest.yaml` is read for the predecessor stage's attestation block.
- **Emitted.** `{suite}/_inputs/proposal.md` — the aims hierarchy, the feasibility assessment, the resource / timeline / risk register with its contingencies, the use and impact path, the preregistration plan, the data management and sharing plan, and the reporting-standard pre-selection; with a supplied funder call, also `{suite}/_inputs/call-requirements.md`. The manifest's `invocation_sequence` increments, `downstream` names `/research-design`, and the attestation records R5 / R9 / R10 / R6 / R8 coverage.

**Pre-flight inquiry set.** Phase 1 (Ingest) emits the typed inquiry set per `rules/authority-inquiry.md` when an aim's achievability rests on a resource the suite has not recorded, when the preregistration registry is unnamed, when the reporting standard admits more than one choice, when the ethics feasibility requires a fact the user alone holds, when a named funder call lacks its text or states no tool-use policy, when supplied budget lines do not reconcile, when no source sets the data repository or retention period, or when a contingency's responsible role is unrecorded. Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel, with the three-segment option annotation per `rules/interactive-questions.md` §3, when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. Scope-direction, security (data-handling feasibility), preregistration-registry, and tool-use-policy inquiries block emission until answered.

**Pre-emission gate.** Phase 5 (Validation Gate) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate `_inputs/proposal.md` before the manifest update. The gate attestation block is recorded inside the emitted proposal. Failure on any bar blocks promotion until resolved per the iterate-on-failure protocol at the gate rule's §3.

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (building the aims hierarchy, the feasibility assessment, the resource / timeline / risk register with its contingencies, the use and impact path, the preregistration plan, the data management and sharing plan, and the reporting-guideline pre-selection from the synthesis and theory, plus the call-requirement matrix and the standalone resubmission path). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE building the proposal when the synthesis or theory is absent or the predecessor Sequence Gate is unsatisfied — route back to `/research-synthesis` first. REFUSE committing an aim whose achievability the feasibility assessment cannot support — an infeasible aim is re-scoped or surfaced as a risk, never carried as an aim. REFUSE fabricating an ethics fact, a resource cost, or a registry name — these are gathered from the suite or user inquiry (R6). REFUSE supplying a funder's requirement, limit, date, criterion, rate, or cap from recall: the supplied call text or the user is the only source. REFUSE drafting funder-facing narrative (significance, innovation, approach, aims-page prose): this command emits a plan-of-record, and the call-requirement matrix tells the user what each section of their own draft MUST answer.

### Output Surface

The proposal artifact lands at `{suite}/_inputs/proposal.md` per the suite-locality invariant at `rules/context-management-scratch.md` §2; the `--resubmission` response lands at `{suite}/_outputs/resubmission-response.md`. NEVER write the proposal outside the suite folder; NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location.

### File-Authoring Contract

Every aim traces to the explicit gap statement, every risk to a named constraint, every impact-pathway link to the theory of change; the preregistration plan names the registry it will be deposited to.

### Structured Inquiry on Ambiguity

When uncertain about an aim's achievability, a resource estimate, the preregistration registry, the reporting-standard selection, or an ethics-feasibility fact, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Host-approved conventions are discovered, not invented, per `rules/host-discovery.md`. Free-form prose questions as primary input are forbidden. NEVER fabricate an authoritative datum — a resource cost, an ethics-approval pathway, a registry name, a funding figure, or a funder requirement is discovered from the suite or the supplied call text, or inquired from the user, never guessed (R6, and the authority-before-invention floor at `rules/authority-inquiry.md`).

## Output

| Artifact | Path | Purpose |
| -------- | ---- | ------- |
| Proposal | `{suite}/_inputs/proposal.md` | The promoted plan-of-record + aims hierarchy + feasibility + resource/timeline/risk register with contingencies + use and impact path where warranted + preregistration plan + data management and sharing plan + reporting-standard pre-selection, ready for `/research-design`. |
| Call-requirement matrix | `{suite}/_inputs/call-requirements.md` | Optional Phase 1 working file, built when `--call` supplies a funder call: each requirement mapped to its proposal section, draft location, and status. |
| Handoff Manifest | `{suite}/_inputs/handoff-manifest.yml` | Updated at Phase 5 with `downstream: /research-design` and the R5 / R9 / R10 / R6 / R8 attestation block. |
| Resubmission response | `{suite}/_outputs/resubmission-response.md` | `--resubmission` only: the limits rows, the revision matrix, and the propagation check. No manifest update. |

The `proposal.md` carries these sections: `## §1 Objectives & Gap Anchor` (the high-level goal traced to the explicit gap statement); `## §2 Aims Hierarchy` (in the funder's or field's form; by default SMART, each aim with its S/M/A/R/T attributes); `## §3 Feasibility Assessment` (each aim's achievability against resources and constraints); `## §4 Resource / Timeline / Risk Register` (resource demand, timeline, and risk → mitigation register, with the stress test, the contingency records, and any budget reconciliation); `## §5 Preregistration Plan` (the registry, the freeze-before-collection contract; R5); `## §6 Contribution and Impact` (the contribution claim, and the outputs → outcomes → use route diagram where warranted; R10); `## §7 Reporting-Guideline Pre-Selection & Ethics Feasibility` (the reporting standard per R9, the data management and sharing plan per R8, the rigor floor and reproducibility-evidence outputs pre-committed to the target-venue ambition per `skills/research-suite/references/advancement-gate.md`, and the ethics considerations per R6); `## §8 Validation Gate Outcome` (the Phase 5 gate attestation); `## §Bindings`.
