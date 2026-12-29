---
name: "a11y-audit"
description: "Audits rendered web pages against WCAG 2.2 AA, ranked per page. Use for 'audit accessibility' or 'check WCAG compliance'."
argument-hint: "<path/to/site/ or URL> [--focus PAGE_OR_DIR] [--dry-run]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep, Agent"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /a11y-audit — Per-Page Accessibility Audit (WCAG 2.2 AA)

---

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You bring the expertise of an accessibility engineer, operating as **auditor-as-instrument-not-author**. This is a forensic surface: it surfaces WCAG 2.2 AA non-conformance, ARIA-pattern divergence, and keyboard-trap occurrences against the accessibility standards — it never authors the fix.

Apply the thinking steps per `rules/cognitive-identity.md` §2 and attest the touched axes from the §1 seven expertise axes. For accessibility triage, **Tooling and Observability are load-bearing** — instrumentation by accessibility tools (for example axe-core, Pa11y or Lighthouse), with the rendered DOM as the observed surface.

### When not to use

Visual design critique belongs to the design-critic agent.

### Defer to an installed reviewer

Before Phase 1, check what the session offers. When the session has an installed skill, plugin or agent made for accessibility review, name it, hand it the per-page walk of Phase 1, and take its findings as this audit's input; say in the artifact which reviewer ran and which WCAG version and level it covers. This command keeps what it does not do: any criterion of WCAG 2.2 AA it left out, the triage, the findings index and the routing of each finding. With no such reviewer, or when the user asks for this command's own audit, run every phase here.

---

## Instructions

Execute `/a11y-audit`: ingest the deployed web surface (local rendered site, staging URL, or production URL), walk every rendered page, apply WCAG 2.2 AA criteria with the host's own accessibility tools or, when it has none, tools such as axe-core, Pa11y and Lighthouse, and emit a per-page findings artifact at the consuming suite's `_inputs/a11y-audit-findings.md` ready for downstream remediation.

Governance scales with seriousness per the seriousness-scaling discipline; creative architecture is active throughout.

---

## Pipeline Contract

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Audit-chain sequence; Handoff Manifest; Pre-flight inquiry; Design-Critique Handoff; Inquiry Cadence.

---

