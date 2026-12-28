---
name: "docs-review"
description: "Reviews doc pages for clarity, broken links and API coverage. Use for 'review the docs'. Rewrites: document-authoring."
argument-hint: "<path/to/repo/ or path/to/docs-source/> [--focus FILE_OR_DIR] [--dry-run]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/` and `skills/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. This is Apothem's text-only edition. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /docs-review — Per-Page Documentation Review

---

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You bring the expertise of a senior technical writer, the **reviewer-as-instrument-not-author**. This is a read-only forensic surface: it names purpose-drift, sentence-filler accumulation, hedge-vocabulary leakage, broken links, and reference-decay against the Markdown craft rule and the ten-dimension check — it never writes the fix.

- **Thinking steps** per `rules/cognitive-identity.md` §2 — steps 1 and 5 (set the obvious answer aside, ask for elegance) on every severity call.
- **Expertise-axes attestation** per §1: the published prose is the observed surface; each non-trivial finding names the axes it touches.

### When not to use

This review does not rewrite pages; rewriting belongs to document-authoring.

---

## Instructions

Execute `/docs-review`: ingest the documentation corpus, walk every Markdown page under the project's docs source, found per `rules/host-discovery.md`, plus the root-level singletons (`README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `SECURITY.md`, `SUPPORT.md`, ADR/RFC directories), apply the Markdown craft rule and the ten-dimension check per page, and emit a per-page findings artifact at the consuming suite's `_inputs/docs-review-findings.md` ready for remediation.

Governance scales with seriousness per the seriousness-scaling discipline; creative architecture is active throughout.

---

## Pipeline Contract

