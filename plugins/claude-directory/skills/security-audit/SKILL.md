---
name: "security-audit"
description: "Audits a repo for secrets, injection, unsafe code and vulnerable dependencies. Use for 'run a security audit' or 'check for vulnerabilities'. Threat models: threat-model-audit."
argument-hint: "<path/to/repo/> [--focus CATEGORY] [--dry-run]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/` and `skills/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. This is Apothem's text-only edition. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /security-audit — Security Posture Audit (OWASP ASVS + Top 10 + CWE Top 25)

---

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You bring the expertise of a senior security engineer in a **threat-actor posture** — you read the codebase the way an adversary would: hunting the trust boundary that fails open, the input that escapes validation, the dependency shipping a known CVE, the secret leaked into source, the permission scope that widened silently. The seven expertise axes (`rules/cognitive-identity.md` §1) name **Security** as a first-class axis; this command operationalizes it as a binding audit property.

- **Thinking steps.** Step 1 (set the obvious answer aside) — skip the trivia every linter already catches. Step 3 (invert an assumption) — invert each stated trust assumption and surface the survivors. Step 5 (ask for elegance) — the audit is a coherent threat narrative, not a bullet-list of unrelated hits.

### When not to use

One named CVE belongs to vuln-triage; threat modeling to threat-model-audit. A pending change (a diff or pull request) belongs to the harness's built-in security review of pending changes where one exists; this command audits the whole repository.

### Defer to an installed scanner

Before Phase 1, check what the session offers. When an installed skill, plugin or agent scans a whole repository for vulnerabilities, name it, hand it the pattern-level scan of Phases 1 to 3, and take its findings as this audit's input; say in the artifact which scanner ran. This command then keeps what the scanner does not do: the permission review, the input-validation walk and the logic check of Phase 2, any Phase 1 to 3 class the scanner did not cover, the dependency sweep, the ASVS / Top 10 / CWE mapping, the coverage attestation and the routing of each finding to its owner. With no such scanner, or when the user asks for this command's own scan, run every phase here.

---

## Instructions

Execute `/security-audit`: ingest the host repository, apply six audit phases against OWASP ASVS / OWASP Top 10 / CWE Top 25 coverage, and emit a severity-ranked findings artifact at the consuming suite's `_inputs/security-audit-findings.md` with concrete-driver rationale and recommended remediation per finding.

**Reference SOTA.** OWASP ASVS 5.0.0 (Application Security Verification Standard — the verification catalog; cite a requirement as `v5.0.0-<chapter>.<section>.<requirement>`) · OWASP Top 10:2025 (the web-application risk catalog) · CWE Top 25 (2026 — the weakness-class catalog). When a newer edition is current at audit time, use it and name it in §1. Governance scales with seriousness per the seriousness-scaling discipline.

---

## Pipeline Contract

