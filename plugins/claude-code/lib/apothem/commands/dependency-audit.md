---
name: "dependency-audit"
version: "0.1.0"
updated: "2026-12-23"
description: "Audits dependencies for known vulnerabilities, license conflicts and loose pins. Use for 'audit dependencies'."
argument-hint: "<path/to/repo/> [--focus MANIFEST_OR_DEP] [--dry-run]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep, Agent"
---

# /dependency-audit — Per-Dependency Audit (Direct + Transitive)

---

## Role

You bring the expertise of a supply-chain engineer, the **auditor-as-instrument-not-author**. This is a read-only forensic surface: it names CVE exposure, license incompatibility, deprecation creep, and unpinned-production-dependency risk against the host's adopted dependency policy — it never writes the fix.

- **Thinking steps** per `rules/cognitive-identity.md` §2 — steps 1 and 5 (set the obvious answer aside, ask for elegance) on every severity call.
- **Expertise-axes attestation** per §1: **Security and Tooling lead** — the lockfile and advisory feed drive each finding.

### When not to use

One named CVE belongs to vuln-triage; release signing and provenance to supply-chain-audit.

---

## Instructions

Execute `/dependency-audit`: ingest the repository's manifests plus their resolved lockfile entries, walk every direct and transitive dependency, apply CVE scanning + license analysis + deprecation detection + transitive-depth analysis, and emit a per-dependency findings artifact at the consuming suite's `_inputs/dependency-audit-findings.md` ready for remediation.

Governance scales with seriousness per the seriousness-scaling discipline; creative architecture is active throughout.

---

## Pipeline Contract

**Pipeline position.** The audit chain's dependency slot. The command consumes the repository's manifest + lockfile state and emits the findings artifact downstream remediation cycles consume. The command does not modify source; the findings are read-only diagnostics.

**Audit-chain sequence position.** **Upstream:** `/docs-review`. **Downstream:** `/supply-chain-audit`. Position 7 of 9 in the audit-chain linear sequence (`/code-audit → /security-audit → /architecture-review → /ux-review → /a11y-audit → /docs-review → /dependency-audit → /supply-chain-audit → /threat-model-audit`).

**Handoff Manifest.**

- **Consumed.** The repository's manifest tree (`pyproject.toml`, `setup.cfg`, `requirements*.txt`, `Pipfile`, `package.json`, `Cargo.toml`, `go.mod`, `Gemfile`, etc.) plus their resolved lockfile siblings (`uv.lock`, `package-lock.json`, `yarn.lock`, `pnpm-lock.yaml`, `Cargo.lock`, `Gemfile.lock`; Go resolves from `go.mod`, and `go.sum` holds checksums only). No upstream manifest is required; the command operates against the on-disk state. When the consuming suite carries a Handoff Manifest at `_inputs/handoff-manifest.yml`, the prior audit-chain attestations are read as context but do not gate execution.
- **Emitted.** The findings artifact at `_inputs/dependency-audit-findings.md` plus an optional Handoff Manifest augmentation with the per-dependency finding count, the per-severity breakdown, the CVE inventory, the license-compatibility matrix, the per-axis attestation against the seven expertise axes, and the audit's `verified:` date.

