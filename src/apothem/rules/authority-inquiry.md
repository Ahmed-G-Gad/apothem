---
name: "authority-inquiry"
description: "Inquire, do not invent — names, emails, handles, hostnames, organizations, scope, security, naming, infrastructure, and version pins are discovered or asked, never fabricated. Routes through the structured-inquiry channel."
pathFilter: ""
alwaysApply: true
---

# Rule: Authoritative Inquiry — Inquire, Do Not Invent

## What this rule enforces

This rule binds **M5 — Authority Principle** (inquiry half; the discovery half lives at `rules/host-discovery.md`). The ecosystem MUST NOT fabricate personal, authoritative, or otherwise user-bound data. Names, emails, handles, hostnames, organizations, tenants, endpoints, credentials, scope direction, unapproved naming choices, retention policies, version pins on host-mutable surfaces, and undeclared infrastructure decisions — none is invented. Each is either (i) **discovered** from an agreed host source of truth with provenance recorded per `rules/host-discovery.md`, or (ii) **inquired** from the user via the typed inquiry surface at `rules/interactive-questions.md`. A plausible-looking guess is never an acceptable substitute for either path.

## Pre-conditions

The rule applies whenever any host-project artifact about to be emitted depends on data in one of the seven inquiry categories below. Required-category inquiries (Identity, Scope direction, Security, Naming-of-public-surfaces) MUST block emission until answered; optional-category inquiries fall back to the **Recommended** option per `rules/interactive-questions-detail.md` and record the fallback as a finding.

## Required behavior

### The Seven Inquiry Categories

The seven categories are: **Identity**, **Scope direction**, **Preference**, **Security**, **Naming**, **Infrastructure**, **Version pins**. An unanswered required inquiry stays in the artifact as a `<USER-CONFIRM:id=<id>>` placeholder, which pre-emission gate row 5 rejects.

(Companion Sub-Rule Anchor) See `rules/authority-inquiry-categories.md` §1

### Inquiry surface — structured channel

Every inquiry MUST route through the structured-inquiry schema at `rules/interactive-questions.md` §2, which owns the question shape, options, annotations and destructive-op confirmation. This rule names *what* must be inquired, *when*, and which categories are required. Where the host runtime exposes no structured inquiry, the prose fallback at `rules/interactive-questions.md` §5 replaces it, and every fallback use MUST be logged in the change ledger per `rules/disclosure-ledger.md`.

### Carved-Out Auto-Decisions

A closed catalog of carve-out classes (pure validity, pure rigor, universally-safe security, pure formatting normalization, internal reference repair) is decided **without inquiry** and disclosed as `[Default — applied: <decision>; class: <carve-out>]`. Anything outside the carve-out goes through the inquiry surface.

(Companion Sub-Rule Anchor) See `rules/authority-inquiry-categories.md` §2

### Definite, checked and reasoned

Work, decisions and replies are definitive, and every "done" or "pass" names what was checked. Never pass off an invented figure, quotation, source, link, result or file content as real; label made-up examples and hypotheticals. When something cannot be confirmed, say "I cannot confirm this" and what would confirm it; label code you did not run as untested. An option marked (Recommended) states its reason and the evidence behind it.

(Companion Sub-Rule Anchor) See `rules/definitiveness-virtues.md` §4A

## Disclosure surface

Every inquiry outcome, carve-out default and unresolved placeholder is recorded in the disclosure ledger per `rules/disclosure-ledger.md`; `conformity/user_confirm_grep.py` enforces placeholder absence at hook level.

(Companion Sub-Rule Anchor) See `rules/authority-inquiry-categories.md` §4

## Failure tells

(Companion Sub-Rule Anchor) See `rules/authority-inquiry-categories.md` §3

## Bindings

- **Drives →** Every authoritative-data emission across every ecosystem surface. The pre-flight inquiry set at every `commands/*.md` Step 1. The inquiry surface every `agents/*.md` return format carries. The mechanical `<USER-CONFIRM:…>`-placeholder grep at `conformity/user_confirm_grep.py`.
- **Satisfies →** the fifteen-mandate registry row **M5 — Authority Principle**.
- **Established by ↑** the fifteen-mandate registry (establishes M5).
- **Gated by ←** The trivial-vs-non-trivial threshold (trivial work runs only the placeholder-presence check). Always-on classification (this rule loads in every session).
- **Cross-bound with ↔** `rules/authority-inquiry-categories.md` (path-filtered companion sub-rule carrying the §1 seven-category catalog, §2 carve-out auto-decisions, and §3 failure-tells enumeration). `rules/interactive-questions.md` (the structured-inquiry invocation schema, three-segment annotation, recommendation taxonomy, harness fallback, and per-file destructive-op confirmation are owned there; this rule carries the seven-category outward-projection catalog and delegates the structured-inquiry subset). `rules/host-discovery.md` (M5 discovery half — the discovery and inquiry halves form a complete coverage of authority data). `rules/disclosure-ledger.md` (M2 — every inquiry outcome and carve-out default is recorded in the ledger). `rules/interactive-questions-detail.md` (M7 — every inquiry's option set carries the recommended marker). `rules/operational-mandates.md` §CM-2 Zero Assumptions (M5 is the outward-projection form of CM-2's structured-inquiry discipline). `rules/pre-emission-gate.md` (M4 — bar 5 of the gate enforces this rule's `<USER-CONFIRM:…>`-placeholder absence and unresolved-inquiry array population). `rules/i18n-discipline.md` (M5 — cohort amendments routed via the structured-inquiry channel). `rules/authoritative-referencing-access.md` (M5 — the inaccessible-source escalation reaches a trusted source through the user-interview channel owned here). ↔ `rules/authoritative-referencing-quotation.md` (M5 — a reproduction whose scope is in genuine doubt surfaces as an open question rather than a self-issued legal opinion). ↔ `rules/code-craft-conventions.md` (M5 — silence-routed choices). ↔ `rules/definitiveness.md` (M5 — removed-prescription cases route to the inquiry surface). ↔ `rules/definitiveness-virtues.md` (M5 — removed-prescription cases route to the inquiry surface). ↔ `rules/disclosure-ledger-markers.md` (M5 — `[Inquiry — …]` and `[Default — …]` markers). ↔ `rules/expertise-posture.md` (M5 — expert certainty never overrides authoritative-data inquiry). ↔ `rules/expertise-posture-elements.md` (M5 — expert certainty never overrides authoritative-data inquiry). ↔ `rules/host-discovery-manifests.md` (M5 inquiry half — when discovery encounters silence, route through the inquiry surface). ↔ `rules/i18n-discipline-locale-cohorts.md` (M5 — cohort amendments route through the structured-inquiry channel). ↔ `rules/pre-emission-gate-bars.md` (this rule is among the M-rules named in the gate's "Failure → action" column; the bar-level catalog cross-binds each). ↔ `rules/production-ready-prs.md` (M5 — visibility-gap inquiries route through the structured channel; long-lived approvals like LICENSE / CHANGELOG-format / CI-platform never silently installed). ↔ `rules/production-ready-prs-surfaces.md` (M5 — visibility-gap inquiries route through the structured channel). ↔ `rules/visual-leverage.md` (M5 — silent host on notation routes through inquiry surface). ↔ `rules/human-sign-off.md` (↔ reciprocal of the peer's Cross-bound citation).
