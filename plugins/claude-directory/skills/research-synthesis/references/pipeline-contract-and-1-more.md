## Pipeline Contract

**Pipeline position.** **Stage 5 of 13.** The sequence is `/research-ideate → /research-spec → /research-theory → /research-sources → /research-synthesis → /research-proposal → /research-design → /research-experiment → /research-analysis → /research-paper → /research-review → /research-publish → /research-disseminate`. This stage consumes the source corpus the discovery stage assembled and emits the synthesis the proposal stage builds on before the design stage operationalizes it into testable predictions.

**Handoff Manifest.**

- **Consumed.** `{suite}/_inputs/source-ledger.md` (the ranked, screened, dedup'd source index from `/research-sources`) plus the per-source extractions under `{suite}/sources/<id>.md`. The Handoff Manifest at `{suite}/_inputs/handoff-manifest.yml` per `templates/handoff-manifest.yaml` is read for the predecessor stage's attestation block.
- **Emitted.** `{suite}/_inputs/synthesis.md` — the SOTA map, the literature matrix, the certainty-of-evidence ratings, the consolidated theoretical model, the contested-findings ledger, and the explicit one-sentence gap statement. The manifest's `invocation_sequence` increments, `downstream` names `/research-proposal`, and the verification attestation records the per-claim refute-by-default outcomes.

**Pre-flight inquiry set.** Phase 1 (Ingest) emits the typed inquiry set per `rules/authority-inquiry.md` when the comparison dimensions for the literature matrix are underspecified, when two sources contest a load-bearing finding with comparable authority, or when the gap statement admits more than one defensible framing. Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel, with the three-segment option annotation per `rules/interactive-questions.md` §3, when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. Scope-direction and naming-of-the-gap inquiries block emission until answered.

**Pre-emission gate.** Phase 5 (Validation Gate) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate `_inputs/synthesis.md` before the manifest update. The gate attestation block is recorded inside the emitted synthesis. Failure on any bar blocks promotion until resolved per the iterate-on-failure protocol at the gate rule's §3.

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (producing a SOTA map, a literature matrix, and an explicit gap statement from the collected source corpus). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE running synthesis when the source ledger is empty or the predecessor Sequence Gate is unsatisfied — route back to `/research-sources` first. REFUSE asserting a finding as established SOTA when adversarial verification leaves it contested — contested findings land in the contested-findings ledger with both positions and their evidence, never collapsed into a false consensus.

### Output Surface

The synthesis artifact lands at `{suite}/_inputs/synthesis.md` per the suite-locality invariant at `rules/context-management-scratch.md` §2. NEVER write the synthesis outside the suite folder; NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location.

### File-Authoring Contract

Every map entry and matrix cell cites its source by ledger ID; the citation is documentary (the ledger's permalinked URL, author or organization, access date), and the source itself is never authored or rewritten by this command.

### Structured Inquiry on Ambiguity

When uncertain about the literature-matrix comparison dimensions, the resolution of a contested finding, the operative scope of the gap statement, or whether a borderline claim is corroborated or contested, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Host-approved conventions are discovered, not invented, per `rules/host-discovery.md`. Free-form prose questions as primary input are forbidden. NEVER fabricate a citation — every synthesized claim traces to a real source ID in the ledger or is marked unverified in the contested-findings ledger (R1, R4).