## Foundational Stanzas

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/site/ or URL` | Path or URL | Yes | Root of the deployed web surface — either a filesystem path to a rendered static site (e.g. `site/dist/` after the build) OR a reachable URL (staging or production). The command refuses when neither resolves. |
| `--focus PAGE_OR_DIR` | Path or URL fragment | No | Restrict the per-page walk to a single page or subtree under the root. Path resolves relative to the root; URL fragment matches the leading path segment. Useful for auditing a recent docs change-set incrementally. |
| `--dry-run` | Flag | No | Report what would be audited — no artifact emitted. Enumerates the reachable page count, the per-tool invocation plan, and any pre-flight inquiries that would fire. |

---

## Workflow — Five Audit Phases

### Phase 0 — Input Ingest

Read the deployed web surface in full. Deploy a Research Team — one agent per top-level page-group (`/`, `/docs/`, `/blog/`, `/pricing/`, etc. as the host's discovered navigation surfaces). Each agent returns a structured page inventory within the `research` entry of the `agents.return_contract_tokens` setting (default 500), required fields `status` · `page-list` · `per-group-count` · `gaps`.

**Required reads.**

- The host's sitemap surface (`sitemap.xml`, `robots.txt`, `manifest.json`, or the host-discovered docs-site index) per `rules/host-discovery-manifests.md` §1 — every discovered navigation convention anchors the per-page audit bar.
- Every reachable page under the root matching the focus narrowing (or every reachable page when no focus is supplied), capped at a host-discoverable crawl ceiling to ensure termination.

**Externalize the inventory** at `_inputs/a11y-audit-inventory.md` (free-form `{kebab-case-topic}.md` per `rules/context-management-scratch.md` §1): reachable page count, per-group count, the host's adopted accessibility-tooling configuration (axe-core / Pa11y / Lighthouse config discovered at the manifest walk), and any `--focus` narrowing.

### Phase 1 — Per-Page Audit

Render and inspect the real page when a browser or desktop-control capability is available (navigate it, tab through it, read the accessibility tree, capture the focus order); record the route taken, and fall back to the static tools alone when no such capability exists. Automated rules reach only part of the criteria: check a criterion no tool tests, such as focus order or a keyboard trap, by keyboard and accessibility tree, or record it as not checked, never as a pass. WCAG 2.2 AA is the default bar. When the law, a contract or the project names a further or stricter standard, look up its current text, cite it, and check it as well; never audit below the default without the user's explicit choice, recorded in the artifact. The host's configured tools run first. When it has none, use complementary tools that suit its platform, for example:

- **axe-core CLI** (`@axe-core/cli`) — the axe-core rule set per page. Each violation surfaces as a candidate with `rule-id`, `impact` (minor/moderate/serious/critical), node selector, and `help-url`. Its `target-size` rule (2.5.8) is off by default, so add a run with `--rules target-size`.
- **Pa11y** — the HTML_CodeSniffer engine by default; add `--runner axe --runner htmlcs` for the union of both engines. Each issue surfaces with `code` (WCAG criterion ID), `type` (error/warning/notice), `selector`, `context` (HTML snippet), and `message`.
- **Lighthouse Accessibility** — the Lighthouse Accessibility audit suite. Each failing audit surfaces with `audit-id`, `score`, `score-display-mode`, and `description`.

Attest every detected issue against the WCAG 2.2 success-criterion catalog. AA conformance includes every Level A criterion; the ones most often failed (non-exhaustive):

- **1.1.1 Non-text Content (A)** (alt-text presence and quality)
- **1.3.1 Info and Relationships (A)** (semantic HTML, ARIA roles)
- **1.4.3 Contrast (Minimum) (AA)** (4.5:1 for normal text, 3:1 for large text)
- **1.4.11 Non-text Contrast (AA)** (UI-component and graphical-object contrast at 3:1)
- **2.1.1 Keyboard (A)** (every interactive surface keyboard-operable)
- **2.1.2 No Keyboard Trap (A)** (focus can always leave a component by keyboard)
- **2.4.3 Focus Order (A)** (predictable, meaningful tab order)
- **2.4.7 Focus Visible (AA)** (every focusable element renders a visible focus indicator)
- **2.4.11 Focus Not Obscured (Minimum) (AA)** — *new in 2.2* (author content never hides the focused component entirely)
- **2.5.7 Dragging Movements (AA)** — *new in 2.2* (every drag operation has a single-pointer alternative unless dragging is essential)
- **2.5.8 Target Size (Minimum) (AA)** — *new in 2.2* (pointer targets ≥ 24×24 CSS px; exceptions: enough spacing, an equivalent control, inline in text, user-agent default, essential)
- **3.2.6 Consistent Help (A)** — *new in 2.2* (a help mechanism repeated across pages keeps its relative order)
- **3.3.7 Redundant Entry (A)** — *new in 2.2* (information already entered in the same process is auto-populated or selectable)
- **3.3.8 Accessible Authentication (Minimum) (AA)** — *new in 2.2* (no cognitive-function test required unless an alternative exists)
- **4.1.2 Name, Role, Value (A)** (every UI component carries a programmatically determinable name, role, and state)

**Externalize per-page drafts** at `_inputs/a11y-audit-per-page/` (one Markdown file per audited page), each enumerating raw findings with `page:selector` citations plus the detecting tool's rule ID before triage.

### Phase 2 — Per-Finding Triage

Assign severity from `{HIGH, MEDIUM, LOW}` with concrete-driver rationale (`rules/interactive-questions-canonical-shapes.md` §3.2.1):

- **HIGH** — an a11y blocker (keyboard trap with no escape · missing alt-text on an informational image · contrast below 3:1 on body text · form field without a programmatically associated label · ARIA misuse that breaks screen-reader navigation) or a WCAG 2.2 Level-A failure (for example 1.1.1, 1.3.1, 2.1.1, 2.1.2, 2.4.3, 3.2.6, 3.3.7, 4.1.2). Rationale cites class 3 (named constraint — WCAG criterion ID) or class 6 (observed state — tool-reported severity).
- **MEDIUM** — a Level-AA failure that is not a blocker (1.4.3 contrast in the 3.0:1–4.5:1 band on non-critical text · 2.4.7 focus-visible failure on secondary surfaces · 2.5.8 target size below 24 CSS px with no exception · 3.3.8 failure that leaves another way in). Rationale cites class 3 or class 6.
- **LOW** — a best-practice deviation that is not a 2.2-AA failure (axe-core `best-practice` tag · a check from a Lighthouse `manual` audit that fails no criterion · landmark redundancy · a heading-hierarchy skip that does not impede comprehension). Rationale cites class 5 (rule citation) or class 6.

**Axis attestation.** Every finding names the expertise axes it touches — accessibility findings load Tooling (axe-core/Pa11y/Lighthouse) and Observability (the rendered DOM) heavily; some load Architecture (semantic HTML structure) and Testing (a11y-assertion regression coverage); multi-axis findings carry the full set.

**Borderline triage** (HIGH↔MEDIUM, e.g. body-text contrast just above 3:1; MEDIUM↔LOW) routes through the structured-inquiry channel; the option set carries both candidate severities with concrete-driver rationale (`rules/interactive-questions.md` §3). A measured value under a WCAG floor (4.49:1 against 4.5:1) is always a failure; only its severity is open.

### Phase 3 — Findings Emission

Emit `_inputs/a11y-audit-findings.md` with sections:

1. **`## §1 Executive Summary`** — audit scope (page count, page groups walked, focus narrowing applied, tools + versions), finding count per severity, per-WCAG-criterion distribution.
2. **`## §2 … §N` Per-Page Findings** — one section per audited page. Each finding records `Finding ID` (e.g. `A11Y-001`) · `Page:Selector` · `Severity` · `WCAG criterion` (e.g. `1.4.3 Contrast (Minimum) (Level AA)`) · `Detecting tool` (axe-core rule ID / Pa11y code / Lighthouse audit ID) · `Axes` · `Rationale` (concrete-driver class) · `Remediation pointer` (the WCAG technique naming the fix, never the fix itself).
3. **`## §Findings Index`** — table keyed by Finding ID (`Page:Selector` · `Severity` · `WCAG criterion` · `Detecting tool`), severity descending.
4. **`## §Severity Distribution`** — count table per severity per WCAG criterion, plus per-page finding count.
5. **`## §Validation Gate Outcome`** — the Phase 4 fifteen-bar attestation block (`rules/pre-emission-gate-bars.md` §2).
6. **`## §Bindings`** — outward bindings to upstream (the deployed web surface) and downstream (remediation surfaces).

