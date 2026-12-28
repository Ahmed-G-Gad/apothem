## Pipeline Contract

**Pipeline position.** **Stage 10 of 13.** The sequence is `/research-ideate → /research-spec → /research-theory → /research-sources → /research-synthesis → /research-proposal → /research-design → /research-experiment → /research-analysis → /research-paper → /research-review → /research-publish → /research-disseminate`. This stage consumes the synthesis, study design, and analysis the upstream stages produced and emits the manuscript the review stage audits.

**Handoff Manifest.**

- **Consumed.** `{suite}/_inputs/synthesis.md` (the SOTA map, literature matrix, and explicit gap statement the paper's introduction and related-work sections build on), `{suite}/_inputs/study-design.md` (the operationalized predictions, variables, controls, sample, and instruments the method section reproduces), and `{suite}/_outputs/analysis.md` (the confirmed results with effect sizes and CIs, the disclosed-deviation ledger, and the null/fragile results the results and limitations sections report). The Handoff Manifest at `{suite}/_inputs/handoff-manifest.yml` per `templates/handoff-manifest.yaml` is read for the predecessor stage's attestation block.
- **Emitted.** The paper deliverable at the host-natural location (`paper/`, discovered per `rules/host-discovery.md`) — abstract, introduction, related work, method, results, discussion, limitations, conclusion, and references — plus the verified reference list. The manifest's `invocation_sequence` increments, `downstream` names `/research-review`, and the verification attestation records the per-reference resolve-by-default outcomes and the count of citations that resolved against the count claimed.

**Pre-flight inquiry set.** Phase 1 (Ingest) emits the typed inquiry set per `rules/authority-inquiry.md` when the venue or citation style is undeclared and the host carries no existing manuscript convention to discover, when the manuscript's authorship line requires identity the user has not supplied (author names, affiliations, corresponding-author contact — never invented per R6), or when a synthesis claim the introduction needs lacks a resolvable source in the source ledger. Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel, with the three-segment option annotation per `rules/interactive-questions.md` §3, when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. Scope-direction, identity (authorship), and any citation-source-gap inquiry block emission until answered.

**Pre-emission gate.** Phase 5 (Validation Gate) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate manuscript before the manifest update. The gate attestation block is recorded in `{suite}/_outputs/paper-attestation.md`. Failure on any bar blocks promotion until resolved per the iterate-on-failure protocol at the gate rule's §3.

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (assembling the nine-section manuscript from the synthesis, study design, and analysis, with every citation verified). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE writing the paper when the analysis, synthesis, or study design is absent or the predecessor Sequence Gate is unsatisfied — route back to `/research-analysis` first. REFUSE claiming a result the analysis marked `fragile` or `unverified` as a confirmed finding: only `confirmed` results from the analysis anchor the paper's claims, and a fragile effect is labeled fragile where it is reported, with the perturbation that breaks it named in the limitations. REFUSE citing a source that does not resolve: a citation whose target the fact-checker cannot retrieve is a phantom citation and never lands (R4).

### Output Surface

The manuscript lands at the host-natural location discovered per `rules/host-discovery.md` (`paper/`, e.g. `paper/manuscript.md` or the host's approved manuscript format and path), never inside `.apothem/plans/`. The verification attestation and reference-resolution record land at `{suite}/_outputs/paper-attestation.md` and `{suite}/_inputs/reference-ledger.md` per the suite-locality invariant at `rules/context-management-scratch.md` §2. NEVER write the manuscript outside the discovered host-natural deliverable location; NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location.

### File-Authoring Contract

The manuscript and any figure/table assets authored at the host-natural location are subject to the host's discovered prose and code-craft conventions per `rules/host-discovery.md`, `rules/code-craft-markdown.md`, and `rules/code-craft-conventions.md` (with the binding for the language used, where one exists), and pass the host's lint / format / prose-lint unmodified. Every claim traces to its evidence: a results claim links to the `_outputs/analysis.md` result that earned it, and a related-work claim links to the resolvable reference in the reference ledger (R1, R4).

### Structured Inquiry on Ambiguity

When uncertain about the venue or citation style the host carries no convention for, the manuscript's authorship identity, whether a synthesis claim has a resolvable source, or whether a result the user wants foregrounded was actually confirmed by the analysis, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Host-approved conventions (the manuscript format, the citation style, the reference-manager format) are discovered, not invented, per `rules/host-discovery.md`. Free-form prose questions as primary input are forbidden. NEVER fabricate a citation, an author, an affiliation, or a result — every reference traces to a real retrievable source, every author traces to user-supplied identity, and every reported result traces to its entry in `_outputs/analysis.md`, every claimed one to a `confirmed` entry (R1, R4, R6).
