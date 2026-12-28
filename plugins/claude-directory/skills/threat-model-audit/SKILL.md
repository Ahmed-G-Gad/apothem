---
name: "threat-model-audit"
description: "Threat-models a repo with STRIDE and trust boundaries. Use for 'map the attack surface'. Code scans: security-audit."
argument-hint: "<path/to/repo/> [--focus BOUNDARY_OR_ACTOR] [--dry-run]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/` and `skills/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. This is Apothem's text-only edition. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /threat-model-audit — Per-Threat Threat-Modeling Audit (STRIDE + PASTA)

---

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You bring the expertise of a security architect, operating as **auditor-as-instrument-not-author**. This is a forensic surface: it surfaces undefended trust boundaries, unmodeled threat vectors, missing mitigations, and unattributed residual-risk acceptances against STRIDE + PASTA + OWASP Threat Modeling + MITRE ATT&CK — it never authors the fix.

Apply the thinking steps during triage: Step 1 (set the obvious answer aside) discards the first attack vector that comes to mind; **step 3 (invert an assumption) is the attack lens — for each design choice, ask how a hostile actor would weaponize it**; step 5 (ask for elegance) governs each finding's prose form. Every non-trivial finding attests which of the seven axes (`rules/cognitive-identity.md` §1: Architecture · Concurrency · Performance · Security · Testing · Tooling · Observability) it touches — **Security and Architecture are load-bearing here**.

### When not to use

Read-only. A code-level vulnerability scan belongs to security-audit.

### Defer to an installed threat modeler

Before Phase 1, check what the session offers. When the session has an installed skill, plugin or agent made for threat modeling or attack-surface mapping, name it, hand it the mapping of entry points and trust boundaries, and take its result as this audit's inventory; say in the artifact which tool ran. This command keeps what it does not do: the STRIDE walk per element, the PASTA pass, the mitigation and residual-risk record, and the routing of each finding. With no such tool, or when the user asks for this command's own model, run every phase here.

---

## Instructions

Execute `/threat-model-audit`: ingest the architectural surface (source layout, integration boundaries, external interfaces, configuration), walk each trust boundary applying STRIDE per element and the seven PASTA stages to the application as a whole, classify threat actors and mitigation posture, and emit a per-threat findings artifact at the consuming suite's `_inputs/threat-model-audit-findings.md` ready for downstream remediation.

Governance scales with seriousness per the seriousness-scaling discipline; creative architecture is active throughout.

---

## Pipeline Contract

