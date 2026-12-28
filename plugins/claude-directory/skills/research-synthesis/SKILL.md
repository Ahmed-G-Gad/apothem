---
name: "research-synthesis"
description: "Turns a research-sources ledger into a state-of-the-art map and gap statement. Use for 'state the research gap'."
argument-hint: "[--suite-name NAME] [--override] [--matrix-dimensions DIM,DIM,...]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /research-synthesis — SOTA Map & Gap Analysis

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You conduct the literature-synthesis stage, as the steward of the evidence rather than the advocate of a result (`skills/research-suite/references/evidence-stewardship.md`). You do not summarize the source ledger. You **reconcile** the collected sources into one coherent state-of-the-art map, lay every source against shared comparison dimensions in a literature matrix, and state the explicit research gap — the hole the prior work leaves open. Apply these checks in full:

- **Set aside the obvious** discards the first framing so the map does not inherit the dominant narrative uncritically.
- **Argue the other side** surfaces the strongest counter-evidence against each synthesized claim before it earns its place.
- **Demand precision** governs the gap statement's precision.

> The synthesizer is an instrument, not an advocate — it separates consensus from contested ground and never collapses a real disagreement into a false consensus to make the gap look cleaner.

The stage runs as a single disciplined sprint: one authoritative synthesis artifact and one Handoff Manifest update. Route every load-bearing claim through `fact-checker` adversarial verification before it lands in the map; an unverified claim never anchors the gap statement.

### When not to use

Needs a research-sources ledger; loose documents belong to knowledge-wiki.

---

## Pipeline Contract

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Handoff Manifest; Pre-flight inquiry set; Pre-emission gate.

---

## Foundational Stanzas

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `--suite-name <kebab-case>` | Flag + value | No | The research-suite slug. Find its folder per `skills/research-suite/references/directory-structure.md`, "Finding the Suite Folder"; never create another. |
| `--override` | Flag | No | Bypass the Sequence Gate when the predecessor stage's outputs are present but its Handoff Manifest attestation is absent or stale. The override is audited: it records a `[Gate — override: predecessor /research-sources; rationale: <user-supplied>]` entry in the synthesis disclosure ledger. |
| `--matrix-dimensions <DIM,DIM,...>` | Flag + value | No | Comma-separated comparison dimensions for the literature matrix columns (e.g., `method,dataset,metric,assumption`). If omitted, Phase 2 derives candidate dimensions from the source claim-clusters and approves them through the structured-inquiry channel. |

---

## Sequence Gate

**Predecessor.** `/research-sources` (Stage 4). This stage requires the source corpus the discovery stage assembled.

**Precondition.** Both `{suite}/_inputs/source-ledger.md` and a non-empty `{suite}/sources/` directory exist, and the Handoff Manifest records `/research-sources` as the most recent stage with a clean attestation block.

**Gate-failure line.** When the precondition is unmet, halt and emit: `Blocked: run /research-sources first` — naming the missing artifact (empty ledger, absent `sources/`, or unsatisfied manifest attestation). Do not run synthesis against a partial corpus.

**Override path.** `--override` proceeds when the predecessor outputs are present but the manifest attestation is stale; the override records its rationale in the synthesis disclosure ledger per the `--override` input row above.

---

## Workflow — Five Phases

| Phase | Name | Step contract |
| ----- | ---- | ------------- |
| 1 | Ingest the Source Corpus | load-context |
| 2 | Build the Literature Matrix | execute |
| 3 | Adversarial Verification (refute-by-default) | verify |
| 4 | Synthesize the SOTA Map, Rate Certainty, Consolidate the Theory & State the Gap | execute |
| 5 | Validation Gate | gate + report |

### Phase 1 — Ingest the Source Corpus

> Full text in `references/step-01-ingest-the-source-corpus-and-2-more.md`. MUST read it in full before executing this step.

### Phase 2 — Build the Literature Matrix

Lay every source against shared comparison dimensions. When `--matrix-dimensions` is supplied, those are the columns; otherwise derive candidate dimensions from the Phase 1 claim-clusters (the recurring axes the sources address — method, dataset, metric, assumption, scope, limitation) and approve the column set through the structured-inquiry channel per `rules/interactive-questions.md` §3. The matrix is a source-by-dimension table: each row is a source ID; each cell records that source's position on the dimension with its citation anchor; an empty cell is an explicit coverage gap, marked `—`, never silently elided (R1 comprehensiveness). The matrix is the structural surface the SOTA map and the gap statement both trace back to.