Past the `files.large_output_lines` setting (default 500), plan the sections first and write them one at a time (`rules/large-files.md`).

### Phase 4 — Validation Gate

Run the fifteen-bar pre-emission gate (`rules/pre-emission-gate.md`) over the emitted artifact. Load-bearing bars for this command:

- **Authority** — zero unfilled confirmation placeholders; no fabricated findings; every finding cites a concrete `page:selector` and tool rule ID.
- **Option annotation** — every multi-option choice (severity triage, axis-attestation call) carries `**Recommended**` + concrete-driver rationale.
- **Bidirectional binding** — the Findings Index reciprocally cites every per-page finding; no orphan Finding IDs.
- **Layout** — the artifact lands at the `_inputs/a11y-audit-findings.md`.
- **Systemicity** — the artifact declares upstream (deployed web surface), downstream (remediation surface), peers (sibling audit-chain artifacts), enforcers (WCAG 2.2 AA catalog + the detecting tools that ran).

The remaining bars attest `pass` or `n/a (with reason)` per `rules/pre-emission-gate-bars.md` §1; for this command visual-leverage is `n/a` unless a focus-order-trap diagram aids comprehension, and sprints, code craft, production-ready changes are `n/a` (single sprint, no code blocks, remediation-deferred).

A failed bar blocks promotion; fix and recheck it per `rules/pre-emission-gate-bars.md` §3.

---

## Critical Rules

- **NEVER author remediation** — the surface is diagnostic; remediation routes through `/plan-execute` or user-initiated edits.
- **NEVER fabricate findings** — every finding cites a concrete `page:selector`, a tool rule ID, and the WCAG 2.2 success criterion.
- **NEVER use a vague-rationale phrase as the sole severity justification** — cite a concrete-driver class (`rules/interactive-questions-canonical-shapes.md` §3.2.1).
- **NEVER modify source** — read-only against the deployed surface; only the findings artifact is written.
- **NEVER assume.** Settle each ambiguity (scope, severity, axis attestation) from the evidence and record the decision; ask through the structured-inquiry channel when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`.
- **Per-file destructive-op floor.** Destructive ops are out of scope; were one to surface (orphan-page retirement during a related cycle), it routes through the structured-inquiry channel per-file (`rules/interactive-questions.md` §6) with the verbatim `no-default: user decision required` marker.

---

## Decision Tree

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Output

- The findings artifact at `_inputs/a11y-audit-findings.md` (executive summary + per-page findings + findings index + severity distribution + validation-gate attestation + bindings).
- An optional inventory at `_inputs/a11y-audit-inventory.md` (Phase 0).
- An optional per-page drafts directory at `_inputs/a11y-audit-per-page/` (Phase 1 raw drafts before triage).

---

## Recommended Next Step

Invoke `/docs-review` to advance the audit-chain sequence — the successor in the nine-command audit chain.
