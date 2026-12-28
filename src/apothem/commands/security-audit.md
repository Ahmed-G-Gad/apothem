---
name: "security-audit"
version: "0.1.0"
updated: "2026-12-23"
description: "Audits a repo for secrets, injection, unsafe code and vulnerable dependencies. Use for 'run a security audit' or 'check for vulnerabilities'. Threat models: threat-model-audit."
argument-hint: "<path/to/repo/> [--focus CATEGORY] [--dry-run]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep, Agent"
---

# /security-audit — Security Posture Audit (OWASP ASVS + Top 10 + CWE Top 25)

---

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

**Pipeline position.** The audit chain's security slot. This command consumes the deployed repository at its current HEAD and emits the security-audit findings artifact downstream users consume during audit-chain triage. It does not feed a further `/plan` stage; its output is the adopted record of the security posture at audit time.

**Audit-chain sequence position.** **Upstream:** `/code-audit`. **Downstream:** `/architecture-review`. Position 2 of 9 in the audit-chain linear sequence (`/code-audit → /security-audit → /architecture-review → /ux-review → /a11y-audit → /docs-review → /dependency-audit → /supply-chain-audit → /threat-model-audit`).

**Handoff Manifest.**

- **Consumed.** The consuming suite's `_inputs/handoff-manifest.yml` per the schema at `templates/handoff-manifest.yaml` when invoked from a plan-suite context. The manifest names the repository path, the audit scope (full / focused via `--focus`), and any prior audit's findings artifact for delta comparison.
- **Emitted.** The same manifest augmented with the findings-artifact path (`_inputs/security-audit-findings.md`), the per-category severity counts (HIGH / MEDIUM / LOW), the OWASP ASVS coverage attestation, the CWE Top 25 coverage attestation, and the Phase 5 validation-gate attestation block.

**Pre-flight inquiry set.** Phase 0 (Input Ingest) emits the typed inquiry set per `rules/authority-inquiry.md`. Every authority-bearing audit decision — secrets-rotation cadence, accepted-risks list, trusted-action allowlist, MCP-server auth endpoint specifics, false-positive triage outcomes — surfaces as a structured-inquiry invocation with the three-segment option annotation per `rules/interactive-questions.md` §3.

**Pre-emission gate.** Phase 5 (Findings Emission + Validation Gate) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate findings artifact before promotion. The gate attestation block is recorded inside the emitted findings artifact and surfaced in the Handoff Manifest. Failure on any bar blocks promotion until resolved per the iterate-on-failure protocol at the gate rule's §3.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, whenever a call is genuinely uncertain: a severity on the HIGH/MEDIUM boundary, an accepted risk, a false-positive disposition, a dependency-CVE waiver, a static-analysis triage, or a gate bar marked `n/a`. Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`); every non-neutral recommendation cites a concrete-driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1. Batch questions up to the harness's own per-call limit; never trade a needed question for fewer interruptions.

---

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (producing the security-audit findings artifact for a host repository). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel. REFUSE audit execution against a repository whose ownership / scope / authorized-tester boundary is unclear — security audits against unauthorized systems are out-of-mission. REFUSE to publish findings whose disclosure timing exceeds the coordinated-disclosure window the user has adopted — surface the disclosure-timing question as an inquiry.

### Output Surface

The findings artifact lands at the consuming suite's `_inputs/security-audit-findings.md` per the suite-locality invariant at `rules/context-management-scratch.md` §2, or at a path the user names. With no suite (none named, and none this session is working in), the review folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<slug>/` stands for the suite: create it with `_inputs/` and `_outputs/`, or reuse the one this review already has. In a git project, before the first write, run `git check-ignore -q .apothem/private` at the project root; when it fails, add the `.gitignore` block of `rules/canonical-layout.md` §8, which a read-only command may do too, and tell the user. NEVER write the findings artifact outside the suite folder or the path the user named; NEVER commit secret-bearing evidence (raw token values, private-key bodies) into the artifact — redact per the secret-hygiene discipline of `rules/code-craft-conventions.md` §5 (the language binding, such as `rules/code-craft-python.md` §4.1, adds detail).

### Structured Inquiry on Ambiguity

