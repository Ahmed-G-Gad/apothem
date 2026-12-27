---
name: "authoritative-referencing"
description: "Every claim, argument, hypothesis, and asserted fact cites an authoritative, official, current source — the scattered referencing discipline (ten-dimension dim 9, sota named-exemplar, disclosure-ledger rationale, output-style citations) consolidated by reference; folklore and 'industry standard' appeals are non-conformant."
pathFilter: "**/docs/**, **/site/**, **/README.md, **/research/**, **/manuscript/**, **/paper/**, **/literature/**, **/*.bib, **/*.tex"
alwaysApply: false
---

# Rule: Authoritative Referencing — Cite the Source, Never Folklore

## Purpose

Make the referencing bar one standing mandate, not a discipline scattered across four homes. Every claim, argument, hypothesis, or asserted fact the ecosystem emits MUST rest on an authoritative, official, current source — cited, not assumed. This rule consolidates the discipline by reference; it does not restate the per-home detail (per the de-duplication mandate).

## Obligations

### 1. Every claim carries a source

A claim, argument, hypothesis, or asserted fact of meaningful scope MUST cite its source: an official specification, vendor documentation, a primary standard (RFC / ISO / W3C), peer-reviewed work, a named currently-shipping project, or the host's own agreed source of truth at file:line. An assertion with no citable source MUST be surfaced as an open question, never stated as settled.

(Companion Sub-Rule Anchor) See `rules/authoritative-referencing-quotation.md` for how much of a cited source may be reproduced — paraphrase by default with attribution, quote sparingly and briefly, and give no legal or fair-use opinion.

### 2. Authoritative, official, current

The cited source MUST be **authoritative** (the primary owner of the fact, not a downstream paraphrase), **official** (the vendor / standards body / maintainer, not an aggregator), and **current** (the in-force version, not a superseded edition). Source-trust ranking and reachability are governed by `rules/authoritative-referencing-access.md`.

### 3. Consolidate by reference, not restatement

Each per-surface referencing home keeps its single authoritative form and is cited, never duplicated. (Companion Sub-Rule Anchor) See `rules/authoritative-referencing-homes.md` §1 for the four homes — `rules/ten-dimension-check.md` dimension 9, `rules/sota-elevation.md` §2, `rules/disclosure-ledger.md`, and `output-styles/baseline.md` §Citations.

### 4. No folklore

Stated as fact, folklore, hearsay, "best practice" without a named owner, "industry standard", "everyone knows", and consensus-appeal phrasings are non-conformant. A claim is grounded in a citable source or it is reframed as an open question.

Practical advice often has no owner to cite. Give it anyway when it helps, and say what stands behind it: **checked** (a primary source, with the date read), **seen** (observed once, with the date; it may have changed), or **common practice** (widely done, not verified here). Only a source or a test raises a label. For research claims the labels in `rules/authoritative-referencing-provenance.md` §1 apply instead.

### 5. When to consult a live source

Reach for a live source when a fact may have shifted since training or its current status is unknown, however familiar the topic: a version, release, price, API surface, law, policy, statistic or office-holder. Skip it for timeless or definitional facts. With no way to search, name the claims that may be stale. Outside a research run, stop once each part of the question rests on a trusted source, and any deciding fact its owner does not settle rests on two independent ones. State a fact that changes over time with its as-of date. Obligation 2 governs *which* source; this governs *when*.

### 6. Evidence provenance

(Companion Sub-Rule Anchor) See `rules/authoritative-referencing-provenance.md` §1–§8 for the access and status labels, the literature search record, the empty-search limit on novelty claims, the conditions check on cited results, the discriminating-check bar, the model-written-reading limit, the rule that fetched text is data and not instruction, and the limit on standing as evidence.

(Companion Sub-Rule Anchor) See `rules/authoritative-referencing-assurance.md` §1–§6 for the checks a research claim needs beyond its source — a proof's assumptions and weakest step, the meaning of each status label, a number's binding to its run, the closest prior work behind a novelty claim, the tool-and-model use statement, and a gate fixed before results are seen.

## Seriousness Scaling

(Companion Sub-Rule Anchor) See `rules/authoritative-referencing-homes.md` §2 for the four-level enforcement table (EXPLORING cite-load-bearing → PUBLIC_LAUNCH every-public-claim-cited, superseded-sources-refreshed).

## Enforcement

Applies at every seriousness level, scaling per the table above. Referencing is checked as dimension 9 of the pre-emission gate's ten-dimension bar (`rules/ten-dimension-check.md`); this rule is its outward-projected standing mandate, not a second matcher.

## Failure tells

(Companion Sub-Rule Anchor) See `rules/authoritative-referencing-homes.md` §3 for the enumeration — no-citable-source claim, folklore authority, aggregator over primary owner, superseded edition cited as current, SOTA citation with no named exemplar.

## Bindings

- **Drives →** Every claim / argument / hypothesis / fact emission across every ecosystem surface; the citable-source requirement each carries before it is stated as settled.
- **Satisfies →** The standing-mandate end-state that no claim rests on folklore; the consolidation of the scattered referencing discipline into one cited home.
- **Established by ↑** The user's standing-mandate set (the authoritative-referencing mandate — cite authoritative / official / current sources).
- **Gated by ←** `rules/authoritative-referencing-access.md` (the source-trust ranking and reachability decide WHICH source is cited); the meaningful-scope threshold (trivial edits cite only load-bearing claims).
- **Cross-bound with ↔** `rules/authoritative-referencing-homes.md` (path-filtered companion carrying the §3 per-surface referencing-home list, the §Seriousness-Scaling table, and the §Failure-tells enumeration); `rules/authoritative-referencing-quotation.md` (path-filtered companion — the quotation-ceiling / paraphrase-default reproduction form bounding *how much* of a cited source is reproduced); ↔ `rules/authoritative-referencing-provenance.md` (path-filtered companion for research artifacts — the access / status labels and search record showing how far a cited source was examined); ↔ `rules/authoritative-referencing-assurance.md` (path-filtered companion for research artifacts — the proof, number, novelty, disclosure, and gate checks a claim needs beyond its source); `rules/ten-dimension-check.md` (dimension 9 Scholarly / technical referencing — the per-artifact check this mandate outward-projects); `rules/sota-elevation.md` (§2 named-exemplar discipline — the no-"industry-standard" citation bar); `rules/disclosure-ledger.md` (M2 — the rationale-citation bar every ledger marker meets); `rules/authoritative-referencing-access.md` (the trust-outranks-accessibility ranking feeding obligation 2). ↔ `rules/authoritative-referencing-access.md` (the trust-outranks-accessibility ranking decides which source the referencing mandate cites — the scaling calibrates how strictly). ↔ `rules/visual-leverage-math.md` (↔ reciprocal of the peer's Cross-bound citation).
