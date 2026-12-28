## Pipeline Contract

**Pipeline position.** **Stage 3 of 13.** The sequence is `/research-ideate → /research-spec → /research-theory → /research-sources → /research-synthesis → /research-proposal → /research-design → /research-experiment → /research-analysis → /research-paper → /research-review → /research-publish → /research-disseminate`. This stage consumes the framed spec and emits the theoretical framework the systematic search and synthesis stages ground their search and gap statement against. The model takes the form the discipline profile names: a theory of change or logic model for a causal claim, an interpretive framework, or a formal or mathematical model. When the study tests no theory, this stage is skipped with the reason recorded in the manifest's `research.skipped-stages`, and `/research-sources` follows the spec.

**Handoff Manifest.**

- **Consumed.** `{suite}/_spec/research-spec.md` (the framed question, falsifiable hypotheses, scope, and glossary from `/research-spec`). The Handoff Manifest at `{suite}/_inputs/handoff-manifest.yml` per `templates/handoff-manifest.yaml` is read for the predecessor stage's attestation block.
- **Emitted.** `{suite}/_inputs/theory.md` — the conceptual / theoretical framework, the theory-of-change / logic model, the constructs with their operational definitions, and the conceptual-model diagram. The manifest's `invocation_sequence` increments, `downstream` names `/research-sources`, and the attestation records R10 / R1 / R3 coverage.

**Pre-flight inquiry set.** Phase 1 (Ingest) emits the typed inquiry set per `rules/authority-inquiry.md` when the theoretical framework admits more than one defensible choice, when a construct's operational definition rests on a threshold the spec leaves unstated, or when the theory-of-change's outcome boundary is underspecified. Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel, with the three-segment option annotation per `rules/interactive-questions.md` §3, when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. Scope-direction and naming-of-constructs inquiries block emission until answered.

**Pre-emission gate.** Phase 5 (Validation Gate) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate `_inputs/theory.md` before the manifest update. The gate attestation block is recorded inside the emitted theory artifact. Failure on any bar blocks promotion until resolved per the iterate-on-failure protocol at the gate rule's §3.

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (building the conceptual / theoretical framework, the theory of change, the operationalized constructs, and the conceptual-model diagram from the framed spec). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE building the framework when the spec is absent or the predecessor Sequence Gate is unsatisfied — route back to `/research-spec` first. REFUSE asserting a theorized relation that admits no refuting observation — every link in the theory of change is stated in a refutable form (R3) or surfaced as an open theoretical question.

### Output Surface

The theory artifact lands at `{suite}/_inputs/theory.md` per the suite-locality invariant at `rules/context-management-scratch.md` §2. NEVER write the theory artifact outside the suite folder; NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location.

### File-Authoring Contract

Every construct's grounding cites its theoretical source documentarily (permalinked URL, DOI, author or organization, access date); the source theory is never authored or rewritten by this command.

### Structured Inquiry on Ambiguity

When uncertain about the theoretical-framework choice, a construct's operational definition, the theory-of-change's outcome boundary, or whether a theorized relation is grounded or speculative, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Host-approved conventions are discovered, not invented, per `rules/host-discovery.md`. Free-form prose questions as primary input are forbidden. NEVER fabricate a citation — every grounded construct traces to a real theoretical source (R1, R4).
