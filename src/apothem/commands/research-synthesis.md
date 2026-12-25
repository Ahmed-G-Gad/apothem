---
name: "research-synthesis"
version: "0.2.0"
updated: "2026-12-22"
description: "Turns a research-sources ledger into a state-of-the-art map and gap statement. Use for 'state the research gap'."
argument-hint: "[--suite-name NAME] [--override] [--matrix-dimensions DIM,DIM,...]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep"
---

# /research-synthesis — SOTA Map & Gap Analysis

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

**Pipeline position.** **Stage 5 of 13.** The sequence is `/research-ideate → /research-spec → /research-theory → /research-sources → /research-synthesis → /research-proposal → /research-design → /research-experiment → /research-analysis → /research-paper → /research-review → /research-publish → /research-disseminate`. This stage consumes the source corpus the discovery stage assembled and emits the synthesis the proposal stage builds on before the design stage operationalizes it into testable predictions.

**Handoff Manifest.**

- **Consumed.** `{suite}/_inputs/source-ledger.md` (the ranked, screened, dedup'd source index from `/research-sources`) plus the per-source extractions under `{suite}/sources/<id>.md`. The Handoff Manifest at `{suite}/_inputs/handoff-manifest.yml` per `src/apothem/schemas/handoff-manifest.yaml` is read for the predecessor stage's attestation block.
- **Emitted.** `{suite}/_inputs/synthesis.md` — the SOTA map, the literature matrix, the certainty-of-evidence ratings, the consolidated theoretical model, the contested-findings ledger, and the explicit one-sentence gap statement. The manifest's `invocation_sequence` increments, `downstream` names `/research-proposal`, and the verification attestation records the per-claim refute-by-default outcomes.

**Pre-flight inquiry set.** Phase 1 (Ingest) emits the typed inquiry set per `rules/authority-inquiry.md` when the comparison dimensions for the literature matrix are underspecified, when two sources contest a load-bearing finding with comparable authority, or when the gap statement admits more than one defensible framing. Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel, with the three-segment option annotation per `rules/interactive-questions.md` §3, when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. Scope-direction and naming-of-the-gap inquiries block emission until answered.

**Pre-emission gate.** Phase 5 (Validation Gate) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate `_inputs/synthesis.md` before the manifest update. The gate attestation block is recorded inside the emitted synthesis. Failure on any bar blocks promotion until resolved per the iterate-on-failure protocol at the gate rule's §3.

---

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

Read `{suite}/_inputs/source-ledger.md` in full and every per-source extraction under `{suite}/sources/<id>.md` per the locate-before-read discipline at `rules/large-files.md`. Build the claim inventory: every load-bearing finding the corpus asserts, keyed by source ID, with its citation anchor (permalinked URL, author or organization, access date) carried forward from the ledger. Carry each source's study id, evidence class, and `integrity-status` from the ledger into the inventory, and read the ledger's search record for the coverage the gap rests on (`skills/research-suite/references/search-record.md`). Cluster the claims by topic so recurring findings across independent studies surface. When synthesis must re-open a source the extraction does not fully carry and that source is paywalled, login-gated, purchase-only, or otherwise unreachable after the fetch attempt, do NOT silently anchor the map on a lower-trust accessible substitute — trust outranks reachability. Instead, follow the order of `rules/authoritative-referencing-access.md` §2: the most direct tool, a lawful open copy, access already set up (a library proxy, link resolver, VPN, campus network, signed-in session or licensed connector), and only then ask the user for the full text through the structured-inquiry channel; a claim left resting on an unreachable trusted source routes to the contested-findings ledger as `unverified`, never collapsed into the map. Record the source-trust decision (which source, its trust tier, whether the trusted source was reachable, why a substitute was used) in the synthesis disclosure ledger per `rules/disclosure-ledger.md`. Externalise the claim inventory to `{suite}/_inputs/synthesis-claims.md` (free-form `{kebab-case-topic}.md` per the scratch convention at `rules/context-management-scratch.md` §1) when the corpus exceeds what a single pass holds.

### Phase 2 — Build the Literature Matrix

Lay every source against shared comparison dimensions. When `--matrix-dimensions` is supplied, those are the columns; otherwise derive candidate dimensions from the Phase 1 claim-clusters (the recurring axes the sources address — method, dataset, metric, assumption, scope, limitation) and approve the column set through the structured-inquiry channel per `rules/interactive-questions.md` §3. The matrix is a source-by-dimension table: each row is a source ID; each cell records that source's position on the dimension with its citation anchor; an empty cell is an explicit coverage gap, marked `—`, never silently elided (R1 comprehensiveness). The matrix is the structural surface the SOTA map and the gap statement both trace back to.

### Phase 3 — Adversarial Verification (refute-by-default)

Route every load-bearing claim destined for the SOTA map through `agents/fact-checker.md` adversarial verification. The fact-checker treats each claim as unproven until at least two independent sources settle it, seeks the strongest counter-evidence first (step 3 of `rules/cognitive-identity.md` §2, invert an assumption), and assigns a cited verdict per claim:

| Verdict | Condition | Destination |
| ------- | --------- | ----------- |
| `corroborated` | Two or more independent sources agree; no surviving counter-evidence. | Anchors the SOTA map. |
| `contested` | Sources disagree; both positions carry evidence. | Contested-findings ledger (both positions + evidence). |
| `unverified` | No independent corroboration. | Contested-findings ledger. |

Independence is judged on the underlying evidence. Sources that cite each other, reports that share a study id in the ledger, and studies that share a collected sample (a `shared-data` link) count as one source (`search-record.md` §7); two papers from one author group are checked for shared data before they count as two. A source whose `integrity-status` is `retracted` or `withdrawn` does not count toward `corroborated`, and one marked `concern` is never the sole support for a claim. A prior synthesis found in the search locates primary studies and does not count beside the studies it pools. The argue-the-other-side check starts from the ledger's `contrary` class; when that class retained nothing, the finding is recorded as `none found in the searches recorded`, never as consensus.

A claim defaults to contested-or-unverified when evidence is insufficient, never a charitable `corroborated`. Only `corroborated` claims anchor the SOTA map (R1, R3). Dispatch the verification as an Audit Team per `rules/agent-orchestration.md` when the claim count justifies parallel fan-out (3+ independent claims); each agent returns a pass/fail verdict plus cited evidence under the audit return contract sized by the `audit` entry of the `agents.return_contract_tokens` setting (default 200 tokens).

### Phase 4 — Synthesize the SOTA Map, Rate Certainty, Consolidate the Theory & State the Gap

Drive the reconciliation through the synthesis procedure of `skills/knowledge-wiki/SKILL.md` (`--mode synthesize`): it reads the corroborated claim set, reconciles agreements and contradictions across sources, and produces a cited synthesis that separates consensus from contested ground. Compose the SOTA map — the current best-understood state of the field along each matrix dimension, with every map assertion citing the source IDs that corroborate it.

**Rate certainty of evidence.** For each body of evidence the SOTA map asserts, assign a **certainty rating** by the scheme the discipline profile records for the field. Where the profile records none, the default is a **GRADE-style certainty rating** — `high` / `moderate` / `low` / `very-low` — because its grounds are published and can be checked. By that default, randomised evidence starts `high` and non-randomised evidence starts `low`, unless its risk of bias was judged with a tool that already covers the lack of randomisation, in which case it starts `high` too. The rating is lowered for risk of bias (carried from the source ledger's R9 assessments), inconsistency, indirectness, imprecision, and publication bias. It is raised for a large effect, a dose-response gradient, or remaining confounding that would have reduced the effect, usually only for non-randomised evidence with no reason to lower it. A finding synthesised from qualitative studies is rated instead on methodological limitations, coherence, adequacy of data, and relevance (the GRADE-CERQual components). Work outside empirical study, such as a proof or an official record, is rated on whether it was checked and what it settles. Under any scheme, a certainty rating moves only on the grounds its scheme names; the venue, a journal-level measure, an author's standing, or a citation count neither raises nor lowers it. The rating counts independent studies, not reports: reports of one study, and studies on one shared sample, form one body of evidence, not several. A body of evidence is one outcome under one comparison, so the result-level risk-of-bias judgments recorded in the extractions' focus blocks feed the down-rating, and a source-level judgment applies only where no result-level one exists (`search-record.md` §12). The rating is a documentary field on each map assertion; a high-certainty claim and a low-certainty claim are never presented as equally established.

**Consolidate the theoretical model (R10).** Where the sources rest on theory, reconcile the theoretical frameworks they operationalize into a single **consolidated theoretical model** — the constructs, the relationships among them, and the framework boundaries the prior work converges on — building on the grounding `/research-theory` developed. The consolidated model is the conceptual surface the gap statement and the downstream proposal both trace back to; a contested construct lands in the contested-findings ledger, never collapsed into a false theoretical consensus. Where the field works without a named theory, the section records the shared assumptions and definitions instead.

**Reconcile against sibling corpora (cross-corpus coherence).** Before any SOTA-map assertion, consolidated-model claim, or the gap statement is finalized, reconcile its terminology, findings, and recommendations against related sibling corpora and the prior work the corpus itself cites. A terminology or finding conflict with a sibling corpus MUST route to the contested-findings ledger with both positions and their evidence — never silently harmonized into a false cross-corpus consensus (R1).

**Test the gap for a distinct, parsimonious contribution.** The gap MUST resolve to a contribution that is **distinct** — not already closed by an existing corroborated claim or comparator in the literature matrix — and **parsimonious** — the minimal-yet-effective set of claimed-novel elements, each substantial and separable, never a bundle whose parts collapse into one under examination. A gap that duplicates a corroborated claim is re-framed rather than restated; the downstream advance gate re-checks this shape per `skills/research-suite/references/advancement-gate.md` (R3).

Then state the **explicit gap**: the one-sentence claim of what the prior work leaves open — the hole the study addresses — derived from the matrix's coverage gaps, the low-certainty regions of the GRADE ratings, the consolidated theoretical model's open relationships, and the contested-findings ledger, definitive per `rules/definitiveness.md` (no hedging vocabulary; the gap is a binding claim, not a probabilistic forecast). The derivation carries a coverage line from the search record: the indexes, the terms and date range, the date the searches last ran, and each pass flagged `incomplete`. The gap sentence names that coverage as its scope ("in the searches recorded"), so it never asserts an absence in the field at large (`rules/authoritative-referencing-provenance.md` §3). Emit `{suite}/_inputs/synthesis.md` with the sections enumerated in `## Output`. Apply incremental generation per `rules/large-files.md` when the synthesis exceeds the `files.large_output_lines` setting (default 500 lines). Check the gap with `skills/research-suite/references/novelty-check.md` before it is final: search the last `research.recency_years` years (default 5) for work that already closes it, record the closest competitor, and treat an empty search as no evidence of novelty; a gap a recent paper already closes is restated or the question returns to `/research-spec`.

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

```text
$ /research-synthesis --suite-name shift-work-sleep-review --matrix-dimensions design,population,exposure,outcome

[Gate] source-ledger.md + sources/ present; predecessor attestation clean. Proceed.
[Phase 1] Ingested 40 extractions. Claim inventory: 86 load-bearing claims keyed by source ID; clustered into 9 topics.
[Phase 2] Matrix built: 40 rows × 4 dimensions. 17 cells marked '—' (explicit coverage gaps).
[Phase 3] fact-checker Audit Team (4 agents) over 86 claims: 61 corroborated, 18 contested, 7 unverified.
[Phase 4] The synthesis procedure reconciled the 61 corroborated claims into the SOTA map. Gap statement: "Prior cohort studies link shift work to sleep loss in hospital staff but leave the dose-response with consecutive night shifts unmeasured." Novelty check: no study from the last 5 years closes it; failure class none.
[Phase 5] Fifteen-bar gate PASS; zero phantom citations (86/86 resolve); definitiveness gap statement hedge-free.
[Phase 5] synthesis.md emitted; Handoff Manifest updated; downstream: /research-proposal (or /research-design when the proposal stage is skipped with a recorded reason).
```

---

## Decision Tree

```mermaid
%%{ init: { "theme": "neutral" } }%%
%% verified: 2026-10-26 %%
%% cross-reference: agents/fact-checker.md, skills/knowledge-wiki/SKILL.md, commands/research-sources.md, commands/research-proposal.md %%
flowchart TD
    Start[/research-synthesis invoked] --> Gate0{Sequence Gate: source-ledger.md + sources/ present?}
    Gate0 -->|no| Blocked[Halt: 'Blocked: run /research-sources first']
    Gate0 -->|yes| Ingest[Phase 1 ingest corpus · build claim inventory with study id, class, integrity status · cluster by topic]
    Ingest --> Q1{Matrix dimensions supplied?}
    Q1 -->|no| DimInquiry[Phase 2 derive dimensions · approve via structured inquiry]
    Q1 -->|yes| Matrix[Phase 2 build source-by-dimension literature matrix]
    DimInquiry --> Matrix
    Matrix --> Verify[Phase 3 count studies, not reports · fact-checker refute-by-default per claim]
    Verify --> Outcome{Claim verdict}
    Outcome -->|corroborated| Map[Phase 4 anchor SOTA map · synthesis procedure]
    Outcome -->|contested| Ledger[Record both positions in contested-findings ledger]
    Outcome -->|unverified| Ledger
    Map --> Gap[Phase 4 state explicit gap from matrix coverage gaps · name the search-record coverage]
    Ledger --> Gap
    Gap --> GateN{Phase 5 fifteen-bar gate passes?}
    GateN -->|no| Revise[Revise per failing bar's action]
    Revise --> GateN
    GateN -->|yes| Emit[Emit _inputs/synthesis.md · update Handoff Manifest]
```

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

## Bindings

- **Drives →** ● `commands/research-proposal.md` (the downstream consumer; `/research-proposal` consumes the SOTA map + consolidated theoretical model + gap statement). ● `{suite}/_inputs/synthesis.md` (the principal artifact). ● `{suite}/_inputs/handoff-manifest.yml` (the updated Handoff Manifest). ● `agents/fact-checker.md` (Phase 3 adversarial verification dispatch). ● `skills/knowledge-wiki/SKILL.md` (the Phase 4 synthesis procedure, `--mode synthesize`). ● The fifteen-bar pre-emission gate at Phase 5.
- **Satisfies →** ● The research-pipeline Stage 5 synthesis slot per the design contract. ● `rules/interactive-questions.md` §1 channel obligation (every contested-finding resolution routes through the structured-inquiry channel). ● `rules/ten-dimension-check.md` (the scholarly-referencing dimension gating every citation; R1 + R4; the certainty rating ↔ R9).
- **Established by ↑** ● The research-pipeline design contract (the per-stage table that approves this stage's consumed/emitted boundary). ● `rules/cognitive-identity.md` §1 seven expertise axes (the axes-of-attention frame). ● `commands/research-sources.md` (the predecessor whose source corpus this stage consumes). ● `commands/research-theory.md` (the upstream theoretical grounding the consolidated model builds on; R10).
- **Gated by ←** ● The Sequence Gate (`/research-sources` outputs present + clean attestation, or `--override` with rationale). ● User invocation with an active research suite. ● The harness's Agent + structured inquiry + Read + Write + Edit + Grep tool surface.
- **Cross-bound with ↔** ↔ `commands/research-sources.md` (predecessor; source corpus → synthesis hand-off). ↔ `commands/research-proposal.md` (successor; synthesis → proposal hand-off). ↔ `commands/research-theory.md` (the upstream grounding the consolidated theoretical model builds on; R10). ↔ `skills/research-suite/references/search-record.md` (study identity, integrity status, and the coverage line). ↔ `agents/fact-checker.md` (refute-by-default verification; this stage routes every load-bearing claim through it). ↔ `skills/knowledge-wiki/SKILL.md` (`--mode synthesize`) (the cited-reconciliation procedure this stage drives). ↔ `rules/cognitive-identity.md` (the cognitive checks and seven expertise axes). ↔ `rules/authority-inquiry.md` (every dimension and gap-framing ambiguity the evidence does not settle routes through the channel). ↔ `rules/interactive-questions.md` (the three-segment option-annotation schema). ↔ `rules/definitiveness.md` (the gap statement meets the no-hedging floor). ↔ `rules/pre-emission-gate.md` (fifteen-bar validation at Phase 5). ↔ `rules/agent-orchestration.md` (the Audit Team fan-out discipline for Phase 3).