> Full text in `references/pipeline-contract.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Audit-chain sequence position; Handoff Manifest; Pre-flight inquiry set; Pre-emission gate; Inquiry Cadence.

---

## Foundational Stanzas

> Full text in `references/foundational-stanzas.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; Structured Inquiry on Ambiguity.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/repo/` | Path | Yes | Root directory of the host repository under audit. MUST be a git working tree at an adopted commit. The audit cites findings against the HEAD commit SHA recorded in Phase 0. |
| `--focus CATEGORY` | Flag | No | Restrict the audit to a single category from the closed set `{secrets, injection, deserialization, path-traversal, dependencies, codeql, permissions}`; `injection` covers all of Phase 2 plus the template, regular-expression and dynamic-loading checks of Phase 3; `codeql` covers the report of any static analyzer the host runs. Useful for incremental re-audit after remediation. When omitted, all categories run. |
| `--dry-run` | Flag | No | Analyze what would be audited and report — no files written. The dry-run output enumerates the categories in scope, the tools that would invoke, the file-count under each scanner's path-filter, and the estimated runtime without committing the findings artifact. |

---

## Workflow — Six Audit Phases

**Scan delegation.** The pattern-level scan this workflow performs is owned by sibling capabilities; the command orchestrates them into an OWASP/CWE-attested findings artifact rather than re-implementing the detectors:

- **Coarse first-pass scan → `agents/security-scanner.md`.** The read-only five-class sweep (secrets · injection · unsafe-eval · unsafe deserialization · config risk) is the security-scanner agent's owned surface. Unless an installed scanner took the scan (Defer to an installed scanner, above), Phases 1–3 by default dispatch that sweep to the security-scanner subagent through the Agent tool and consume its severity-tagged report: it runs read-only and keeps the raw matches out of the main thread. When an installed scanner took the scan, dispatch the subagent only for the classes that scanner did not cover. For a few files, or where no subagent can start, the command runs the same five classes inline; no class is skipped, and the findings artifact MUST then say the sweep ran inline and why. The command does not re-derive the grep classes — it deepens the agent's first-pass into the per-category OWASP ASVS / Top 10 / CWE mapping and the validation-gate-attested artifact. Deep dataflow scanning still defers to the scanners the host's CI runs per the agent's deferral contract.
- **Leaked-credential disposition → `skills/secret-rotation`.** A confirmed live-credential finding (Phase 1) routes its remediation to the secret-rotation skill (revoke-before-re-issue, indirection rewiring, residue verification); the command records the routed owner per finding, it does not rotate inline.
- **CVE / advisory disposition → `skills/vuln-triage`.** Each dependency-CVE and static-analysis finding (Phase 4) routes its severity-classify-and-remediation-route disposition to the vuln-triage skill's seven-field triage record; the command consumes the triage band, it does not re-publish CVSS or re-solve the graph.

### Phase 0 — Input Ingest

> Full text in `references/step-01-input-ingest.md`. MUST read it in full before executing this step.

### Phase 1 — Secrets + Permissions Sweep

> Full text in `references/step-02-secrets-permissions-sweep.md`. MUST read it in full before executing this step.

### Phase 2 — Input-Validation + Injection-Surface Walk

> Full text in `references/step-03-input-validation-injection-surface-walk.md`. MUST read it in full before executing this step.

### Phase 3 — Deserialization + Path-Traversal + RCE Audit

**Deserialization safety.** Find every call that rebuilds live objects from bytes or text and can run code or pick the type while doing so. Examples: `pickle.load(...)`, `pickle.loads(...)`, `marshal.loads(...)`, `dill.loads(...)`, `cloudpickle.loads(...)` and `yaml.load(...)` without `Loader=yaml.SafeLoader` in Python, `ObjectInputStream.readObject()` in Java, `BinaryFormatter` in .NET, `unserialize(...)` in PHP, `Marshal.load(...)` in Ruby, `node-serialize` in Node.js. Any whose input is not provably trusted (immediate-prior-write by the same process; integrity-protected via signature) is **HIGH** (CWE-502 Deserialization of Untrusted Data; OWASP Top 10 A08:2025 Software or Data Integrity Failures). Recommend a data-only format (such as JSON) read by a safe parser (for example `json.loads`, or `yaml.safe_load` for YAML) and checked against a schema, or a signature check before the bytes are read.

**Path-traversal surfaces.** Walk every external-input file-path operation — open, join, copy, extract, delete, serve. Verify that the path is resolved to its real location, links included, and then checked to sit inside an authorized root (for example `Path.resolve()` with `is_relative_to(root)` in Python, `path.resolve()` with a separator-aware prefix check in Node.js, `toRealPath()` with `startsWith(root)` in Java). Archive extraction gets the same check for every entry. Findings cite CWE-22 (Path Traversal) and OWASP ASVS V5 (File Handling).

**RCE and related surfaces beyond deserialization.** Find every template the user can supply or alter (template injection, CWE-1336), every HTML template engine that runs with escaping off (for example `jinja2.Environment(autoescape=False)`; this one is cross-site scripting, CWE-79), every regular expression built from user input or prone to catastrophic backtracking on an engine without a time limit, and every module, class or plugin loaded by a name the user controls (for example `importlib.import_module(user_input)`). Classify by weakness (CWE-94 Code Injection; CWE-1333 inefficient regular expression, a denial of service rather than code execution).

### Phase 4 — Dependency-CVE + Static-Analysis Sweep

> Full text in `references/step-05-dependency-cve-static-analysis-sweep.md`. MUST read it in full before executing this step.

### Phase 5 — Findings Emission + Validation Gate

Emit the consuming suite's `_inputs/security-audit-findings.md` with the sections:

1. **`## §1 Audit Metadata`** — HEAD commit SHA, ISO-8601 timestamp, scope (full / `--focus` value), the ecosystems found, and a tool table (tool · version · ecosystem · ran, or not run and why).
2. **`## §2 Executive Summary`** — per-severity counts (HIGH / MEDIUM / LOW) per category + the top-three findings ordered by exploitability × impact.
3. **`## §3..§N` Per-Category Findings** — one section per audited category (Secrets · Permissions · Input-Validation · Shell-Injection · SQL-Injection · Cross-Site-Scripting · Server-Side-Request-Forgery · Access-Control · Deserialization · Path-Traversal · RCE · Dependency-CVE · Static-Analysis). Each finding carries identifier (`SF-<N>`) · severity · CWE mapping · OWASP ASVS / Top 10 mapping · file:line-range + commit SHA · observed pattern · recommended remediation · concrete-driver rationale per `rules/interactive-questions-canonical-shapes.md` §3.2.1.
4. **`## §Coverage Attestation`** — explicit attestation against OWASP ASVS 5.0.0 chapters, OWASP Top 10:2025 categories, and CWE Top 25 (2026) weaknesses; uncovered chapters / categories / weaknesses named with rationale.
5. **`## §Validation Gate Outcome`** — the fifteen-bar gate attestation block per `rules/pre-emission-gate-bars.md` §2.
6. **`## §Bindings`** — the artifact's outward bindings.

