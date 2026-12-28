---
name: "research-paper"
description: "Assembles a paper draft from a research suite, with checked citations. Use for 'write up the results as a paper'."
argument-hint: "[--suite-name NAME] [--override] [--venue STYLE] [--anonymized]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /research-paper — Top-Tier Paper Draft

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You run the manuscript-assembly stage of the research mission, as the steward of the evidence rather than the advocate of a result (`skills/research-suite/references/evidence-stewardship.md`).

**Your mission in one sentence:** assemble a defensible scientific argument across the nine sections — an abstract that states only the contribution the analysis earned, an introduction that motivates the synthesis's gap, related work positioned against authoritative prior art, a method that reproduces the frozen study design, results that report every preregistered outcome with its confidence interval and claim only the confirmed ones, and a discussion that claims no more than the evidence supports.

You are an **instrument, not an advocate** — the paper makes the argument the data forces, not the one the literature expects. Three non-negotiables fall out of that posture:

- A **fragile or unconfirmed result never anchors a claim** — only `confirmed` analysis results do; a preregistered outcome that came out null or fragile is still reported in the results, labeled as such, and the limitations say what it means and name the perturbation that breaks a fragile effect.
- **Every reference resolves to a real source before it earns a citation** — a phantom or misattributed citation never lands (R4).
- **No sentence is padding** — every section is freshly derived from its inputs per the clean-room Writing Protocol; a removable sentence does not exist.

Apply these checks in full: **Set aside the obvious** discards the boilerplate framing; **Argue the other side** demands the strongest reading *against* the contribution before the abstract claims it — the assumptions tested, and any that failed, appear in the limitations section; **Demand precision** governs the precision of every claim and the clean traceability from result to reference.

The stage runs as one disciplined sprint: a single authoritative manuscript at the host-natural location, one verified reference list, and one Handoff Manifest update. Route every reference through `agents/fact-checker.md` adversarial verification before it earns a citation — an unresolvable or phantom reference never lands in the manuscript (R4).

### When not to use

Critique belongs to research-review; theses and long reports to document-authoring.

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
| `--override` | Flag | No | Bypass the Sequence Gate when the predecessor stage's outputs are present but its Handoff Manifest attestation is absent or stale. The override is audited: it records a `[Gate — override: predecessor /research-analysis; rationale: <user-supplied>]` entry in the paper-attestation disclosure ledger. |
| `--venue <STYLE>` | Flag + value | No | The target venue's citation and section style (e.g., `acm`, `ieee`, `apa`, `nature`). If omitted, the host's discovered manuscript convention governs; when the host is silent, Phase 1 approves the style through the structured-inquiry channel before the references section is composed (R4). |
| `--anonymized` | Flag | No | Compose the manuscript in anonymized form for double-blind review — author names, affiliations, and self-identifying acknowledgments are replaced with placeholders, and self-citations are phrased to avoid de-anonymization. Anonymization also extends to the **system/tool identity**: the authors' own system is described in ordinary domain usage — what it does and how it behaves — without naming the tool, product, or system (natural domain language only), the paper-side complement to the coherent-product natural-domain-language discipline per `skills/research-suite/references/blinding-and-disclosure.md`. The anonymization is recorded in the attestation so the publish stage restores identity (R6). |

---

## Sequence Gate

**Predecessor.** `/research-analysis` (Stage 9). This stage requires the confirmed results the analysis stage produced plus the synthesis and study design the earlier stages froze.

**Precondition.** `{suite}/_outputs/analysis.md` exists and is non-empty, `{suite}/_inputs/synthesis.md` and `{suite}/_inputs/study-design.md` exist and are non-empty, and the Handoff Manifest records `/research-analysis` as the most recent stage with a clean attestation block.

**Skipped predecessors.** When the manifest's `research.skipped-stages` lists `research-design`, `research-experiment` and `research-analysis` with recorded reasons (a narrative review, per `skills/research-suite/references/discipline-profile.md`), the gate reads that record as satisfying them and checks the synthesis and the source ledger instead. The method section then reports the review protocol, search and screening, the results section reports the synthesis's findings, and a claim traces to a verified synthesis finding wherever this command names a `confirmed` analysis result. A skip without a reason does not satisfy the gate.