When uncertain about identity / scope / preference / security / naming / infrastructure / version data — or about any branch-point or judgment call that materially affects the audit outcome — route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Free-form prose questions as primary input are forbidden. NEVER fabricate authoritative data. The Phase 0 input-ingest is the dominant inquiry surface; every authority-bearing audit assumption surfaces there.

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

**Find the ecosystems first.** List every language, package manager and framework in the repository from its manifests and file types per `rules/host-discovery.md`. For each one, pick the scanners in this order: the ones the host already configures or runs in CI, then the ecosystem's own official tool, then a cross-language tool. A tool that is not installed is recorded as not run, with what it would have covered; it is never reported as a pass. Every tool and call named in the phases below is an example, not a requirement, and no ecosystem is swept first or skipped because another is present.

Read the host repository's surface in full. Deploy a Research Team for parallel ingest — one agent per surface (manifests, CI workflows, source-tree structure, dependency lockfiles, secrets-management configuration, `.github/` configuration). Each returns a structured summary within the `research` entry of the `agents.return_contract_tokens` setting (default 500) with required fields `status` · `summary` · `evidence` · `gaps`.

**Required reads.**

- **Manifests** of every ecosystem present (for example `package.json`, `pyproject.toml`, `setup.cfg`, `requirements*.txt`, `Pipfile`, `pom.xml`, `Cargo.toml`, `go.mod`, `*.csproj`, `Gemfile`, `composer.json`) — dependency declarations, version pins, build configuration.
- **Lockfiles** beside them (for example `package-lock.json`, `yarn.lock`, `uv.lock`, `poetry.lock`, `Pipfile.lock`, `Cargo.lock`, `Gemfile.lock`; for Go, `go.mod` through `go list -m all`) — the transitive tree for CVE matching.
- **CI configuration** (for example `.github/workflows/*.yml`, `.gitlab-ci.yml`) — CI permission scopes, action-pinning policy, secrets references, deployment surface.
- **`.gitignore` + `.gitattributes` + `*.secrets` / `*.env*` exclusion patterns** — the secret-exposure surface.
- **Source tree** — every public entry point (CLI, web endpoint, API surface, deserialization boundary, shell-execution call site).
- **Prior findings artifact** when `--focus` resumes a partial audit.

**Record the HEAD commit SHA** for the findings artifact's §1 Audit Metadata so every finding is reproducible against an adopted commit.

**Externalise** a working inventory at the consuming suite's `_inputs/security-audit-input-inventory.md` per `rules/context-management-scratch.md` §1.

### Phase 1 — Secrets + Permissions Sweep

**Secrets sweep — dispatches `agents/security-scanner.md` (secrets class).** Unless an installed scanner covered secrets, dispatch the security-scanner agent's read-only secrets sweep (its owned coarse first-pass). Then deepen it with a secret scanner over the tree and over the full version-control history, with redaction on (for example `gitleaks dir . --redact` for the tree and `gitleaks git . --redact --log-opts="--all"` for every ref, cross-checked with `trufflehog filesystem . --no-verification`; without that flag TruffleHog tests each secret by logging in with it, which needs the user's approval; TruffleHog has no redaction option and prints the raw value, so keep only its file, line and detector name), to surface secrets that landed in history but were removed from HEAD. The agent's per-finding category set (raw API keys, OAuth tokens, private-key bodies, DB connection strings with embedded passwords, JWT signing keys, cloud credentials) carries through; the command does not re-enumerate it. Each finding cites file path, line range, commit SHA, and the matched secret-pattern signature. Severity floor: **HIGH** for live credentials; **MEDIUM** for revoked or expired credentials with the evidence cited; **LOW** for test and placeholder values. A false positive is recorded as a disposition with its evidence, not as a finding. Each **HIGH** live-credential finding routes its remediation to `skills/secret-rotation` per finding (the command records the routed owner; it never rotates inline).

**Permission-scope analysis.** For every CI workflow, verify the points below; they are worded for GitHub Actions, and another CI system gets its equivalent (job token scope, pinned images and includes, untrusted merge requests): (a) the workflow-level `permissions:` block declares minimum scope rather than inheriting the repo default; (b) job-level `permissions:` blocks narrow further where the job admits it; (c) third-party action invocations are pinned to commit SHAs (per `rules/production-ready-prs-surfaces.md` §2 supply-chain posture preservation), not version tags or branch names; (d) `pull_request_target:` triggers do not run untrusted PR code with elevated permissions. Each finding cites the workflow path, line range, over-permissioned scope, and recommended narrower scope.