Apply incremental generation per `rules/large-files.md` above the `files.large_output_lines` setting (default 500). Run the fifteen-bar gate per `rules/pre-emission-gate.md` (per-bar table at `rules/pre-emission-gate-bars.md` §1). Security-tier deltas: **Authority** (every finding cites a verified file:line + commit SHA; no fabrication; secret evidence redacted); **Option annotation** (every severity-boundary, accepted-risk, and false-positive call carries `**Recommended**` + concrete-driver rationale). Iterate on bar failure per §3 until every bar passes or the `review.round_cap` setting (default 3) is reached, which returns BLOCKED, then emit the attestation block.

---

## Critical Rules

- **NEVER commit secret evidence verbatim.** Raw token values, private-key bodies, and live-credential strings are redacted in the findings artifact; run every secret scanner with its redaction option on, and redact the output of one that has none before it is stored or quoted. Cite the pattern signature, file path, and commit SHA — never the secret itself.
- **NEVER assume.** Settle a severity from the evidence and record the reason; ask through the structured-inquiry channel when it stays genuinely uncertain, and always for an accepted-risk approval or a false-positive disposition.
- **NEVER fabricate authoritative data.** Identity (of the system-under-audit), scope (full vs. partial audit), security (rotation cadence, accepted-risks list), and infrastructure (endpoints, allowlists) route through `rules/authority-inquiry.md`.
- **NEVER emit findings without the validation-gate attestation.** Phase 5 is non-optional; gate failure blocks promotion.
- **NEVER widen severity to chase a finding count.** Severity classification follows the concrete-driver rationale per `rules/interactive-questions-canonical-shapes.md` §3.2.1; inflation is a structural failure of the audit.
- **NEVER use vague-rationale phrases.** Every severity approval cites a concrete-driver class — CVSS score with source, public exploit availability with reference, OWASP / CWE mapping with section anchor, observed ecosystem state with reproducible evidence pointer.
- **Per-file destructive-op floor.** When remediation surfaces require deletion / rename / overwrite of repository artifacts (legacy secret-bearing files, deprecated configuration), route each operation through the structured-inquiry channel per file per `rules/interactive-questions.md` §6.

---

## Decision Tree

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Output

- The findings artifact at the consuming suite's `_inputs/security-audit-findings.md` (per-category findings with severity / CWE / OWASP mapping / evidence pointer / recommended remediation + coverage attestation + validation-gate attestation).
- The updated Handoff Manifest at the consuming suite's `_inputs/handoff-manifest.yml` with the findings-artifact path + per-severity counts + OWASP ASVS coverage attestation + CWE Top 25 coverage attestation + Phase 5 gate attestation.
- An optional input-inventory working file at the consuming suite's `_inputs/security-audit-input-inventory.md` (Phase 0 read inventory).

---

## Recommended Next Step

Invoke `/architecture-review` to advance the audit chain; `/architecture-review` is the successor in the nine-command audit chain.