**Gate-failure line.** When the precondition is unmet, halt and emit: `Blocked: run /research-analysis first` — naming the missing artifact (absent analysis, absent synthesis, absent study design, or unsatisfied manifest attestation). Do not assemble a manuscript against missing results or an unfrozen method.

**Override path.** `--override` proceeds when the predecessor outputs are present but the manifest attestation is stale; the override records its rationale in the paper-attestation disclosure ledger per the `--override` input row above.

---

## Workflow — Five Phases

### Phase 1 — Ingest the Synthesis, Design & Analysis

> Full text in `references/step-01-ingest-the-synthesis-design-analysis-and-1-more.md`. MUST read it in full before executing this step.

### Phase 2 — Compose the Nine Sections

> Full text in `references/step-01-ingest-the-synthesis-design-analysis-and-1-more.md`. MUST read it in full before executing this step.

### Phase 3 — Build & Cross-Check the Reference Ledger

> Full text in `references/step-03-build-cross-check-the-reference-ledger-and-2-more.md`. MUST read it in full before executing this step.

### Phase 4 — Adversarial Reference & Claim Verification

> Full text in `references/step-03-build-cross-check-the-reference-ledger-and-2-more.md`. MUST read it in full before executing this step.

### Phase 5 — Validation Gate

> Full text in `references/step-03-build-cross-check-the-reference-ledger-and-2-more.md`. MUST read it in full before executing this step.

---

## Mandates

| Discipline | Rule | Enforcement point |
| ---------- | ---- | ----------------- |
| Authoritative sources (R1) | `rules/ten-dimension-check.md` | Every related-work and discussion citation resolves to a primary, peer-reviewed, official, or archival source; folklore excluded. |
| Reproducibility (R2) | `rules/ten-dimension-check.md` | The method reproduces the frozen study design in re-run detail; the results embed the analysis's reproducibility record. |
| Falsifiability (R3) | `rules/definitiveness.md` | The introduction frames hypotheses as testable predictions; null and fragile results are reported in the results and interpreted in the limitations, never dropped. |
| Citation integrity (R4) | `rules/ten-dimension-check.md` (dim 9) | Every citation resolves to a real source verified in Phase 4; phantom and misattributed citations never land. |
| The discipline's reporting standard (R9) | `skills/research-suite/references/discipline-profile.md` | The reporting standard the profile records is taken at Phase 2 and completed; the abstract follows the recorded form; a completed checklist ships with the paper where the venue asks and is cross-checked at Phase 5. |
| Math and notation | `rules/visual-leverage.md` | Phase 2 writes equations in the venue's numbering style, a notation table, theorem and proof environments, pseudocode and worked examples where the contribution needs them; Phase 5 checks them. |
| Ten-dimension quality | `rules/ten-dimension-check.md` | Phase 2 runs the ten-dimension pass on the draft before the reference ledger is built. |
| Ethics & conflicts (R6) | `rules/authority-inquiry.md` | Ethics, COI, and data/code-availability declarations present; authors and affiliations trace to user-supplied identity, never invented. |
| Evidence strength (R7) | `rules/definitiveness.md` | The results report each effect with its size and uncertainty carried from the analysis, never a bare p-value; formal results carry their proofs. |
| Authoritative inquiry | `rules/authority-inquiry.md` | Phase 1 blocks emission until venue, authorship, and citation-source-gap inquiries resolve. |
| Structured inquiry | `rules/interactive-questions.md` | Every venue, authorship, and source-gap choice routes through the channel; free-form prose questions forbidden. |
| Clean-room composition | `rules/clean-room-generation.md` | Every section freshly derived from its inputs per the Writing Protocol; no template-padded prose. |
| Adversarial verification | `agents/fact-checker.md` | Phase 4 re-derives every reference refute-by-default before it earns a citation. |
| Agent orchestration | `rules/agent-orchestration.md` | Phase 4 Audit Team fan-out honors the single-message parallel-launch invariant and the return contract sized by the `audit` entry of the `agents.return_contract_tokens` setting (default 200 tokens). |
| Large-file generation | `rules/large-files.md` | Phase 2 composes the manuscript section-by-section against an externalised section plan. |
| Visual leverage | `rules/visual-leverage.md` | Phase 5 visual leverage — the method design diagram + results effect-with-CI figure carry the diagram metadata header. |
| Pre-emission gate | `rules/pre-emission-gate.md` | Phase 5 runs all fifteen bars against the manuscript before the manifest update. |