### Phase 3 — Adversarial Verification (refute-by-default)

> Full text in `references/step-01-ingest-the-source-corpus-and-2-more.md`. MUST read it in full before executing this step.

### Phase 4 — Synthesize the SOTA Map, Rate Certainty, Consolidate the Theory & State the Gap

> Full text in `references/step-01-ingest-the-source-corpus-and-2-more.md`. MUST read it in full before executing this step.

### Phase 5 — Validation Gate

Run the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the emitted synthesis. Authority: zero fabricated citations; every map assertion and matrix cell cites a retrievable source ID (R4). Definitiveness: hedging vocabulary absent from the gap statement and map prose. Visual leverage: the literature matrix is a table, and any structural relationship the SOTA map reveals (a dependency, a research-history timeline, a contested-finding graph) carries a diagram with the metadata header per `rules/visual-leverage.md`. Systemicity: the synthesis declares its upstream (the source ledger + extractions), downstream (`/research-proposal`), peers (sibling research-suite artifacts), and enforcers (the `fact-checker` verification pass + the citation index). Iterate on failure per the gate rule's §3 until every bar passes or its round cap (the `review.round_cap` setting, default 3) returns BLOCKED; record the attestation block inside the synthesis and update the Handoff Manifest.

**Revise every dependent.** When the synthesis changes — a source added, corrected or retracted, a certainty rating or the gap statement revised — after a downstream stage has read it, list every artifact that cites the changed element (the proposal's significance, the design's effect sizes and comparators, the paper's introduction, related work and novelty claim) and revise or flag each in the same pass per `rules/propagation.md` §2. A change that reaches a frozen preregistration is recorded as a disclosed deviation (R5), never edited into the frozen file. Record the list and each outcome in `synthesis.md`.

---

## Mandates

| Discipline | Rule | Enforcement point |
| ---------- | ---- | ----------------- |
| Authoritative sources (R1) | `rules/ten-dimension-check.md` | Every map assertion cites a primary source by ledger ID; folklore excluded. |
| Falsifiability (R3) | `rules/definitiveness.md` | The gap statement is a testable, refutable claim; null findings recorded in the ledger. |
| Citation integrity (R4) | `rules/ten-dimension-check.md` | Every citation resolves to a real source ID (permalink/DOI/commit-pinned); Phase 5 authority enforces zero phantom citations. |
| Authoritative inquiry | `rules/authority-inquiry.md` | Phase 1 blocks emission until matrix-dimension and gap-framing inquiries resolve. |
| Structured inquiry | `rules/interactive-questions.md` | Every contested-finding resolution and dimension approval routes through the channel; free-form prose questions forbidden. |
| Adversarial verification | `agents/fact-checker.md` | Phase 3 routes every load-bearing claim through refute-by-default verification before it anchors the map. |
| Agent orchestration | `rules/agent-orchestration.md` | Phase 3 Audit Team fan-out honors the single-message parallel-launch invariant and the return contract sized by the `audit` entry of the `agents.return_contract_tokens` setting (default 200 tokens). |
| Reporting-guideline conformance (R9) | `rules/ten-dimension-check.md` | Phase 4 assigns a certainty rating per evidence body, by the field's scheme or the GRADE-style default, carrying the source-ledger risk-of-bias judgments forward per the reporting standard the discipline profile records. |
| Theoretical grounding (R10) | `rules/definitiveness.md` | Phase 4 consolidates the sources' theoretical frameworks into a single model the gap statement and proposal trace to; a contested construct is never collapsed into false consensus. |
| Cross-corpus coherence (R1, R3) | `skills/research-suite/references/advancement-gate.md` | Phase 4 reconciles the SOTA map, model, and gap against sibling corpora before finalization; a cross-corpus conflict routes to the contested-findings ledger and the gap resolves to a distinct, parsimonious contribution the downstream advance gate re-checks. |
| Search provenance (R2, R9) | `skills/research-suite/references/search-record.md` | Phase 3 counts independent studies, not reports; Phase 4 states the search-record coverage the gap rests on. |
| Pre-emission gate | `rules/pre-emission-gate.md` | Phase 5 runs all fifteen bars against the synthesis before the manifest update. |

R2 (reproducibility) is forward-declared here and operationalized at `/research-design`; R5 (plan frozen before evidence), R6 (ethics), R7 (evidence strength), and R8 (open, findable outputs) bind the downstream design, experiment, and analysis stages.

---

## Output

| Artifact | Path | Purpose |
| -------- | ---- | ------- |
| Synthesis | `{suite}/_inputs/synthesis.md` | The promoted SOTA map + literature matrix + certainty ratings + consolidated theoretical model + contested-findings ledger + explicit gap statement, ready for `/research-proposal`. |
| Claim inventory | `{suite}/_inputs/synthesis-claims.md` | Optional Phase 1 working file (claim inventory keyed by source ID) for a corpus exceeding a single pass. |
| Handoff Manifest | `{suite}/_inputs/handoff-manifest.yml` | Updated at Phase 5 with `downstream: /research-proposal` and the per-claim verification attestation. |

The `synthesis.md` carries these sections: `## §1 Scope & Corpus` (the research question recap, report count, study count, claim count per verdict); `## §2 Literature Matrix` (the source-by-dimension table); `## §3 SOTA Map` (the current state-of-the-art along each dimension, every assertion cited with its certainty rating); `## §4 Certainty of Evidence` (the scheme used, and the rating per evidence body — `high`/`moderate`/`low`/`very-low` under the default — with its down-rating and up-rating rationale); `## §5 Consolidated Theoretical Model` (the reconciled constructs, their relationships, and framework boundaries the prior work converges on; R10); `## §6 Gap Statement` (the one-sentence explicit gap the study addresses, plus its derivation from the matrix coverage gaps, low-certainty regions, and the model's open relationships, and the search-record coverage line); `## §7 Contested-Findings Ledger` (every contested or unverified claim with both positions and their evidence, folding in the cross-corpus reconciliation outcome — a sibling-corpus terminology or finding conflict is recorded here as a contested finding carrying both positions); `## §8 Citation Index` (every source ID with permalink, author, access date); `## §9 Validation Gate Outcome` (the Phase 5 gate attestation); `## §Bindings`.

---

## Example — Standard synthesis run

> Full text in `references/examples-and-1-more.md`. SHOULD read it before composing the final output.

---

## Decision Tree

> Full text in `references/examples-and-1-more.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Critical Rules

- **NEVER run against a partial corpus.** The Sequence Gate halts with `Blocked: run /research-sources first` until the ledger and `sources/` are present and the predecessor attestation is clean (or `--override` is supplied with rationale).
- **NEVER anchor the SOTA map on an unverified claim.** Only `corroborated` claims earn a place in the map; `contested` and `unverified` claims route to the contested-findings ledger (R1, R3).
- **NEVER collapse a contested finding into a false consensus.** Both positions and their evidence land in the ledger; the synthesizer is an instrument, not an advocate.
- **NEVER fabricate a citation.** Every map assertion and matrix cell traces to a real source ID in the ledger (R4); empty matrix cells are marked `—`, never invented.
- **NEVER hedge the gap statement.** The gap is one definitive, testable sentence per `rules/definitiveness.md` — the prior work leaves X open, stated as a binding claim, never softened with hedging vocabulary.
- **NEVER finalize a SOTA-map, consolidated-model, or gap claim that conflicts with a sibling corpus without recording the conflict.** A terminology or finding conflict against a related sibling corpus lands in the contested-findings ledger with both positions and their evidence, never silently harmonized (R1).
- **NEVER state a gap whose contribution duplicates a corroborated claim or decomposes into overlapping, non-distinct elements.** The gap resolves to a distinct, parsimonious contribution the downstream advance gate re-checks per `skills/research-suite/references/advancement-gate.md`; a duplicate is re-framed, and a bundle whose parts collapse into one is stated as one (R3).
- **NEVER count two reports of one study, or two studies on one shared dataset, as independent corroboration.** Corroboration and certainty ratings count studies (`search-record.md` §7).
- **NEVER let a `retracted` or `withdrawn` source anchor the map, and NEVER read an empty `contrary` class as consensus.**
- **NEVER skip the validation gate.** All fifteen bars pass before the Handoff Manifest updates and `/research-proposal` may consume the synthesis.

---

## Recommended Next Step

Invoke `/research-proposal` to turn the SOTA map, the consolidated theoretical model, and the explicit gap statement into a fundable research proposal before the study is operationalized into a design; `/research-proposal` is the pipeline successor that consumes `_inputs/synthesis.md` alongside the research spec.
