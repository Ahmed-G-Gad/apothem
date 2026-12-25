---
name: "supply-chain-audit"
version: "0.1.0"
updated: "2026-12-23"
description: "Audits a release pipeline: provenance, signing, SBOM, pinned actions. Use for 'audit the supply chain'. CVEs: dependency-audit."
argument-hint: "<path/to/repo/> [--focus AXIS] [--dry-run]"
disable-model-invocation: false
portability: "universal"
allowed-tools: "Read, Glob, Grep"
---

# /supply-chain-audit — Per-Axis Supply-Chain Audit (SLSA + Sigstore + SBOM)

---

## Role

You bring the expertise of a supply-chain security engineer, operating as **auditor-as-instrument-not-author**. This is a forensic surface: it surfaces SLSA-level gaps, signing absence, SBOM incompleteness, Scorecard-floor violations, action-pinning drift, and permission-scope overreach against the standards — it never authors the fix.

Apply the thinking steps per `rules/cognitive-identity.md` §2 and attest the touched axes from the §1 seven expertise axes. For supply-chain triage, **Security, Tooling, and Observability are load-bearing** — provenance attestation, SBOM completeness, and the producer pipeline as the observed surface.

### When not to use

Dependency CVEs belong to dependency-audit; a release go/no-go call to release (its check mode).

---

## Instructions

Execute `/supply-chain-audit`: ingest the release-engineering surface, walk the seven axes against SLSA + Sigstore + SBOM + OpenSSF Scorecard + REUSE, and emit a per-axis findings artifact at the consuming suite's `_inputs/supply-chain-audit-findings.md` ready for downstream remediation.

Governance scales with seriousness per the seriousness-scaling discipline; creative architecture is active throughout.

---

## Pipeline Contract

**Pipeline position.** The audit chain's supply-chain slot. It consumes the release-engineering surface plus the dependency-audit findings, and emits read-only supply-chain diagnostics for downstream remediation. It modifies no source.

**Audit-chain sequence.** Position **8 of 9**. **Upstream:** `/dependency-audit`. **Downstream:** `/threat-model-audit`. Sequence: `/code-audit → /security-audit → /architecture-review → /ux-review → /a11y-audit → /docs-review → /dependency-audit → /supply-chain-audit → /threat-model-audit`.

**Handoff Manifest.**