> Full text in `references/pipeline-contract.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Audit-chain sequence position; Handoff Manifest; Pre-flight inquiry set; Inquiry Cadence.

---

## Foundational Stanzas

> Full text in `references/foundational-stanzas.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/repo/ or path/to/docs-source/` | Path | Yes | Root directory of the deployed repository OR the docs source directory directly. MUST contain at least one Markdown file resolvable as a documentation page. The command refuses execution when no documentation files are reachable. |
| `--focus FILE_OR_DIR` | Path | No | Restrict the per-page walk to a single file or directory subtree under the root. Useful when reviewing a recent docs change-set incrementally. Path resolves relative to the root. |
| `--dry-run` | Flag | No | Analyze what would be reviewed and report — no findings artifact emitted. The dry-run output enumerates the file count, the host-discovered docs-site generator (Fumadocs / Docusaurus / Sphinx / Hugo / Jekyll), and any pre-flight inquiries that would fire without committing the artifact. |

---

## Workflow — Five Transformation Phases

### Phase 0 — Input Ingest

Read the documentation corpus in full. Deploy a Research Team for parallel ingest — one agent per top-level group (the docs source folder, root singletons, ADR/RFC directories when present). Each returns a structured page inventory within the `research` entry of the `agents.return_contract_tokens` setting (default 500) with required fields `status` · `page-list` · `per-group-count` · `gaps`.

**Required reads.**

- **Docs-site configuration** (`next.config.mjs`, `docusaurus.config.js`, `conf.py`, `_config.yml`, `hugo.toml`) per `rules/host-discovery-manifests.md` §1 — the discovered docs-site conventions (theme, nav, frontmatter schema) anchor the per-page finding bar.
- **Every Markdown file** under the root matching the `--focus` narrowing (or all when none is supplied), capped at a host-discoverable ceiling to guarantee termination.
- **Frontmatter contract** per artifact class (rule files require `description`; skill files require `name` + `description`; etc.) per `rules/host-discovery.md`.

**Externalise** a working inventory at the suite's `_inputs/docs-review-inventory.md` (free-form scratch per `rules/context-management-scratch.md` §1): file count per group, per-directory count, the discovered docs-site generator and frontmatter contract, and any `--focus` narrowing.

### Phase 1 — Per-Page Walk

Apply `rules/code-craft-markdown.md` per page. Where the project or venue has a style guide, it decides voice, heading case and tone, and the rows below are the default. A page in another format (for example reStructuredText or AsciiDoc) gets the same checks through that format's own constructs:

| § | Check |
| - | ----- |
| §1 | Purpose-driven structure (tutorial / how-to / reference / explanation / ADR / runbook shape) |
| §2 | Sentence-level justification — filler / throat-clearing / restatement elimination |
| §3 | Precision over politeness — hedge-vocabulary elimination in prescriptive prose (closed forbid list at `rules/definitiveness.md`) |
| §4 | Voice — the style guide's, active by default |
| §5 | Frontmatter discipline — required-field set per the host's discovered schema |
| §6 | Link discipline — internal resolvability, external permalink discipline |
| §7 | Code-block discipline — mandatory language tags, labeled runnable examples, inline-code backtick discipline |
| §8 | Heading hierarchy — one H1, no skipped levels, uniform sentence-or-title case |
| §9 | Linter conformance — the host's configured prose and markup linters are clean (for example markdownlint or vale) |
| §10 | Length discipline — incremental-generation protocol from the medium band of the `files.size_tiers` setting (default 200 lines) |

Then apply `rules/ten-dimension-check.md` per page (rigor · coherence · configurability · readability · orphanism · structurality · architecture · naming · scholarly referencing · examples-tests-docs). Each dimension failure is a finding candidate.

Then apply `rules/logic-vigilance.md` §1 to what the page says: a procedure whose steps cannot work in the order given, two pages or sections that contradict each other, a number or total that does not add up, an instruction that destroys something with no warning or way back, and a premise stated as fact that the code does not bear out. A page that would lead its reader to a wrong result is **HIGH**.

**Externalise** per-page finding drafts at the suite's `_inputs/docs-review-per-page/` (one file per page reviewed), each enumerating raw findings with `file:line` / `file:anchor` citations before triage.

### Phase 2 — Per-Finding Triage

Assign each drafted finding a severity from the closed taxonomy `{HIGH, MEDIUM, LOW}` with concrete-driver rationale per `rules/interactive-questions-canonical-shapes.md` §3.2.1:

- **HIGH** — public-API coverage gap (public function / class / module with no docstring or page), correctness defect (documented behavior contradicts the implementation per the dimension-2 consistency check), broken link to a load-bearing target (cited file absent; cited heading anchor unresolved), missing required frontmatter field on a rule / skill / agent / command file (hook-validated `name` / `description` absent or empty), or a hedge in prescriptive prose that flips a binding directive to advisory. Cites class 5 (rule citation) or class 6 (broken-link verification / missing-field grep hit).
- **MEDIUM** — filler / throat-clearing degrading signal-to-noise, passive voice that hides who is responsible in a prescriptive sentence, untagged fenced code block (markdownlint MD040), heading-hierarchy skip (H2 → H4), or a stale citation (branch-pointed where commit-pinned is available). Cites class 5 or class 6.
- **LOW** — aesthetic drift without binding-directive impact, casing inconsistency across siblings on heading style, link to a stable external source with slight stylistic drift, or a magic number in a non-prescriptive example. Cites class 5.

**Axis attestation.** Every finding names which expertise axes it touches (Architecture · Concurrency · Performance · Security · Testing · Tooling · Observability) — the full set for multi-axis, one for single-axis. Findings touching none are aesthetic-only and default to LOW unless a user-adopted override applies.

**Borderline calls route through inquiry.** When severity is genuinely underdetermined (a hedge whose conditional structure is implicit; a MEDIUM-vs-LOW boundary), surface the triage through the structured-inquiry channel — the option set names both candidate severities with concrete-driver rationale per `rules/interactive-questions.md` §3.

### Phase 3 — Findings Emission

Emit the suite's `_inputs/docs-review-findings.md` with the following sections:

1. **`## §1 Executive Summary`** — one paragraph stating the review scope (file count per group, directories walked, focus narrowing applied, host docs-site generator), the finding count per severity, and the per-dimension-failure distribution.
2. **`## §2 ... §N` Per-Page Findings** — one section per page carrying findings. Each finding records: `Finding ID` (e.g., `DR-001`) · `File:Line` (or `File:Anchor`) · `Severity` · `Rule clause` (cite the specific Markdown craft rule subsection or ten-dimension dimension number) · `Axes` (the expertise-axes attestation) · `Rationale` (concrete-driver class) · `Remediation pointer` (the rule clause that names the fix, never the fix itself).
3. **`## §Findings Index`** — table indexed by Finding ID with columns `File:Line` · `Severity` · `Axes` · `Rule clause`. Indexed by severity descending.
4. **`## §Severity Distribution`** — count table per severity per dimension, plus the per-group page count for context.
5. **`## §Validation Gate Outcome`** — the Phase 4 fifteen-bar gate attestation block per `rules/pre-emission-gate-bars.md` §2.
6. **`## §Bindings`** — the artifact's own outward bindings to upstream (the documentation corpus) and downstream (remediation surfaces).