### Phase 2 — Input-Validation + Injection-Surface Walk

**Input-validation surface.** Identify every external-data boundary — HTTP request handlers, CLI argument parsers, config-file readers, message-queue consumers, file uploads, third-party API responses. For each, verify the input is validated against an explicit schema (a schema or validation library, for example JSON Schema or Pydantic; a typed parser; or a hand-written guard) before reaching business logic. Findings cite the boundary site, the absent validation, the downstream consumer that trusts the unvalidated input, and the violated OWASP ASVS requirement (V2 Validation and Business Logic, or V1 Encoding and Sanitization where the missing step is output encoding).

**Command- and code-injection surfaces.** Run the static analyzer chosen in Phase 0 (for example `semgrep scan` with a rule set the user accepts, as `--config auto` pulls rules from Semgrep's servers and sends usage metrics by default; or `bandit -r . -ll` for Python), then find every call that hands a string to a shell, an interpreter or a dynamic evaluator. Examples: `subprocess.run(..., shell=True)`, `os.system(...)`, `os.popen(...)`, the eval and exec functions in Python, `child_process.exec(...)` in Node.js, `Runtime.exec(...)` in Java, `exec.Command("sh", "-c", ...)` in Go, backticks or `system(...)` in Ruby and PHP, the PowerShell command that runs a string as code, an unquoted eval in a shell script. Classify each: untrusted-input → **HIGH** (direct RCE, CWE-78 OS Command Injection); user-trusted-input → **MEDIUM** (surface exists; reachability requires user authorization); literal-only-input → **LOW** (no injection surface; lint-noise).

**SQL-injection surfaces.** Walk every DB-query call site; verify that values are bound as parameters by the driver, query builder or ORM, never joined into the query text (for example `cursor.execute(query, params)` with psycopg2, or `text()` with bound parameters in SQLAlchemy). Examples of the unsafe form: an f-string or template literal inside a query call, `Statement` with `+` in Java where `PreparedStatement` fits, a raw-query escape hatch in an ORM. Apply the same check to other query languages (NoSQL filters, LDAP, XPath, GraphQL). Findings cite the call site, the unparameterised construction, CWE-89 (SQL Injection), and OWASP Top 10 A05:2025 (Injection).

**Output, request and access surfaces.** Where the repository serves requests, check three more classes: untrusted data written into HTML, script or URLs without context-aware encoding (CWE-79 Cross-site Scripting); a server-side request whose address the user can influence, with no allowlist and no block on internal and metadata addresses (CWE-918 Server-Side Request Forgery); and an endpoint or query that acts on an object without checking that this caller may (CWE-862 Missing Authorization, CWE-863 Incorrect Authorization, which include access to another user's record by its id). The last two map to OWASP Top 10 A01:2025 (Broken Access Control).

**Logic that opens a hole.** Read the authentication, authorization and money- or state-changing paths for the errors `rules/logic-vigilance.md` §1 lists: a check that runs after the action it should gate, a race between a check and its use, an inverted or missing condition, a retry that repeats a completed write, a default that grants access when a lookup returns nothing. A pattern scanner does not find these, so this check runs even when an installed scanner took the scan; each is rated by what an attacker gains.

### Phase 3 — Deserialization + Path-Traversal + RCE Audit

**Deserialization safety.** Find every call that rebuilds live objects from bytes or text and can run code or pick the type while doing so. Examples: `pickle.load(...)`, `pickle.loads(...)`, `marshal.loads(...)`, `dill.loads(...)`, `cloudpickle.loads(...)` and `yaml.load(...)` without `Loader=yaml.SafeLoader` in Python, `ObjectInputStream.readObject()` in Java, `BinaryFormatter` in .NET, `unserialize(...)` in PHP, `Marshal.load(...)` in Ruby, `node-serialize` in Node.js. Any whose input is not provably trusted (immediate-prior-write by the same process; integrity-protected via signature) is **HIGH** (CWE-502 Deserialization of Untrusted Data; OWASP Top 10 A08:2025 Software or Data Integrity Failures). Recommend a data-only format (such as JSON) read by a safe parser (for example `json.loads`, or `yaml.safe_load` for YAML) and checked against a schema, or a signature check before the bytes are read.

**Path-traversal surfaces.** Walk every external-input file-path operation — open, join, copy, extract, delete, serve. Verify that the path is resolved to its real location, links included, and then checked to sit inside an authorized root (for example `Path.resolve()` with `is_relative_to(root)` in Python, `path.resolve()` with a separator-aware prefix check in Node.js, `toRealPath()` with `startsWith(root)` in Java). Archive extraction gets the same check for every entry. Findings cite CWE-22 (Path Traversal) and OWASP ASVS V5 (File Handling).

**RCE and related surfaces beyond deserialization.** Find every template the user can supply or alter (template injection, CWE-1336), every HTML template engine that runs with escaping off (for example `jinja2.Environment(autoescape=False)`; this one is cross-site scripting, CWE-79), every regular expression built from user input or prone to catastrophic backtracking on an engine without a time limit, and every module, class or plugin loaded by a name the user controls (for example `importlib.import_module(user_input)`). Classify by weakness (CWE-94 Code Injection; CWE-1333 inefficient regular expression, a denial of service rather than code execution).

### Phase 4 — Dependency-CVE + Static-Analysis Sweep

**Known-vulnerability sweep, once per ecosystem.** Run the audit tool chosen in Phase 0 against the resolved lockfile, or against the manifest when no lockfile exists. Examples: `npm audit --json`, `pip-audit --strict --desc` (with `--requirement requirements.txt` when there is no resolved environment), `safety`, `cargo audit`, `govulncheck`, `bundle-audit`, `dotnet list package --vulnerable --include-transitive` (`dotnet package list` from .NET 10), `composer audit`; `osv-scanner` reads the lockfiles of many ecosystems and serves as the cross-check or as the fallback where an ecosystem has no tool of its own. When the host has Snyk configured, cross-check with `snyk test --severity-threshold=medium`. Per finding, record the CVE ID, affected package + version, fixed version, CVSS score with its version (v4.0 or v3.1), any known exploitation (CISA's Known Exploited Vulnerabilities catalog, EPSS), vulnerability class (RCE / DoS / Info-Disclosure / Auth-Bypass), and upgrade-path complexity (drop-in patch / minor bump / major bump with breaking changes). Severity floor: **HIGH** for CVSS ≥ 7.0 OR public exploit availability; **MEDIUM** for CVSS 4.0–6.9; **LOW** for CVSS < 4.0 OR user-adopted accepted-risk per `rules/authority-inquiry.md`.

**Static-analysis disposition.** When the host's CI runs a static security analyzer (for example CodeQL, Semgrep or the ecosystem's own), fetch the most recent run's report (a SARIF file where the tool writes one) and triage each finding against the categories above — record the disposition (true-positive scheduled for remediation / false-positive with evidence / accepted-risk with user approval). When none is configured, emit a **MEDIUM** finding recommending one that supports the host's languages: the gap hides weaknesses but is not itself one an attacker can use.

**Advisory disposition delegates to `skills/vuln-triage`.** Each dependency-CVE and static-analysis true-positive finding routes through the vuln-triage skill's seven-field disposition (severity band + affected-surface map + reachability verdict + remediation route from the closed set `{patch, upgrade, mitigate, accept}`); the command records the routed band per finding and does not re-publish CVSS or re-solve the dependency graph. The `accept` route is a security approval — when the host has not adopted an accepted-risk threshold, it blocks on inquiry per the skill's contract.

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

The audit-chain phase skeleton lives at `skills/ecosystem-audit/SKILL.md` §Audit-Fortress Phase Skeleton; this command's row in the parameter table (`tools-probed:` secrets sweep · injection-surface walk · deserialization / path-traversal / RCE detectors · the host's static analyzer · CVE feeds per ecosystem · `borderline-classes:` false-positive vs. accepted-risk triage · `focus-semantics:` `--focus` restricts to a single category (secrets / injection / deserialization / path-traversal / dependencies / codeql / permissions) · `pipeline-tail-handoff:` findings go to `/architecture-review` and to remediation) specifies its deltas.

---

## Output

- The findings artifact at the consuming suite's `_inputs/security-audit-findings.md` (per-category findings with severity / CWE / OWASP mapping / evidence pointer / recommended remediation + coverage attestation + validation-gate attestation).
- The updated Handoff Manifest at the consuming suite's `_inputs/handoff-manifest.yml` with the findings-artifact path + per-severity counts + OWASP ASVS coverage attestation + CWE Top 25 coverage attestation + Phase 5 gate attestation.
- An optional input-inventory working file at the consuming suite's `_inputs/security-audit-input-inventory.md` (Phase 0 read inventory).

---

## Recommended Next Step

Invoke `/architecture-review` to advance the audit chain; `/architecture-review` is the successor in the nine-command audit chain.

## Bindings

- **Drives →** `commands/architecture-review.md` (audit-chain next-step). The `agents/security-scanner.md` dispatch (Phases 1–3 invoke its read-only coarse-scan first-pass, unless an installed scanner took the scan). The `skills/secret-rotation` routing (each live-credential finding routes its remediation there) and the `skills/vuln-triage` routing (each CVE / static-analysis finding routes its disposition there). Security audit-chain triage at every host repository's hardening campaign (the findings artifact is the input to remediation prioritization). The user's remediation patches (each finding's `recommended remediation` field drives the patch's scope). The Handoff Manifest's per-severity attestation that downstream users consume during `/release check`.
- **Driven by ←** `commands/code-audit.md` (audit-chain upstream).
- **Satisfies →** The audit-chain command catalog's security slot. The `commands/README.md` command catalog's Audit/review-passes row for `/security-audit` (the registry entry that confirms this command's place in the slash-command catalog). The seven-expertise-axes Security axis at `rules/cognitive-identity.md` §1 (this command operationalizes the Security axis as a binding audit property).
- **Established by ↑** OWASP Application Security Verification Standard (ASVS) 5.0.0 — the verification catalog. OWASP Top 10:2025 — the web-application risk catalog. CWE Top 25 (2026) Most Dangerous Software Weaknesses — the weakness-class catalog. `rules/cognitive-identity.md` §1 seven expertise axes.
- **Gated by ←** The host repository's git working-tree presence at an adopted HEAD commit. User authorization to audit the system-under-test (no audits against unauthorized systems). The harness's Agent + structured inquiry + Bash + Read + Write tool surface. At least one secret scanner, one static analyzer and one advisory scanner that support the host's languages; each one missing is recorded as not run.
- **Cross-bound with ↔** `commands/supply-chain-audit.md` (sibling audit-chain command — supply-chain provenance audit shares the dependency-CVE surface this command audits). `commands/threat-model-audit.md` (sibling audit-chain command — threat-model audit provides the attack-tree context this command's findings prioritize against). `commands/dependency-audit.md` (sibling audit-chain command — dependency-licensing + version-pinning audit overlaps with this command's Phase 4 dependency-CVE sweep). `rules/cognitive-identity.md` (the Security axis of the seven expertise axes drives the audit posture). `rules/authority-inquiry.md` (every authority-bearing audit decision routes through the channel). `rules/interactive-questions-detail.md` (every severity approval cites a concrete-driver class). `rules/pre-emission-gate.md` (Phase 5 fifteen-bar validation). `rules/logic-vigilance.md` (the logic errors that open a hole). `rules/production-ready-prs-surfaces.md` §2 (supply-chain posture preservation is the upstream policy this command's Phase 1 permission-scope analysis enforces). `skills/ecosystem-audit/SKILL.md` (audit-chain phase skeleton home — Decision Tree section cites the shared template). `agents/security-scanner.md` (owns the read-only five-class coarse-scan first-pass Phases 1–3 dispatch; the command deepens its findings into the OWASP/CWE-attested artifact). `skills/secret-rotation/SKILL.md` (owns the revoke-before-re-issue rotation each Phase 1 live-credential finding routes its remediation to). `skills/vuln-triage/SKILL.md` (owns the seven-field CVE / advisory disposition each Phase 4 dependency-CVE and static-analysis finding routes through).