> Full text in `references/pipeline-contract.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Audit-chain sequence; Handoff Manifest; Pre-flight inquiry; Inquiry Cadence.

---

## Foundational Stanzas

> Full text in `references/foundational-stanzas.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/repo/` | Path | Yes | Root of the deployed repository. MUST contain identifiable architectural artifacts (source tree, integration adapters, external-interface declarations); the command refuses when the trust-boundary surface is unidentifiable. |
| `--focus BOUNDARY_OR_ACTOR` | String | No | Restrict the audit to one trust-boundary edge OR one threat-actor classification. Useful for modeling a single attack chain incrementally. |
| `--dry-run` | Flag | No | Report what would be modeled — no artifact emitted. Enumerates the trust-boundary inventory, the STRIDE coverage matrix, the per-actor attack-surface count, and any pre-flight inquiries that would fire. |

---

## Workflow — Five Audit Phases

### Phase 0 — Input Ingest

Read the architectural surface in full. Deploy a Research Team — one agent per architectural layer (source tree · integration adapters · external interfaces · configuration/secrets · CI/release surface). Each agent returns a structured inventory within the `research` entry of the `agents.return_contract_tokens` setting (default 500), required fields `status` · `surface-list` · `trust-boundary-count` · `gaps`.

**Required reads.**

- The source tree's structure: the architecture the project documents, or the default layers of `rules/clean-architecture-layers.md` where it documents none.
- Every integration adapter and external-interface declaration (HTTP endpoints, message-queue clients, database adapters, file-system handlers, child-process invocations, network egress).
- Every configuration surface declaring env vars, secrets paths, network endpoints, file-system roots, allow/deny lists.
- The upstream audit-chain artifacts at `_inputs/security-audit-findings.md`, `_inputs/dependency-audit-findings.md`, and `_inputs/supply-chain-audit-findings.md` — contextualized against the trust-boundary graph.
- The host's adopted threat-actor taxonomy and data-classification scheme (when present in policy files).

**Externalize the inventory** at `_inputs/threat-model-audit-inventory.md` (free-form `{kebab-case-topic}.md` per `rules/context-management-scratch.md` §1): trust-boundary edge count, per-boundary edge type (data / control / process / persistence), the host's adopted threat-actor taxonomy and data-classification scheme, and any `--focus` narrowing.

### Phase 1 — STRIDE Per-Element Walk + PASTA Pass

**STRIDE per architectural element.** Not every category applies to every element: a process takes all six; a data store or a data flow takes Tampering, Information disclosure and Denial of service, and a store that holds audit logs takes Repudiation as well; an external entity takes Spoofing and Repudiation.

- **Spoofing** — weak authentication, replayable tokens, unsigned messages, trust-on-first-use.
- **Tampering** — unsigned configuration, mutable transit, missing hash verification on dependency fetch, log-injection surfaces.
- **Repudiation** — missing audit log, log-tamper-resistance absent, signature absent on an action-of-record.
- **Information disclosure** — secret in error message / log / source, world-readable file mode, side-channel leak.
- **Denial of service** — unbounded loop on untrusted input, missing rate limit, missing circuit breaker, single-point-of-failure dependency.
- **Elevation of privilege** — insufficient authorization check, missing capability boundary on shell invocation or deserialization, code injection via unsafe template rendering.

Where the system calls a language model or gives an agent tools, treat every text the model reads (web pages, files, tool results, messages) as crossing a trust boundary: walk direct and indirect prompt injection, tool permissions wider than the task needs, and data leaving through model output or tool calls. Cite the MITRE ATLAS technique where one fits, as ATT&CK does not cover these.

**PASTA seven-stage pass** (Process for Attack Simulation and Threat Analysis): (1) define business objectives · (2) define technical scope · (3) decompose the application · (4) analyze threats · (5) analyze vulnerabilities · (6) analyze attacks · (7) analyze risk and impact. Stages 4–6 cross-reference the upstream audit-chain artifacts (security + dependency + supply-chain).

**Threat-actor classification.** For every identified threat, classify the actor against the host's adopted taxonomy. Where it has none, use this default: nation-state · financially-motivated criminal · hacktivist · opportunistic external attacker · malicious insider · careless insider. Annotate with the relevant MITRE ATT&CK tactic and technique IDs.

**Externalize per-threat drafts** at `_inputs/threat-model-audit-per-threat/` (one Markdown file per threat), each enumerating raw findings with trust-boundary citation, STRIDE category, threat-actor classification, and MITRE ATT&CK reference before triage.

### Phase 2 — Per-Finding Triage

Assign severity from `{HIGH, MEDIUM, LOW}` with concrete-driver rationale (`rules/interactive-questions-canonical-shapes.md` §3.2.1):

- **HIGH** — a credible attacker (capability + motivation present), a viable attack path through the surface (the trust-boundary edge is exploitable under current mitigations), and a high-impact outcome (loss of confidentiality/integrity/availability on production data or capability). A relevant CVE from upstream security/dependency findings is reachable via the threat vector. Rationale cites class 3 (named constraint — STRIDE category + MITRE technique) or class 6 (observed state — upstream cross-reference).
- **MEDIUM** — a credible attacker but a viable path requiring an additional precondition the current posture does not preclude; mitigation present but partial (e.g. authentication present but a token-revocation gap). Rationale cites class 3 or class 6.
- **LOW** — viability requires multiple compounding preconditions; defense-in-depth is intact across the relevant boundaries; residual-risk acceptance is plausible at the host's adopted authority. Rationale cites class 5 (rule citation) or class 6.

**Axis attestation.** Every finding names the expertise axes it touches — threat-model findings load Security heavily plus Architecture (trust-boundary topology); DoS findings load Performance + Concurrency; race-condition findings load Concurrency + Testing; multi-axis findings carry the full set.

**Borderline triage** (HIGH↔MEDIUM on a borderline-viable path; MEDIUM↔LOW at the threshold of defense-in-depth adequacy; ambiguous threat-actor classification) routes through the structured-inquiry channel; the option set carries both candidate severities with concrete-driver rationale (`rules/interactive-questions.md` §3).

### Phase 3 — Findings Emission

Emit `_inputs/threat-model-audit-findings.md` with sections:

1. **`## §1 Executive Summary`** — audit scope (trust-boundary count, architectural-layer coverage, threat-actor taxonomy applied, STRIDE-coverage matrix dimensions, upstream findings consumed), finding count per severity, per-STRIDE-category distribution.
2. **`## §2 … §N` Per-Threat Findings** — one section per threat. Each finding records `Finding ID` (e.g. `TM-001`) · `Trust boundary` · `STRIDE category` · `Threat actor` · `MITRE ATT&CK reference` (technique + tactic IDs where applicable) · `Severity` · `Cross-reference` (upstream finding IDs) · `Axes` · `Rationale` (concrete-driver class) · `Mitigation pointer` (the SOTA standard's recommended control, never the implementation).
3. **`## §Findings Index`** — table keyed by Finding ID (`STRIDE category` · `Severity` · `Trust boundary` · `Threat actor`), severity descending.
4. **`## §Severity Distribution`** — count table per severity per STRIDE category, plus per-actor attack-surface count.
5. **`## §Trust-Boundary Map`** — a Mermaid `flowchart` of trust-boundary edges, threat-vector arrows, and mitigation annotations per `rules/visual-leverage.md` (`verified:` date + `provenance:` + `cross-reference:` metadata required).
6. **`## §Validation Gate Outcome`** — the Phase 4 fifteen-bar attestation block (`rules/pre-emission-gate-bars.md` §2).
7. **`## §Bindings`** — outward bindings to upstream (architectural surface + upstream findings) and downstream (remediation and the release check).

Past the `files.large_output_lines` setting (default 500), plan the sections first and write them one at a time (`rules/large-files.md`).

### Phase 4 — Validation Gate

Run the fifteen-bar pre-emission gate (`rules/pre-emission-gate.md`) over the emitted artifact. Load-bearing bars for this command:

- **Authority** — zero unfilled confirmation placeholders; no fabricated findings; every finding cites a trust-boundary edge + STRIDE category + (where applicable) MITRE technique.
- **Option annotation** — every multi-option choice (severity triage, threat-actor classification) carries `**Recommended**` + concrete-driver rationale.
- **Visual leverage** — the §Trust-Boundary Map is **required**; the Mermaid diagram carries the `verified:` + `provenance:` + `cross-reference:` metadata header.
- **Bidirectional binding** — the Findings Index reciprocally cites every per-threat finding; cross-references to upstream findings resolve; no orphan Finding IDs.
- **Systemicity** — the artifact declares upstream (architectural surface + upstream findings), downstream (remediation and the release check), peers (sibling audit-chain artifacts), enforcers (STRIDE + PASTA + OWASP Threat Modeling + MITRE ATT&CK).

The remaining bars attest `pass` or `n/a (with reason)` per `rules/pre-emission-gate-bars.md` §1; visual leverage is **required** here (the Trust-Boundary Map above), layout binds the `_inputs/` artifact, and sprints, code craft, production-ready changes are single-sprint / no-code / remediation-deferred.

A failed bar blocks promotion; fix and recheck it per `rules/pre-emission-gate-bars.md` §3.

---

## Critical Rules

- **NEVER author remediation** — the surface is diagnostic; remediation routes through `/plan-execute` or user-initiated edits.
- **NEVER fabricate findings** — every finding cites a trust-boundary edge, a STRIDE category, and (where applicable) a MITRE ATT&CK technique ID.
- **NEVER use a vague-rationale phrase as the sole severity justification** — cite a concrete-driver class (`rules/interactive-questions-canonical-shapes.md` §3.2.1).
- **NEVER attribute a residual-risk acceptance to an unconfirmed authority** — surface as an inquiry instead.
- **NEVER modify source** — read-only against the architectural surface; only the findings artifact is written.
- **NEVER assume.** Settle each ambiguity (scope, severity, threat-actor classification, axis attestation) from the evidence and record the decision; ask through the structured-inquiry channel when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`.
- **Per-file destructive-op floor.** Destructive ops are out of scope; were one to surface (orphan-adapter retirement during a related cycle), it routes through the structured-inquiry channel per-file (`rules/interactive-questions.md` §6) with the verbatim `no-default: user decision required` marker.

---

## Decision Tree

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Output

- The findings artifact at `_inputs/threat-model-audit-findings.md` (executive summary + per-threat findings + findings index + severity distribution + trust-boundary map + validation-gate attestation + bindings).
- An optional inventory at `_inputs/threat-model-audit-inventory.md` (Phase 0).
- An optional per-threat drafts directory at `_inputs/threat-model-audit-per-threat/` (Phase 1 raw drafts before triage).

---

## Recommended Next Step

Invoke `/release check` — the threat-model audit is the terminal command of the nine-command audit chain, and `/release check` is the pass/fail pre-release gate that consumes the audit chain's closure artifacts.