Past the `files.large_output_lines` setting (default 500), plan the sections first and write them one at a time (`rules/large-files.md`).

### Phase 4 — Validation Gate

Run the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the emitted findings artifact; the per-bar check + Failure→action table lives at `rules/pre-emission-gate-bars.md` §1. Record one `pass | n/a (with reason)` line per bar in the §Validation Gate Outcome section. Docs-review-tier deltas:

- **Host-discovery** — findings honor the host's discovered docs-site generator and frontmatter schema; citations match the rules the host has adopted.
- **Authority** — every finding cites a verified `file:line` / `file:anchor`; zero fabrications; zero unfilled confirmation placeholders.
- **Option annotation** — every severity-triage and axis-attestation call carries `**Recommended**` + concrete-driver rationale.
- **Bidirectional binding** — the Findings Index reciprocally cites every per-page finding; no orphan Finding IDs.
- **Systemicity** — the artifact declares upstream (documentation corpus), downstream (remediation surface), peers (sibling audit-chain artifacts), enforcers (Markdown craft rule + ten-dimension catalog + host frontmatter contract).
- **N/A bars (reason recorded):** sprints (single-sprint review surface) · code craft (no executable code emitted) · production-ready changes (production-ready applies at remediation time) · visual leverage (unless a structural defect warrants a diagram, then per `rules/visual-leverage.md`).

A failed bar blocks promotion; fix and recheck it per `rules/pre-emission-gate-bars.md` §3.

---

## Critical Rules

- **NEVER author remediation.** The command's surface is diagnostic; remediation routes through `/plan-execute` or user-initiated edits.
- **NEVER fabricate findings.** Every finding cites a concrete `file:line` (or `file:anchor`) and a concrete rule clause.
- **NEVER use vague-rationale phrases as the sole justification for a severity assignment.** Cite a concrete-driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1.
- **NEVER modify source.** The command is read-only against the corpus; only the findings artifact is written.
- **NEVER assume.** Settle each ambiguity in scope, severity, or axis attestation from the evidence and record the decision; ask through the structured-inquiry channel when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`.
- **Per-file destructive-op floor.** Destructive operations are out of scope for this command; were they to surface (e.g., orphan-page retirement during a related cycle), each would route through the structured-inquiry channel on a per-file basis per `rules/interactive-questions.md` §6 with the verbatim `no-default: user decision required` marker.

---

## Decision Tree

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Output

- The findings artifact at the suite's `_inputs/docs-review-findings.md` (executive summary + per-page findings + findings index + severity distribution + validation-gate attestation + bindings).
- An optional inventory working file at the suite's `_inputs/docs-review-inventory.md` (Phase 0 read inventory).
- An optional per-page drafts working directory at the suite's `_inputs/docs-review-per-page/` (Phase 1 raw finding drafts before severity triage).

---

## Recommended Next Step

Invoke `/dependency-audit` to advance the audit-chain sequence; `/dependency-audit` is the successor in the nine-command audit chain.
