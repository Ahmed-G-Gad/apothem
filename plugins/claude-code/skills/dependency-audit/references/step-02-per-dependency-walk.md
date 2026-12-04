<!-- SPDX-License-Identifier: MIT -->

### Phase 1 — Per-Dependency Walk

Dispatch the `dependency-auditor` subagent (`agents/dependency-auditor.md`) through the Agent tool first for the read-only risk scan (it enumerates every direct + transitive entry and ranks known-vulnerable → unpinned → duplicate → stale against the host's audit tooling), then deepen its findings with the license + deprecation analyses below. This dispatch is the default step and MUST run even on a small repository; the command MUST NOT do the scan inline because the tree looks small enough to read directly. The command consumes the agent's risk-ranked table; it does not re-derive the four risk classes. Only when the Agent tool or the `dependency-auditor` subagent is unavailable does the command run the scan inline, and the report MUST say so. Run five complementary tools across the present ecosystems:

| Tool | Scope | Surface |
| ---- | ----- | ------- |
| **pip-audit** | Python | PyPA Advisory Database + OSV CVEs per resolved version |
| **safety** | Python | sibling CVE feed; cross-referenced with pip-audit |
| **osv-scanner** | multi-language | Google OSV across Python / JS / Rust / Go / Ruby — the canonical cross-ecosystem CVE surface |
| **License analysis** | all | each dependency's declared `license` field resolved against the host's accepted-license list (SPDX-license-expression standard) |
| **Deprecation analysis** | all | registry deprecation markers (npm `deprecated`, crates.io `yanked`) per resolved version |

Attest each detected issue as one canonical finding class:

- **CVE** — a known CVE on the resolved version. Carry the CVE ID, CVSS score (CVSS v3.1 baseline), affected version range, and fixed version.
- **License incompatibility** — the license is off the host's accepted list (or no list exists and a long-lived ratification is needed).
- **Deprecation** — the resolved version (or whole package) is deprecated / yanked at the registry.
- **Unpinned production dependency** — a production-tier dependency declared with a range rather than a specific version (per the host's ratified pinning policy).
- **Transitive-depth concern** — a security-relevant dependency surfacing at transitive depth ≥ 3 (pulled indirectly, without explicit declaration).

**Externalise** per-dependency finding drafts at the suite's `_inputs/dependency-audit-per-dep/` (one file per dependency carrying a finding), each enumerating raw findings with `package@version` + the detecting tool's advisory ID before triage.