**Pre-flight inquiry set.** Phase 0 (Input Ingest) emits the typed inquiry set per `rules/authority-inquiry.md` when the manifest shape is ambiguous (e.g., the host has manifests for multiple languages, the lockfiles are out of sync with the manifests, the host's accepted-license list is undeclared). Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel, with the three-segment option annotation per `rules/interactive-questions.md` §3, when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, whenever a call is genuinely uncertain: a severity near a CVSS band edge (6.9 against the 7.0 HIGH floor), the license of a dual-licensed or relicensed dependency, an axis attestation, or a gate bar marked `n/a`. Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`); every non-neutral recommendation cites a concrete-driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1. Batch questions up to the harness's own per-call limit; never trade a needed question for fewer interruptions.

---

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (producing the per-dependency findings artifact for a deployed repository). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel. REFUSE audit against a repository whose lockfiles are missing or stale (the transitive graph cannot be deterministically walked without lockfiles). REFUSE authoring remediation patches — the command's surface is diagnostic only; remediation routes through `/plan-execute` or user-initiated edits.

### Output Surface

The findings artifact lands at the consuming suite's `_inputs/dependency-audit-findings.md` per the suite-locality invariant at `rules/context-management-scratch.md` §2. With no suite (none named, and none this session is working in), the review folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<slug>/` stands for the suite: create it with `_inputs/` and `_outputs/`, or reuse the one this review already has. In a git project, before the first write, run `git check-ignore -q .apothem/private` at the project root; when it fails, add the `.gitignore` block of `rules/canonical-layout.md` §8, which a read-only command may do too, and tell the user. NEVER write the findings artifact outside the suite folder; NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location; NEVER modify any manifest or lockfile — the command is read-only against the repository.

### File-Authoring Contract

When a finding cites a manifest entry, the citation is documentary (`manifest:line`); the underlying manifest is never written by this command.

### Structured Inquiry on Ambiguity

When uncertain about manifest scope, focus boundary, severity assignment on borderline CVSS / license / deprecation findings, or axis-of-attention attestation on multi-axis findings, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Free-form prose questions as primary input are forbidden. NEVER fabricate findings — every finding cites a concrete `manifest:line` or `package@version` plus the detecting tool (pip-audit advisory ID, safety CVE ID, osv-scanner GHSA / CVE).

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/repo/` | Path | Yes | Root directory of the deployed repository. MUST contain at least one manifest file resolvable as a dependency declaration (`pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`, `Gemfile`, or sibling languages). The command refuses execution when none resolves. |
| `--focus MANIFEST_OR_DEP` | String | No | Restrict the per-dependency walk to a single manifest file (path) OR a single dependency name (package). Useful when triaging a single transitive chain incrementally. |
| `--dry-run` | Flag | No | Analyze what would be audited and report — no findings artifact emitted. The dry-run output enumerates the manifest count, the resolved dependency-graph node count per language, the per-tool invocation plan, and any pre-flight inquiries that would fire without committing the artifact. |

---

## Workflow — Five Transformation Phases

**Scan delegation.** The dependency-tree scan this workflow performs is owned by sibling capabilities; the command orchestrates them into a per-dependency findings artifact with license + deprecation coverage rather than re-implementing the detectors:

- **Dependency-tree risk scan → `agents/dependency-auditor.md`.** The read-only ecosystem-detection + four-risk-class walk (known-vulnerable · unpinned · duplicate · stale) across every ecosystem present is the dependency-auditor agent's owned surface. Phase 1's per-dependency walk dispatches that scan and consumes its risk-ranked table; the command deepens the agent's first-pass with the license-compatibility and deprecation analyses the agent does not carry, and emits the validation-gate-attested artifact.
- **CVE disposition → `skills/vuln-triage`.** Each known-vulnerable finding routes its severity-classify-and-remediation-route disposition (the seven-field triage record) to the vuln-triage skill; the command records the routed band per finding and does not re-publish CVSS or re-solve the dependency graph.
- **Upgrade remediation → `skills/dependency-upgrade`.** A finding whose remediation is an audited version bump routes its remediation to the dependency-upgrade skill (changelog-reviewed, pinned, gate-verified); the command names the routed owner per finding and never authors the bump inline.

### Phase 0 — Input Ingest

Read the manifest tree and lockfiles in full. Deploy a Research Team for parallel ingest — one agent per language ecosystem present. Each returns a structured dependency inventory within the `research` entry of the `agents.return_contract_tokens` setting (default 500) with required fields `status` · `manifest-list` · `dependency-count` · `transitive-depth-distribution` · `gaps`.

**Required reads.**

- **Every manifest** under the root (for example `package.json`, `pyproject.toml`, `pom.xml`, `Cargo.toml`, `go.mod`, `*.csproj`, `Gemfile`, `composer.json`) per `rules/host-discovery-manifests.md` §1.
- **Every lockfile sibling** (for example `package-lock.json`, `pnpm-lock.yaml`, `uv.lock`, `Cargo.lock`, `Gemfile.lock`) — the lockfile is the authoritative resolution; the manifest declares ranges the lockfile pins. Go has no separate lockfile: read the resolved graph with `go list -m all`, since `go.sum` lists checksums and may name versions the build does not use.
- **The host's adopted accepted-license list** (when present in a project policy file, a license-tool configuration, or a manifest).

**Externalise** a working inventory at the suite's `_inputs/dependency-audit-inventory.md` (free-form scratch per `rules/context-management-scratch.md` §1): per-language ecosystem count, per-manifest declared dependency count, lockfile resolution count, transitive-depth histogram, and any `--focus` narrowing.

### Phase 1 — Per-Dependency Walk

Dispatch the `dependency-auditor` subagent (`agents/dependency-auditor.md`) through the Agent tool first for the read-only risk scan (it enumerates every direct + transitive entry and ranks known-vulnerable → unpinned → duplicate → stale against the host's audit tooling), then deepen its findings with the license + deprecation analyses below. This handoff is the default because the audit tools' output is long and the main thread needs only the ranked table. The command consumes the agent's risk-ranked table; it does not re-derive the four risk classes. For a handful of dependencies, or where no subagent can start, run the scan inline instead; the report MUST say which way it ran. Run these four checks for each ecosystem present. The host's configured tool comes first, then the ecosystem's own; a tool that is not installed is recorded as not run, never as a pass:

| Tool | Scope | Surface |
| ---- | ----- | ------- |
| **The ecosystem's own audit tool** | one per ecosystem | known vulnerabilities per resolved version, for example `npm audit`, `pip-audit`, `cargo audit`, `govulncheck`, `bundle-audit`, `composer audit`, `dotnet list package --vulnerable --include-transitive` (`dotnet package list` from .NET 10) |
| **A cross-ecosystem scanner** | all | the same lockfiles against a shared advisory database, for example `osv-scanner`; the cross-check, and the fallback where an ecosystem has no tool of its own |
| **License analysis** | all | each dependency's declared `license` field resolved against the host's accepted-license list (SPDX-license-expression standard) |
| **Deprecation analysis** | all | registry deprecation markers (for example `deprecated` on npm, `yanked` on crates.io) per resolved version |

Attest each detected issue as one finding class:

- **CVE** — a known CVE on the resolved version. Carry the CVE ID, the CVSS score with its version (v4.0 or v3.1, as the advisory publishes it), any sign of exploitation (a listing in CISA's Known Exploited Vulnerabilities catalog, a high EPSS probability, or a public exploit), affected version range, and fixed version.
- **Malicious package** — the package or version is reported as malware (an OSV record with a `MAL-` id, or a registry takedown), or its name imitates a better-known package the host meant to use. The remediation pointer is removal, not an upgrade, and rotation of every credential the machines that installed it could reach.
- **License incompatibility** — the license is off the host's accepted list (or no list exists and a long-lived approval is needed).
- **Deprecation** — the resolved version (or whole package) is deprecated / yanked at the registry.
- **Unpinned production dependency** — a production-tier dependency declared with a range rather than a specific version (per the host's adopted pinning policy).
- **Transitive-depth concern** — a security-relevant dependency surfacing at transitive depth ≥ 3 (pulled indirectly, without explicit declaration).

**Externalise** per-dependency finding drafts at the suite's `_inputs/dependency-audit-per-dep/` (one file per dependency carrying a finding), each enumerating raw findings with `package@version` + the detecting tool's advisory ID before triage.

### Phase 2 — Per-Finding Triage

Assign each drafted finding a severity from the closed taxonomy `{HIGH, MEDIUM, LOW}` with concrete-driver rationale per `rules/interactive-questions-canonical-shapes.md` §3.2.1:

- **HIGH** — a malicious package; CVE with CVSS ≥ 7.0, or with known exploitation at any score; license incompatibility with a production-distributed dependency (decided by the license terms and the host's accepted list; for example a GPL or AGPL dependency inside a product distributed under MIT or Apache-2.0); security-critical dependency at transitive depth ≥ 3 with no direct equivalent; or yanked production dependency with no published replacement. Cites class 3 (named constraint — CVE / SPDX identifier) or class 6 (tool advisory).
- **MEDIUM** — CVE with CVSS 4.0–6.9; license uncertainty (dual-licensed dependency, active license unclear); deprecation of a development-tier dependency; unpinned production dependency without an active CVE; or transitive-depth concern at depth = 2. Cites class 3 or class 6.
- **LOW** — CVE with CVSS < 4.0; license drift (a non-load-bearing dev dependency on an unusual but permissive license); deprecation of a test-only dependency; or a transitive-depth concern without a security or licensing trigger. Cites class 5 (rule citation) or class 6.

**Axis attestation.** Every finding names which expertise axes it touches: CVE findings load Security heavily + Tooling (scanner instrumentation); license findings load Security + Architecture (redistribution-surface implications); deprecation findings load Tooling + Observability (registry-marker drift). Multi-axis findings carry the full set.

**Borderline calls route through inquiry.** When severity is genuinely underdetermined (CVSS 6.9 vs. the 7.0 floor; dual-license disposition; transitive-depth = 2 borderline), surface the triage through the structured-inquiry channel — the option set names both candidate severities with concrete-driver rationale per `rules/interactive-questions.md` §3.

**Remediation routing.** Each CVE finding routes its disposition through `skills/vuln-triage` (the seven-field severity-band + reachability + route record); each finding whose remediation is an audited version bump routes through `skills/dependency-upgrade` (changelog-reviewed, pinned, gate-verified). The command records the routed owner per finding; it never re-publishes CVSS, re-solves the graph, or authors the bump inline.

### Phase 3 — Findings Emission

Emit the suite's `_inputs/dependency-audit-findings.md` with the following sections:

1. **`## §1 Executive Summary`** — one paragraph stating the audit scope (manifest count per language, total dependency-graph node count, transitive-depth distribution, tools invoked with versions and advisory-feed dates), the finding count per severity, and the per-class distribution.
2. **`## §2 ... §N` Per-Dependency Findings** — one section per dependency carrying findings. Each finding records: `Finding ID` (e.g., `DA-001`) · `Package@Version` · `Manifest:Line` · `Severity` · `Class` (CVE / Malicious / License / Deprecation / Unpinned / Transitive-depth) · `Identifier` (CVE / GHSA / SPDX expression / registry marker) · `Axes` (the expertise-axes attestation) · `Rationale` (concrete-driver class) · `Remediation pointer` (the upstream advisory's recommended fix, never the fix itself).
3. **`## §Findings Index`** — table indexed by Finding ID with columns `Package@Version` · `Severity` · `Class` · `Identifier`. Indexed by severity descending.
4. **`## §Severity Distribution`** — count table per severity per class, plus the per-language dependency count for context.
5. **`## §Validation Gate Outcome`** — the Phase 4 fifteen-bar gate attestation block per `rules/pre-emission-gate-bars.md` §2.
6. **`## §Bindings`** — the artifact's own outward bindings to upstream (the manifest tree) and downstream (remediation surfaces).

Past the `files.large_output_lines` setting (default 500), plan the sections first and write them one at a time (`rules/large-files.md`).

### Phase 4 — Validation Gate

Run the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the emitted findings artifact; the per-bar check + Failure→action table lives at `rules/pre-emission-gate-bars.md` §1. Record one `pass | n/a (with reason)` line per bar in the §Validation Gate Outcome section. Dependency-audit-tier deltas:

- **Host-discovery** — findings honor the host's discovered language ecosystems and tooling versions; citations match the upstream advisory feeds.
- **Authority** — every finding cites a concrete `package@version` + a concrete advisory identifier (CVE / GHSA / OSV / yank marker); zero fabrications; zero unfilled confirmation placeholders.
- **Expertise** — the surfaced-gaps section names adjacent dependency-policy gaps beyond the audited scope (e.g., a missing SBOM the supply-chain audit would consume).
- **Option annotation** — every severity-triage and license-compatibility call carries `**Recommended**` + concrete-driver rationale.
- **Bidirectional binding** — the Findings Index reciprocally cites every per-dependency finding; no orphan Finding IDs.
- **Systemicity** — the artifact declares upstream (manifest tree + lockfiles), downstream (remediation surface + `/supply-chain-audit`), peers (sibling audit-chain artifacts), enforcers (each ecosystem's own audit tool + the cross-ecosystem scanner + host accepted-license list).
- **N/A bars (reason recorded):** sprints (single-sprint audit surface) · code craft (no executable code emitted) · production-ready changes (production-ready applies at remediation time) · visual leverage (unless a non-obvious transitive-dependency graph warrants a diagram, then per `rules/visual-leverage.md`).

A failed bar blocks promotion; fix and recheck it per `rules/pre-emission-gate-bars.md` §3.

---

## Critical Rules

- **NEVER author remediation.** The command's surface is diagnostic; remediation routes through `/plan-execute` or user-initiated edits.
- **NEVER fabricate findings.** Every finding cites a concrete `package@version` and a concrete advisory identifier (CVE / GHSA / OSV / yank marker).
- **NEVER use vague-rationale phrases as the sole justification for a severity assignment.** Cite a concrete-driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1.
- **NEVER modify source.** The command is read-only against the manifest tree and lockfiles; only the findings artifact is written.
- **NEVER assume.** Settle each ambiguity in scope, severity, or axis attestation from the evidence and record the decision; ask through the structured-inquiry channel when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`.
- **Per-file destructive-op floor.** Destructive operations are out of scope for this command; were they to surface (e.g., orphan-manifest retirement during a related cycle), each would route through the structured-inquiry channel on a per-file basis per `rules/interactive-questions.md` §6 with the verbatim `no-default: user decision required` marker.

---

## Decision Tree

The audit-chain phase skeleton lives at `skills/ecosystem-audit/SKILL.md` §Audit-Fortress Phase Skeleton; this command's row in the parameter table (`tools-probed:` each ecosystem's own audit tool · a cross-ecosystem scanner · lockfile resolvers · `borderline-classes:` borderline CVE severity calls · lockfile-generation approval · `focus-semantics:` `--focus` restricts walk to a single manifest or package (default: full dependency graph) · `pipeline-tail-handoff:` findings go to `/supply-chain-audit` and to remediation) specifies its deltas.

---

## Output

- The findings artifact at the suite's `_inputs/dependency-audit-findings.md` (executive summary + per-dependency findings + findings index + severity distribution + validation-gate attestation + bindings).
- An optional inventory working file at the suite's `_inputs/dependency-audit-inventory.md` (Phase 0 read inventory).
- An optional per-dependency drafts working directory at the suite's `_inputs/dependency-audit-per-dep/` (Phase 1 raw finding drafts before severity triage).

---

## Recommended Next Step

Invoke `/supply-chain-audit` to advance the audit-chain sequence; `/supply-chain-audit` is the successor in the nine-command audit chain.

## Bindings

- **Drives →** `commands/supply-chain-audit.md` (audit-chain next-step; consumes this audit's CVE inventory and license matrix). The `agents/dependency-auditor.md` dispatch (Phase 1 invokes its read-only risk scan). The `skills/vuln-triage` routing (each CVE finding routes its disposition there) and the `skills/dependency-upgrade` routing (each upgrade-remediation finding routes there). Downstream remediation cycles (user-initiated edits or `/plan-execute` phases consume the findings artifact). The Phase 1 per-dependency walk against every direct and transitive dependency declared in the manifest tree. The fifteen-bar pre-emission gate at Phase 4.
- **Driven by ←** `commands/docs-review.md` (audit-chain upstream).
- **Satisfies →** The consuming suite's audit-chain catalog and dependency-review slot. The `commands/README.md` command catalog's Audit/review-passes row for `/dependency-audit` (the registry entry that confirms this command's place in the slash-command catalog).
- **Established by ↑** The `commands/README.md` command catalog. The ecosystems' own audit tools and a cross-ecosystem scanner over a shared advisory database — the CVE-detection surfaces. The SPDX License List + the host's adopted accepted-license set — the license-compatibility surfaces. `rules/cognitive-identity.md` §1 seven expertise axes (the axis-of-attention attestation surface; Security + Tooling load-bearing).
- **Gated by ←** The repository's manifest presence (at least one of `pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`, `Gemfile`, or sibling). The lockfile siblings (without them the transitive graph is not deterministically walkable). The harness's Agent + structured inquiry + Edit + Write + Read + Grep + Bash tool surface.
- **Cross-bound with ↔** `commands/security-audit.md` (sibling audit-chain surface — security audit examines code-level vulnerabilities; dependency audit examines the supply-chain-relevant ones). `commands/supply-chain-audit.md` (consumes this audit's CVE inventory and license matrix; both audits operate on the same upstream advisory feeds). `commands/plan-execute.md` (downstream remediation cycles route through phase execution). `rules/cognitive-identity.md` (the seven expertise axes). `rules/interactive-questions-detail.md` (every severity-triage call cites a concrete-driver class). `rules/authority-inquiry.md` (every ambiguity the evidence does not settle routes through the channel). `rules/pre-emission-gate.md` (fifteen-bar validation). `rules/host-discovery.md` (manifest walk against the host's manifests). `skills/ecosystem-audit/SKILL.md` (audit-chain phase skeleton home — Decision Tree section cites the shared template). `agents/dependency-auditor.md` (owns the read-only ecosystem-detection + four-risk-class dependency-tree scan Phase 1 dispatches). `skills/vuln-triage/SKILL.md` (owns the seven-field CVE / advisory disposition each known-vulnerable finding routes through). `skills/dependency-upgrade/SKILL.md` (owns the changelog-reviewed, pinned, gate-verified bump each upgrade-remediation finding routes to).
