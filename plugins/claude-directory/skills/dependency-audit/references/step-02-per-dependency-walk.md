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