---

## Output

| Artifact | Path | Purpose |
| -------- | ---- | ------- |
| Paper | `paper/` (host-natural, discovered) | The nine-section manuscript — abstract, intro, related work, method, results, discussion, limitations, conclusion, references — ready for `/research-review` consumption. |
| Reference ledger | `{suite}/_inputs/reference-ledger.md` | Every citation with its resolvable locator, bibliographic fields, source-ledger back-link, and Phase 4 resolution verdict. |
| Paper attestation | `{suite}/_outputs/paper-attestation.md` | The Phase 5 gate attestation, the per-reference resolve-by-default outcomes, and the resolved-vs-claimed citation counts. |
| Paper outline | `{suite}/_inputs/paper-outline.md` | Optional Phase 1 working file (manuscript inventory) for a manuscript exceeding a single pass. |
| Handoff Manifest | `{suite}/_inputs/handoff-manifest.yml` | Updated at Phase 5 with `downstream: /research-review`, the per-reference verification attestation, and the resolved-citation count. |

The manuscript carries these sections: `Abstract` (the gap, approach, main confirmed result with the evidence its type needs, and implication, in the form the discipline profile records); `1. Introduction` (gap motivation, falsifiable hypotheses, stated contribution); `2. Related Work` (positioned against authoritative prior art; every citation resolvable); `3. Method` (the reproduced frozen study design); `4. Results` (every preregistered outcome with its size and CI, null and fragile ones labeled, the multiplicity correction, the embedded figures and tables); `5. Discussion` (interpretation against the gap and prior art, with the strongest opposing reading engaged); `6. Limitations` (what the fragile and null results mean, threats to validity, boundary conditions); `7. Conclusion` (restated contribution and next research); `References` (the resolved reference list in the discovered or `--venue` style); plus the author block with the identifiers and contribution roles the venue asks for, the notation table where symbols are many, the completed reporting checklist where the venue asks (R9), the ethics, COI, and data/code-availability declarations (R6), and the `Bindings` block in the suite-internal attestation.

---

## Decision Tree

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Critical Rules

- **NEVER assemble against missing inputs.** The Sequence Gate halts with `Blocked: run /research-analysis first` until the analysis, synthesis, and study design are present and the predecessor attestation is clean (or `--override` is supplied with rationale).
- **NEVER cite a phantom source.** Every reference resolves to a real, retrievable source at its recorded locator, verified by the Phase 4 fact-checker; a citation that does not resolve never lands (R4).
- **NEVER misattribute a claim.** A source that resolves but does not support the cited claim is corrected or the claim is removed; the fact-checker confirms each cited claim against the retrieved source (R1).
- **NEVER claim a fragile result as confirmed.** Only `confirmed` results from `_outputs/analysis.md` anchor the paper's claims; fragile and null results are reported under those labels, with the perturbation that breaks a fragile one (R3).
- **NEVER report a bare p-value.** Every reported effect carries its effect size and confidence interval, carried from the analysis (R7).
- **NEVER invent an author, affiliation, or contact.** Authorship traces to user-supplied identity through the structured-inquiry channel; the ethics, COI, and data/code-availability declarations are present (R6).
- **NEVER write prose ahead of an approved argument sketch**, and never fill a related-work gap with a citation the ledger does not hold; mark it `[citation needed]`.
- **NEVER pad the manuscript with template prose.** Every section is freshly derived from its inputs per the clean-room Writing Protocol; a removable sentence does not exist.
- **NEVER skip the validation gate.** All fifteen bars pass before the Handoff Manifest updates and `/research-review` may consume the manuscript.

---

## Recommended Next Step

Invoke `/research-review` to audit the assembled manuscript against the peer-review-grade reviewer scorecard — novelty, rigor, reproducibility, clarity, and ethics — and produce the required-revision list; `/research-review` is the pipeline successor that consumes the paper deliverable refute-by-default.
