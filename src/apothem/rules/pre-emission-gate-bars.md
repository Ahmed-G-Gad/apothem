---
name: "pre-emission-gate-bars"
description: "Path-filtered companion rule carrying the full Fifteen-Bars table (M1–M15 detailed Check + Failure→action columns), the Attestation Schema YAML block, and the iteration-on-failure protocol declared at the parent `pre-emission-gate.md` rule's anchor; demand-loaded when the assistant edits any artifact whose emission triggers the fifteen-bar gate."
pathFilter: "**/rules/**/*.md, **/commands/**/*.md, **/skills/**/*.md, **/agents/**/*.md, **/hooks/**/*.md, **/output-styles/**/*.md"
alwaysApply: false
---

# Rule: Pre-Emission Gate — Fifteen-Bars Detail (Companion Sub-Rule)

## Purpose

Carry the executable detail of the fifteen-bar pre-emission gate the parent `rules/pre-emission-gate.md` anchors: the per-bar Check + Failure→action table, the Attestation Schema YAML block, and the iteration-on-failure protocol. Path-filtered — loads on any artifact-emission surface (rule, command, skill, agent, hook, and output-style Markdown files) — so the parent's payload stays lean while full bar-level fidelity lives at the demand-load surface. The parent retains the standing directive, the one-line bar list, the disclosure-surface paragraph, and the failure tells.

## Obligations

### 1. The Fifteen Bars — Full Detail

Every emitted artifact passes each bar individually. Mechanical bars (M5, M7, M8, M10, M13) carry executable matchers at `conformity/*_grep.py`, run as `PreToolUse` hook checks orchestrated by `conformity/gate.py`. Mechanical-and-reasoned bars (M3, M9, M12, M14, M15) have matchers that cover one named part of the bar; the agent evaluates the rest. Reasoned bars (M1, M2, M4, M6, M11) have no matcher and are agent-evaluated and recorded in the attestation block. The class and the matcher files named in each row's Check cell are the evidence for that classification.

| # | Bar | Check (mechanical or reasoned) | Failure → action |
|---|---|---|---|
| 1 | M1 — Host agnosticism | **Reasoned** (no matcher). Artifact's idioms match sibling-file idioms (formatter / linter / naming / layout). | Revise to match host conventions per `rules/host-discovery.md`. |
| 2 | M2 — Editorial disclosure | **Reasoned** (no matcher). Every amendment / extension / refinement is disclosed with cited rationale. | Add disclosure ledger per `rules/disclosure-ledger.md`. |
| 3 | M3 — Ten dimensions | **Mechanical + reasoned** (`brand_mark_grep.py`, `link_check.py` cover parts). Each of the ten dimensions individually passes; dimension 2 (validity) includes the logic and operations check of `rules/logic-vigilance.md` §1–§2 — no contradiction, impossible ordering, boundary or unit error, disagreeing count, unchecked premise or operational trap survives the self-refutation pass. | Revise on the failing dimension(s) per `rules/ten-dimension-check.md`; fix or report a logic finding per `rules/logic-vigilance.md` §3. |
| 4 | M4 — Self-application | **Reasoned** (no matcher). Gate attestation block is present in the artifact's working trace. | Record attestation. |
| 5 | M5 — Authority | **Mechanical** (`user_confirm_grep.py`). No `<USER-CONFIRM:…>` placeholders remain unfilled. No invented personal / authoritative data. | Re-route to inquiry surface per `rules/authority-inquiry.md`. |
| 6 | M6 — Expertise | **Reasoned** (no matcher). Surfaced-gaps section is present where adjacent gaps exist; refinements cite rationale. | Surface gaps; cite per `rules/expertise-posture.md`. |
| 7 | M7 — Option annotation | **Mechanical** (`option_annotation_grep.py`). Every multi-option choice marks one option `**Recommended**` with a specific reason, or says why no option dominates. | Annotate per `rules/interactive-questions-detail.md`. |
| 8 | M8 — Definitiveness | **Mechanical** (`hedging_grep.py`). Hedging vocabulary absent in prescriptive contexts; pre / post / failure conditions stated. | Promote hedging to conditionals; state contracts per `rules/definitiveness.md`. |
| 9 | M9 — Visual leverage | **Mechanical + reasoned** (`diagram_staleness_grep.py` covers the verification date). Structural subject matter has a current-reality diagram with provenance + verification date. | Author / refresh diagram per `rules/visual-leverage.md`. |
| 10 | M10 — Bidirectional binding | **Mechanical** (`binding_reciprocity_grep.py`, `binding_reciprocity_corpus_grep.py`, `binding_five_direction_grep.py`). Substantive elements declare bindings; reciprocity is closed. | Close half-edges per `rules/bidirectional-binding.md`. |
| 11 | M11 — Agile sprints | **Reasoned** (no matcher). For non-trivial work once sprints are on (`enforcement.sprints`, default `false`): Sprint Goal + Backlog + DoR + DoD + Review + Retrospective populated. | Restructure as sprints per `rules/agile-sprints.md`. |
| 12 | M12 — Phase reporting & layout | **Mechanical + reasoned** (`orphan_output_grep.py` covers location and provenance). For multi-phase work: per-sub-phase reports + phase-level rollup; outputs at canonical layout. | Author rollup; relocate per `rules/canonical-layout.md`. |
| 13 | M13 — Code craft | **Mechanical** (`bare_except_grep.py`, `magic_number_grep.py`, `commented_out_code_grep.py`, `secret_leak_grep.py`; lint / format / type-check run in pre-commit). Code passes host's lint / format / type-check; why-not-what comments; no magic numbers / bare-except / commented-out blocks. | Revise per `rules/code-craft-conventions.md` and the code-craft rule for the file's language. |
| 14 | M14 — Systemicity | **Mechanical + reasoned** (`orphan_output_grep.py` checks producer provenance; `brand_mark_grep.py` cites M14). New components declare upstream / downstream / peers / enforcers; indexed in host registries. | Declare; index per `rules/systemic-participation.md`. |
| 15 | M15 — Production-ready | **Mechanical + reasoned** (`production_ready_pr_grep.py`, `semver_stability_grep.py`, `unpinned_action_grep.py`, `secret_leak_grep.py`). Code change ships with tests + docs + CHANGELOG entry + conformant commit + CI green. | Add missing surfaces per `rules/production-ready-prs.md`. |

