# Expertise-Gap Log Template

The Expertise-Gap Log is the deliverable of Discipline D4 (Extensive Expertise) inside `src/apothem/commands/plan-spec.md`. Every transformation in the prose-to-spec run records which of the seven expertise axes applied, which were not applicable (with rationale), and which surfaced an expertise-envelope limit needing routing.

## Purpose

Realize the operational form of D4: every transformation explicitly attests its expertise posture. Inline `**[Expertise amendment — axis: X — rationale: ...]**` markers in the emitted spec point back to rows in this log. Under-applied axes raise the D4 ◇ Gate at `**P1**` severity and block emission until either the axis applies (with a recorded amendment) or the row records `not-applicable-with-rationale` or `expertise-envelope-limited` with a downstream routing target.

## The seven axes (canonical)

| Axis | Scope |
| ---- | ----- |
| Domain | Direct subject-matter expertise on what the prose is about (e.g., database internals, payment systems, ML training). |
| Adjacent-domain | Expertise on neighboring domains whose patterns, failure modes, or vocabularies inform the prose's domain by analogy. |
| Meta-engineering | How work in this field is built well: its design principles, structure, dependencies, checkability and reversibility (in software, for example, SOLID or clean architecture). |
| Operational | What happens once the result is in use: how it is delivered, watched, supported and repaired (for a running service: deployment, observability, incident response, runbooks). |
| Process | How the people who do this work organize it: their cadence, review, proposals, change control and lessons learned, in the project's own process. |
| Scholarly-technical-literature | The sources this field treats as authoritative: peer-reviewed papers, standards, statutes or case law, formal specifications, documented case studies. |
| Second-order-systems-thinking | Implications a step removed: what the prose's requirements imply for downstream artifacts the prose does not name. |

## Schema

| Column | Type | Required | Content |
| ------ | ---- | -------- | ------- |
| `axis` | enum | Yes | One of the seven canonical axes above. |
| `disposition` | enum | Yes | `applied` (axis amended the spec; one or more inline amendment markers point here) · `not-applicable-with-rationale` (axis is genuinely orthogonal to the prose's domain; rationale captures why) · `expertise-envelope-limited` (axis would apply but the Forge's expertise envelope is insufficient; routing target captures where the gap closes). |
| `attestation-locus` | string | Conditional | Section anchor in `_spec/spec.md` where the inline amendment marker lands; required when `disposition: applied`. Multiple loci are admissible — list them comma-separated when the axis amends more than one section. |
| `rationale` | string | Conditional | One-sentence justification; required when `disposition: not-applicable-with-rationale` or `expertise-envelope-limited`. For `expertise-envelope-limited`, the rationale also names the expertise-gap closure target (operator clarification, downstream specialist consultation, or deferred routing). |
| `routing-target` | string | Conditional | When `disposition: expertise-envelope-limited`, names the downstream surface that closes the gap — e.g., `<USER-CONFIRM:kind=...>` placeholder, expert-consultation deferral, downstream-command consumption. |

## Sample row

The rows show the shape for a software migration; a real log uses its own project's terms.

```markdown
| axis | disposition | attestation-locus | rationale | routing-target |
|------|-------------|-------------------|-----------|----------------|
| Domain | applied | §2.1 Sprint Goal, §3.4 SLOs | — | — |
| Adjacent-domain | applied | §3.5 Failure modes (analog: Postgres connection-pool exhaustion) | — | — |
| Meta-engineering | applied | §5.1 Reversibility paths (closed-set enumeration), §5.3 Composition root | — | — |
| Operational | applied | §3.4 SLO measurement window, §6.1 Runbook pointer | — | — |
| Process | applied | §7 Sprint cadence | — | — |
| Scholarly-technical-literature | not-applicable-with-rationale | — | The prose covers an internal migration with no peer-reviewed scholarship to cite; informal industry references already inline at §3.5 are sufficient. | — |
| Second-order-systems-thinking | applied | §5.2 Downstream consequences (table) | — | — |
```

## Gate semantics

The D4 ◇ Gate fires at G4 (Pre-emission). All seven axes appear in the log. Any axis with `disposition: applied` carries a non-empty `attestation-locus`; any with `not-applicable-with-rationale` or `expertise-envelope-limited` carries a non-empty `rationale`. A row with `applied` but missing `attestation-locus`, or with `not-applicable-with-rationale` but missing `rationale`, is a gate failure (`**P1**` block).

When more than two axes carry `disposition: not-applicable-with-rationale`, the gate fires a soft warning: the prose may be narrowly scoped, OR the Forge may have under-applied breadth. The warning surfaces in the emitted spec's preamble and routes to the operator's review on next iteration.

## Cross-references

- Discipline D4 Extensive Expertise definition: `src/apothem/commands/plan-spec.md` §Workflow Phase 5.
- Inline amendment markers: appear in the emitted `_spec/spec.md` as `**[Expertise amendment — axis: X — rationale: ...]**` annotations whose `axis` field joins to a row in this log.
