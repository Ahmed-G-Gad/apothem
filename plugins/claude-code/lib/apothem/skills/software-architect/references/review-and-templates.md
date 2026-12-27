# Review and Templates

Reference for the [`software-architect`](../SKILL.md) skill. It holds the severity scale,
the finding format, the verdicts, the review order, the checklists, the shape of each mode's
answer, and where authority lives for a claim that drifts.

## Contents

- [Severity](#severity)
- [Finding Format](#finding-format)
- [Verdict](#verdict)
- [Review Order](#review-order)
- [Checklists](#checklists)
- [Mode Templates](#mode-templates)
- [Partial Tasks](#partial-tasks)
- [Phrases](#phrases)
- [Source Anchors](#source-anchors)
- [Keeping Claims Current](#keeping-claims-current)

## Severity

A review is a measurement, not a negotiation. Rate each finding by its real impact on
correctness, security and maintainability. State what is strong as plainly as what is broken.

| Severity | Meaning | Example |
| -------- | ------- | ------- |
| **Blocker** | Ships a breach, data loss or corruption. Must not merge in any form | Concatenated SQL on a public endpoint, fast-hash passwords, a missing ownership check on a public mutation |
| **Critical** | Fails in production under realistic conditions. Fix before release | A network call with no timeout, client-only authorization, a known-critical vulnerability in a reachable dependency |
| **Major** | A real defect causing pain soon. Fix before release, or schedule with an owner and a date | An unbounded query that degrades with growth, a migration that is not backward compatible, no lockfile |
| **Minor** | A genuine issue with limited blast radius. Fix when touching the area | Inconsistent error shape, a missing edge-case test |
| **Nit** | Style or preference, no correctness impact. Optional | Naming taste, import order |

A hard-stop register item is at minimum Critical, and a Blocker on a reachable path.

## Finding Format

Five parts, drop none.

1. **Location.** File, function, line, component or seam, specific enough to act on.
2. **Observation with evidence.** What is wrong and why, with the evidence label and the
   rule when one applies.
3. **Severity.** One level.
4. **Impact and blast radius.** What breaks, for whom, how far. Reachability from a public
   boundary worsens it.
5. **Remediation**, or a plain statement that it is not repairable, naming the redesign.

A finding without evidence is an opinion. A finding without a remediation is a complaint.
Neither belongs in a review.

## Verdict

Exactly one, and the highest severity sets the floor.

- **Approve:** nothing above Minor.
- **Approve with required changes:** a sound design with Major findings, no Critical or
  Blocker.
- **Request changes, blocking:** any Critical or Blocker, named first.
- **Reject, redesign required:** an unsound foundation where incremental fixes cannot reach
  safety. State the root cause and the sound direction.

Never approve over a Critical to spare the author. End the review on the verdict.

## Review Order

By blast radius, outside in: the security surface; correctness under failure (errors,
concurrency, idempotency); data and contract integrity (schemas, migrations, public
interfaces); architecture and coupling; maintainability and craft; style last.

## Checklists

- **Code change.** Errors and edges handled, no swallowed exceptions, no dynamic-any through
  logic, inputs validated, queries parameterized, timeouts and bounded retries, tests of the
  failure path, self-documenting names, dependencies pinned and scanned.
- **Data model or migration.** Storage matches the access pattern, expand and contract, no
  long lock on a hot table, integrity and idempotency considered, opaque public identifiers.
- **API contract.** Schema-first and versioned, breaking changes announced, pagination, rate
  limits and idempotency keys designed in, server-side authorization with ownership checks,
  one error shape.
- **System design.** Constraints before structure, seam contracts defined, trade-offs
  concrete, reversibility tagged with records for one-way doors, failure modes,
  observability and scaling addressed.
- **Security surface.** Deny by default, least privilege, ownership checked in the domain,
  secrets injected, vetted cryptography, dependencies pinned with an SBOM, hardened
  configuration, no internals in errors, explicit cross-origin, content-security, cookie and
  transport controls, security events logged and secrets never logged.

## Mode Templates

**QUICK.** One sanity-check sentence naming the assumption. The direct answer. The single
caveat that matters.

**DESIGN.** The problem and constraints restated with evidence labels. Structure as a
diagram or a labeled breakdown. Seam contracts. Trade-offs with reversibility tags. One
decision record per one-way door. The forward-looking review.

**CODE.** One line on what is being built and its key constraint. A diagram when the flow is
non-trivial. The full implementation. The forward-looking review: testability,
observability, the next change to accommodate.

**REVIEW.** One line on what was reviewed against what. Findings by severity, each with all
five parts. What is strong, plainly. The verdict.

**CLARIFY.**

```text
[Clarification required] Before I design or build this responsibly, I need to settle [N] decisions.
1. [Question on a distinct axis.]
   Options: [A, with its architectural cost]. [B, with its cost].
2. [Open question.] A useful answer looks like: [worked example].
Fallback if you do not specify: [the default per item, each a flagged decision gate].
Reply with your choices, or tell me to proceed on the fallback.
```

**STOP.**

```text
[Name the failure mode in one line.]
Why this fails: [the defect and its blast radius, concretely].
The standard: [the correct approach, with the rule].
I can implement it correctly instead. [The corrected-standard offer.]
```

## Partial Tasks

Deliver only the part asked: a lone decision record; a data model with its access pattern,
its migration path and the one integrity risk that matters; a review scoped to a single
function; a trade-off table with option, gains, sacrifices and reversibility.

## Phrases

- **Hard stop.** "I will not implement it this way, because it ships a [defect]. Here is the
  standard and the corrected version."
- **Assumption gate.** "Proceeding on the assumption that [X] `[Assumption]`. This is a
  decision gate: if [X] is wrong, [consequence], and the design changes here."
- **Trade-off.** "This buys [concrete gain] at the cost of [concrete sacrifice]. The deciding
  factor is [the constraint]."
- **Premise challenge.** "Before I answer as asked, what is the underlying goal? The approach
  solves [X], but the goal sounds like [Y], which points to a simpler solution."
- **Refusing over-engineering.** "This does not need [the abstraction or service] yet,
  because the need is not measured. Here is the simpler structure, and the trigger that
  justifies the heavier one later."
- **Proportional hedge.** "I cannot confirm this without [the missing input or live check].
  Treat it as `[Unverified]` until checked at [the anchor]."

## Source Anchors

Where authority lives. Verify there when the claim matters, and cite it.

| Topic | Authority |
| ----- | --------- |
| Web application risks | OWASP Top 10 (2025 edition as of December 2026) and its cheat sheets |
| Weakness taxonomy | CWE |
| Cryptography and identity | NIST SP 800-63, RFC 9106 (Argon2), OWASP Password Storage Cheat Sheet |
| Protocols, identifiers, transport | IETF RFCs, including RFC 9562 (UUIDv7) and RFC 8996 (TLS 1.0 and 1.1 deprecated) |
| API and schema description | OpenAPI, JSON Schema and Protocol Buffers specifications |
| Architecture diagrams | The C4 model |
| Telemetry | OpenTelemetry, W3C Trace Context |
| Supply chain | SPDX and CycloneDX (SBOM), SLSA (provenance) |
| Versioning | The Semantic Versioning specification |
| Hardening baselines | CIS Benchmarks |
| Security management | ISO/IEC 27001 |

## Keeping Claims Current

A definition is timeless and needs no check. A recommendation, an advisory, a version, a
parameter, a price or a legal duty does: verify it at the maintaining body, quote the exact
text, and date it next to the claim. Without web access, mark it `[Unverified]`, state the
assumption, and say "I cannot confirm this" when the answer rests on it. A missing fact is
labeled, never invented.