### 2. Attestation Schema

The attestation is appended to the artifact's working trace (commit body, PR description, change ledger, dedicated `attestation.yml`):

```yaml
conformity-attestation:
  artifact: <path-or-identifier>
  ecosystem-version: <git-commit-sha-or-equivalent of the rule set in force>
  bars:
    M1-host-agnosticism:        pass | n/a (with reason)
    M2-editorial-disclosure:    pass | n/a
    M3-ten-dimensions:          pass | n/a
    M4-self-application:        pass
    M5-authority:               pass
    M6-expertise:               pass | n/a
    M7-option-annotation:       pass | n/a (no option set)
    M8-definitiveness:          pass
    M9-visual-leverage:         pass | n/a (subject not structural)
    M10-bidirectional-binding:  pass | n/a (subject not structural-multi-element)
    M11-agile-sprints:          pass | n/a (trivial work | sprints not opted in)
    M12-phase-layout:           pass | n/a (single-artifact emission)
    M13-code-craft:             pass | n/a (not code)
    M14-systemicity:            pass
    M15-production-ready:       pass | n/a (no host-public-surface change)
  surfaced-gaps: []
  unresolved-inquiries: []
  amendments-disclosed: []
  date: <ISO-8601>
```

Every `n/a` is explicit and reasoned — never a silent skip. The `ecosystem-version` field anchors the attestation to a reproducible ecosystem state (the Apothem source-repo commit when the gate ran), so a future audit can replay the gate against the same rule bodies.

### 3. Iteration on failure

A single bar failure blocks emission. Revise the artifact per the failing bar's "Failure → action" cell — which names the rule that owns the revision protocol — and check again the failed bars and any bar the revision touched. A bar that passed and was not touched keeps its verdict. Iterate until every bar passes, then emit with the attestation recorded. The loop is capped at the `review.round_cap` setting (default 3) of revision rounds per `rules/planning-techniques.md` §1: when a bar still fails after the last round, do not emit and do not soften the bar. Stop and report BLOCKED with each failing bar, its evidence, and the rule that owns its revision, so the user decides the next step.

## Enforcement

Path-filtered (the six glob patterns in this rule's `pathFilter` field), always-on at every seriousness level when in scope. Demand-loaded companion to `rules/pre-emission-gate.md`. The parent carries the standing directive, one-line bar list, disclosure-surface paragraph, and failure tells; this companion carries the bar-level table, the attestation YAML schema, and the iteration-on-failure protocol.

## Bindings

- **Drives →** ● The per-bar Check + Failure→action enforcement on every emitted artifact under the path-filter. ● The attestation YAML schema's appearance in every artifact's working trace. ● The iteration-on-failure protocol's revise-and-re-run loop, capped at the `review.round_cap` setting (default 3) with a BLOCKED retreat.
- **Satisfies →** ● the fifteen-mandate registry row **M4 — Self-application** (companion-sub-rule materialization). ● the Pre-Emission Gate Attestation Schema. ● `rules/pre-emission-gate.md` anchor (the parent rule's pointer to this companion's full bar-level catalog).
- **Established by ↑** ● `rules/pre-emission-gate.md` (parent-rule anchor). ● the Pre-Emission Gate. ● the Pre-Emission Gate Attestation Schema.
- **Gated by ←** ● The path-filter (six glob patterns) — this rule demand-loads only on emission-surface touches. ● `rules/pre-emission-gate.md` baseline (parent rule's anchor must be live for the companion to demand-load coherently).
- **Cross-bound with ↔** ↔ `rules/pre-emission-gate.md` (parent rule; anchor binds this companion). ↔ Every M-rule named in the gate's "Failure → action" column (`rules/host-discovery.md`, `rules/disclosure-ledger.md`, `rules/ten-dimension-check.md`, `rules/authority-inquiry.md`, `rules/expertise-posture.md`, `rules/interactive-questions-detail.md`, `rules/definitiveness.md`, `rules/visual-leverage.md`, `rules/bidirectional-binding.md`, `rules/agile-sprints.md`, `rules/canonical-layout.md`, `rules/code-craft-python.md` and sibling per-language code-craft rules, `rules/systemic-participation.md`, `rules/production-ready-prs.md`). ↔ `rules/logic-vigilance.md` (bar 3, dimension 2, carries its logic and operations check).
