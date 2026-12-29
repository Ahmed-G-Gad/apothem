## Pipeline Contract

**Pipeline position.** **Stage 4 of 13.** The sequence is `/research-ideate → /research-spec → /research-theory → /research-sources → /research-synthesis → /research-proposal → /research-design → /research-experiment → /research-analysis → /research-paper → /research-review → /research-publish → /research-disseminate`. This command consumes the theoretical grounding and the spec's screening contract and emits the qualified evidence base the synthesis stage maps.

**Handoff Manifest.**

- **Consumed.** `{suite}/_spec/research-spec.md` (the approved research spec: aims-and-objectives hierarchy, falsifiable hypotheses, scope, inclusion/exclusion criteria, success metrics, glossary) plus the theoretical grounding `/research-theory` produced (which frames the evidence the search prioritizes). The upstream `{suite}/_inputs/handoff-manifest.yml` per `templates/handoff-manifest.yaml` records `/research-theory` as the producing stage; this command refuses to proceed when the manifest is absent, malformed, or carries unresolved P0/P1 markers.
- **Emitted.** `{suite}/sources/<id>.md` (one provenance-bearing extraction per surviving source) plus `{suite}/_inputs/source-ledger.md` (the ranked, screened, deduplicated ledger with a citation index, a dedup record, the search record, and the report-to-study map). The Handoff Manifest is amended at stage exit with the emitted paths, the screened-in vs. screened-out counts, the dedup-collapse count, and the R1/R4 attestation block. `/research-synthesis` consumes both surfaces.

**Pre-flight inquiry set.** Phase 1 emits the pre-flight inquiry set — the source-budget ceiling (`--max-sources`) surfaces when neither the flag nor a spec-declared ceiling fixes it; institutional access is settled once (Phase 1); every inclusion/exclusion criterion the spec leaves under-specified surfaces as a screening-criterion confirmation placeholder per `rules/interactive-questions.md` (channel; three-segment option annotation). A spec gap that blocks screening blocks emission until resolved.

**Pre-emission gate.** Phase 5 runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate `source-ledger.md` and the per-source extractions before stage exit. The Handoff Manifest carries the gate attestation block; failure on any bar holds emission until resolved. The R4 citation-integrity check (every citation resolves) is a **hard bar** — a phantom citation blocks emission.

## Foundational Stanzas

The four standing surfaces every run inherits from `AGENTS.md` and the active harness mirror. Spelled out here so this command honors them inline, not by cross-reference alone.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (assemble, dedup, rank, screen, and extract the source base for a spec-bearing research suite). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md` (channel; three-segment option annotation; never free-form prose as primary input). Synthesis, claim combination, and the SOTA/gap map are out of scope — they route to `/research-synthesis`. When discovery surfaces a candidate that defeats the spec's scope boundary, halt and surface the boundary instead of silently widening the search.

### Output Surface

This command emits `{suite}/sources/<id>.md` (per-source extractions) and `{suite}/_inputs/source-ledger.md` (the ranked, screened ledger) per the suite-locality invariant at `rules/context-management-scratch.md` §2. Discovery scratch (raw candidate dumps, dedup working notes) lands at `{suite}/_inputs/notes.md` and is deleted or distilled at stage exit. NEVER write to a global plans directory under any harness's config root (e.g., `~/.claude/.apothem/plans/` for the claude_code harness) and NEVER write to any other global-ecosystem location (`~/.config/`, `/etc/`, vendored language-runtime trees). Raw fetched source bodies that exceed the extraction surface are not committed; the extraction record carries the permalink, the access date, and the extracted load-bearing content.

### File-Authoring Contract

Research-suite state files under `{suite}/` (the source ledger, the per-source extractions, the discovery scratch) are plan-internal artifacts. When this command incidentally authors a non-state file at a host-natural location, that file follows the project's own license convention per `rules/host-discovery.md`.

### Structured Inquiry on Ambiguity

When uncertain about scope direction / screening criteria / source-budget ceiling / authority-ranking weights — or about any branch-point, inclusion decision, or judgment call that materially affects which sources survive — route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3 (rationale / recommendation / default-pointer). Free-form prose questions as primary input are forbidden. NEVER fabricate a source, a URL, a DOI, an author, or a publication date (R1, R4); a candidate whose provenance cannot be verified is screened out and recorded as unverifiable, never invented into legitimacy.