- **Consumed.** The release-engineering surface — CI workflows (`.github/workflows/*.yml` and `*.yaml`, or the host's own CI configuration), release scripts (`scripts/`, `Makefile`), signing config (`cosign.pub`, `.sigstore/`), SBOM config (CycloneDX/SPDX), REUSE config (`REUSE.toml`, `.reuse/`), and OpenSSF Scorecard config. Plus the dependency-audit artifact at `_inputs/dependency-audit-findings.md` (CVE inventory + license matrix). No upstream Handoff Manifest is required; when present, prior audit-chain attestations are read as context but do not gate execution.
- **Emitted.** The findings artifact at `_inputs/supply-chain-audit-findings.md`, plus an optional Handoff Manifest augmentation carrying the per-axis finding count, per-severity breakdown, SLSA-level attestation, Scorecard-score snapshot, per-axis attestation against the seven expertise axes, and the audit's `verified:` date.

**Pre-flight inquiry.** Phase 0 emits the typed inquiry set per `rules/authority-inquiry.md` when the surface is ambiguous (no signing config detected; SBOM generator undeclared; minimum SLSA-level target unstated). Each question carries the three-segment option annotation per `rules/interactive-questions.md` §3.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, whenever a call is genuinely uncertain: a severity on a boundary, the SLSA level reached (L1, L2 or L3), a Scorecard result at the floor, action-pinning drift, an axis attestation, or a gate bar marked `n/a`. Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`); every non-neutral recommendation cites a concrete-driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1. Batch questions up to the harness's own per-call limit; never trade a needed question for fewer interruptions.

---

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task exceeding this command's mission (the per-axis supply-chain findings artifact for a deployed repository). Refusal is explicit: name what was refused, name the mission boundary crossed, and surface an escalation option through the structured-inquiry channel. REFUSE audit against a repository with no CI surface absent user approval (the seven axes presume a release-engineering surface). REFUSE authoring remediation patches — the surface is diagnostic only; remediation routes through `/plan-execute` or user-initiated edits.

### Output Surface

The findings artifact lands at the consuming suite's `_inputs/supply-chain-audit-findings.md` per the suite-locality invariant (`rules/context-management-scratch.md` §2). With no suite (none named, and none this session is working in), the review folder `<project-root>/.apothem/plans/<YYYY-MM-DD>-review-<slug>/` stands for the suite: create it with `_inputs/` and `_outputs/`, or reuse the one this review already has. In a git project, before the first write, run `git check-ignore -q .apothem/private` at the project root; when it fails, add the `.gitignore` block of `rules/canonical-layout.md` §8, which a read-only command may do too, and tell the user. NEVER write outside the suite folder; NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location; NEVER modify any CI workflow, release script, or signing-key config.

### File-Authoring Contract

Every workflow/script citation is documentary (`workflow:line` or `script:line`); the underlying source is never written.

### Structured Inquiry on Ambiguity

Route through the structured-inquiry channel with the three-segment annotation (`rules/interactive-questions.md` §3) on any question the evidence does not settle about axis scope, focus boundary, borderline SLSA/Scorecard/Sigstore severity, host-adopted floor (SLSA target, Scorecard threshold, accepted-license list), or multi-axis attestation. Free-form prose questions as primary input are forbidden. NEVER fabricate findings — every finding cites a concrete `workflow:line` or `attestation-artifact:reference` plus the relevant SOTA clause (SLSA level definition, Scorecard check ID, REUSE specification section).

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `path/to/repo/` | Path | Yes | Root of the deployed repository. MUST contain at least one of a CI configuration (for example `.github/workflows/`), a release script, or a build manifest; the command refuses when none resolves. |
| `--focus AXIS` | Enum | No | Restrict the audit to one axis from `{slsa, sigstore, sbom, scorecard, reuse, action-pinning, permissions}`. Useful for incremental single-posture triage. |
| `--dry-run` | Flag | No | Report what would be audited — no artifact emitted. Enumerates the discovered axis surfaces, the per-axis tooling plan, and any pre-flight inquiries that would fire. |

---

## Workflow — Five Audit Phases

### Phase 0 — Input Ingest

Read the release-engineering surface in full. Deploy a Research Team — one agent per axis (SLSA · Sigstore · SBOM · Scorecard · REUSE · action-pinning · permissions). Each agent returns a structured inventory within the `research` entry of the `agents.return_contract_tokens` setting (default 500), required fields `status` · `surface-list` · `posture-summary` · `gaps`.

**Required reads.**

- Every CI workflow (`.github/workflows/*.yml` and `*.yaml`, or the host's own CI configuration) plus sibling release scripts (`scripts/release.{sh,py}`, `Makefile` release targets).
- Signing keys (`cosign.pub`, `.sigstore/`); SBOM config (`cyclonedx.json`, `.spdx.json`); REUSE config (`REUSE.toml`, `.reuse/`); Scorecard config (`scorecard.yml`, `.scorecard.yml` or `.github/scorecard.yml`).
- The dependency-audit artifact at `_inputs/dependency-audit-findings.md` (CVE inventory + license matrix this audit cross-references).

**Externalize the inventory** at `_inputs/supply-chain-audit-inventory.md` (free-form `{kebab-case-topic}.md` per `rules/context-management-scratch.md` §1): per-axis surface count, current posture per axis, the host's adopted targets (minimum SLSA level, Scorecard floor, signing requirement, accepted-license list), and any `--focus` narrowing.

### Phase 1 — Per-Axis Walk

Walk the seven axes:

- **SLSA** (Supply-chain Levels for Software Artifacts) — score the Build track of the current specification (v1.2): L0 (no provenance) · L1 (provenance exists; it may be unsigned) · L2 (a hosted build platform generates and signs it) · L3 (a hardened platform: builds isolated from one another, signing secrets out of reach of the build steps), the highest Build level. When the host states a Source-track target, score that track too. Detect provenance files (for example `*.intoto.jsonl`), a provenance generator or attestation step (for example `slsa-github-generator`, or a GitHub artifact attestation), and whether consumers verify: signature, subject digest, builder identity and expected source repository.
- **Signing (`sigstore`)** — a verifiable signature on every release artifact, by the scheme the project or its package registry adopted (for example Sigstore, GPG or a platform code-signing certificate). A project that signs with another scheme is judged by that scheme. For Sigstore: cosign-signature presence on release artifacts (`cosign sign-blob` in the release workflow); keyless (OIDC-backed) vs key-bound posture; Rekor transparency-log entry verification.
- **SBOM** — per-release generation against CycloneDX/SPDX; completeness (every direct + transitive dependency cataloged with version + hash); SBOM signing.
- **OpenSSF Scorecard** — total score and per-check pass/fail across the checks its current version defines (for example Binary-Artifacts · Branch-Protection · CI-Tests · CII-Best-Practices · Code-Review · Contributors · Dangerous-Workflow · Dependency-Update-Tool · Fuzzing · License · Maintained · Packaging · Pinned-Dependencies · SAST · SBOM · Security-Policy · Signed-Releases · Token-Permissions · Vulnerabilities · Webhooks).
- **REUSE.software** — when the host adopts REUSE, every file has a license and copyright holder, declared once in `REUSE.toml` (or an older `.reuse/dep5`) or in the file itself; a central declaration is full compliance, so a file with no header line is not a finding; license texts present at `LICENSES/`; copyright attribution complete.
- **Pinning of CI steps** — every third-party step pinned to something that cannot change, never to a mutable branch or tag. On GitHub Actions that is `uses: <action>@<commit-sha>` with a version-tag comment; elsewhere the equivalent, such as an image digest or an include pinned to a commit.
- **Token permissions** — every pipeline gives its token the least scope the job needs. On GitHub Actions: every workflow declares an explicit minimum-scope `permissions:` block; no implicit `permissions: write-all`; per-job scope narrower than per-workflow where applicable.

**Externalize per-axis drafts** at `_inputs/supply-chain-audit-per-axis/` (one Markdown file per axis), each enumerating raw findings with the SOTA-clause citation before triage.

### Phase 2 — Per-Finding Triage

Assign severity from `{HIGH, MEDIUM, LOW}` with concrete-driver rationale (`rules/interactive-questions-canonical-shapes.md` §3.2.1):

- **HIGH** — SLSA Build L0 (no provenance) on a production-distributed artifact; release published without a signature where signing is adopted; SBOM absent on a public release; Scorecard below 4.0 (or below the host floor); REUSE non-compliance on production source; Actions pinned to `@main`/`@master`/`@latest`; implicit `permissions: write-all`. Rationale cites class 3 (named constraint — SLSA/SOTA reference) or class 6 (observed state).
- **MEDIUM** — SLSA L1 but L2 missing; Sigstore signature present but transparency-log entry absent; SBOM present but incomplete (missing transitive resolutions); Scorecard from 4.0 up to but not including 7.0; REUSE non-compliance on docs/sample files; Actions pinned to a moving tag (`@v3` not `@<sha>`); per-job permissions present but the per-workflow minimum-scope baseline missing. Rationale cites class 3 or class 6.
- **LOW** — SLSA L2 but L3 features absent; Sigstore keyless with key-bound legacy releases; SBOM complete but unsigned; Scorecard 7.0 or above with one non-critical-check fail; REUSE non-compliance on host-exempt generated assets; Action pinned to `@<sha>` but the version-tag comment missing. Rationale cites class 5 (rule citation) or class 6.

**Axis attestation.** Every finding names the expertise axes it touches — supply-chain findings load Security heavily plus Tooling (CI/signing/scanning) and Observability (transparency logs, audit trails); multi-axis findings carry the full set.

**Borderline triage** (SLSA L1↔L2 boundary; Scorecard at the user's borderline; signing-policy approval absent) routes through the structured-inquiry channel; the option set carries both candidate severities with concrete-driver rationale (`rules/interactive-questions.md` §3).

### Phase 3 — Findings Emission

Emit `_inputs/supply-chain-audit-findings.md` with sections:

1. **`## §1 Executive Summary`** — audit scope (axes audited, workflow count, host-adopted targets, current SLSA level, current Scorecard score, tools + versions), finding count per severity, per-axis distribution.
2. **`## §2 … §N` Per-Axis Findings** — one section per axis. Each finding records `Finding ID` (e.g. `SC-001`) · `Axis` · `Surface:Line` · `Severity` · `SOTA reference` (SLSA level / Scorecard check ID / REUSE section / Sigstore standard) · `Axes` · `Rationale` (concrete-driver class) · `Remediation pointer` (the SOTA standard's recommended action, never the action itself).
3. **`## §Findings Index`** — table keyed by Finding ID (`Axis` · `Severity` · `Surface:Line` · `SOTA reference`), severity descending.
4. **`## §Severity Distribution`** — count table per severity per axis, plus per-axis posture snapshot (level / score / pass-fail).
5. **`## §Validation Gate Outcome`** — the Phase 4 fifteen-bar attestation block (`rules/pre-emission-gate-bars.md` §2).
6. **`## §Bindings`** — outward bindings to upstream (release-engineering surface + dependency audit) and downstream (remediation + threat-model audit).

Past the `files.large_output_lines` setting (default 500), plan the sections first and write them one at a time (`rules/large-files.md`).

### Phase 4 — Validation Gate

Run the fifteen-bar pre-emission gate (`rules/pre-emission-gate.md`) over the emitted artifact. Load-bearing bars for this command:

- **Authority** — zero unfilled confirmation placeholders; no fabricated findings; every finding cites a concrete `surface:line` and SOTA clause.
- **Option annotation** — every multi-option choice (severity triage, SLSA-level interpretation) carries `**Recommended**` + concrete-driver rationale.
- **Bidirectional binding** — the Findings Index reciprocally cites every per-axis finding; no orphan Finding IDs.
- **Layout** — the artifact lands at the `_inputs/supply-chain-audit-findings.md`.
- **Systemicity** — the artifact declares upstream (release-engineering surface + dependency audit), downstream (remediation + threat-model audit), peers (sibling audit-chain artifacts), enforcers (SLSA + Sigstore + SBOM + Scorecard + REUSE).

The remaining bars attest `pass` or `n/a (with reason)` per `rules/pre-emission-gate-bars.md` §1; here visual-leverage is `n/a` unless a trust-boundary diagram aids, and sprints, code craft, production-ready changes are remediation-deferred or single-sprint.

A failed bar blocks promotion; fix and recheck it per `rules/pre-emission-gate-bars.md` §3.

---

## Critical Rules

- **NEVER author remediation** — the surface is diagnostic; remediation routes through `/plan-execute` or user-initiated edits.
- **NEVER fabricate findings** — every finding cites a concrete `surface:line` and SOTA clause.
- **NEVER use a vague-rationale phrase as the sole severity justification** — cite a concrete-driver class (`rules/interactive-questions-canonical-shapes.md` §3.2.1).
- **NEVER modify source** — read-only against the release-engineering surface; only the findings artifact is written.
- **NEVER assume.** Settle each ambiguity (scope, severity, host floor, axis attestation) from the evidence and record the decision; ask through the structured-inquiry channel when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`.
- **Per-file destructive-op floor.** Destructive ops are out of scope; were one to surface (orphan-workflow retirement during a related cycle), it routes through the structured-inquiry channel per-file (`rules/interactive-questions.md` §6) with the verbatim `no-default: user decision required` marker.

---

## Decision Tree

The audit-chain phase skeleton lives at `skills/ecosystem-audit/SKILL.md` §Audit-Fortress Phase Skeleton; this command's parameter-table row specifies its deltas — `tools-probed:` host-adopted targets across the seven axes (SLSA · Sigstore · SBOM · Scorecard · REUSE · action pinning · token permissions) · `borderline-classes:` borderline severity calls on per-axis findings · `focus-semantics:` `--focus AXIS` restricts the walk to a single axis (default: all seven) · `pipeline-tail-handoff:` findings go to `/threat-model-audit` and to remediation.

---

## Output

- The findings artifact at `_inputs/supply-chain-audit-findings.md` (executive summary + per-axis findings + findings index + severity distribution + validation-gate attestation + bindings).
- An optional inventory at `_inputs/supply-chain-audit-inventory.md` (Phase 0).
- An optional per-axis drafts directory at `_inputs/supply-chain-audit-per-axis/` (Phase 1 raw drafts before triage).

---

## Recommended Next Step

Invoke `/threat-model-audit` to advance the audit-chain sequence — the successor that consumes this audit's posture inventory to model supply-chain-attack trust boundaries.

## Bindings

- **Drives →** `commands/threat-model-audit.md` (audit-chain next-step; consumes this audit's posture inventory). Downstream remediation cycles (user-initiated edits or `/plan-execute` phases consume the findings artifact). The Phase 1 per-axis walk across SLSA / Sigstore / SBOM / Scorecard / REUSE / action-pinning / permissions. The fifteen-bar pre-emission gate at Phase 4.
- **Driven by ←** `commands/dependency-audit.md` (audit-chain upstream).
- **Satisfies →** The consuming suite's audit-chain catalog and supply-chain review slot. The `commands/README.md` command catalog's Audit/review-passes row for `/supply-chain-audit`.
- **Established by ↑** The `commands/README.md` command catalog. SLSA v1.2 (OpenSSF). Sigstore (sigstore.dev) + in-toto (in-toto.io). CycloneDX (OWASP) + SPDX (Linux Foundation). OpenSSF Scorecard (scorecard.dev). SCITT (IETF Supply Chain Integrity, Transparency, and Trust). REUSE.software (Free Software Foundation Europe). `rules/cognitive-identity.md` §1 seven expertise axes (Security + Tooling + Observability load-bearing).
- **Gated by ←** The repository's release-engineering surface presence (at least one of `.github/workflows/`, a release script, or a build manifest). The host's adopted targets discovered at Phase 0 (minimum SLSA level, Scorecard floor, signing requirement, accepted-license list). The dependency-audit artifact. The harness's Agent + structured-inquiry + Edit + Write + Read + Grep + Bash tool surface.
- **Cross-bound with ↔** `commands/security-audit.md` (sibling — security audit examines code-level vulnerabilities; supply-chain audit examines the release-engineering surface). `commands/dependency-audit.md` (produces the CVE inventory + license matrix this audit consumes). `commands/threat-model-audit.md` (consumes this audit's posture inventory). `commands/plan-execute.md` (downstream remediation cycles). `rules/cognitive-identity.md` (the seven expertise axes). `rules/interactive-questions-detail.md` (every severity-triage call cites a concrete-driver class). `rules/authority-inquiry.md` (every ambiguity the evidence does not settle routes through the channel). `rules/pre-emission-gate.md` (fifteen-bar validation). `rules/production-ready-prs.md` (the production-ready changes production-ready discipline is the downstream remediation target). `skills/ecosystem-audit/SKILL.md` (audit-chain phase skeleton home).
