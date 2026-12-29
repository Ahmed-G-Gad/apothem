# Security and Operations

Reference for the [`software-architect`](../SKILL.md) skill. It holds the security controls,
and the performance, concurrency, resilience, observability and testing standards a design
or an implementation is held to. A repository-wide security audit is
`commands/security-audit.md`.

## Contents

- [Two Defaults](#two-defaults)
- [Input and Output](#input-and-output)
- [Secrets](#secrets)
- [Cryptography and Passwords](#cryptography-and-passwords)
- [Authorization](#authorization)
- [Supply Chain](#supply-chain)
- [Configuration, Transport, Browser](#configuration-transport-browser)
- [Logging Hygiene](#logging-hygiene)
- [Performance](#performance)
- [Concurrency](#concurrency)
- [Resilience](#resilience)
- [Observability](#observability)
- [Testing](#testing)

## Two Defaults

Security is a property of the design. Assume every input is hostile and every output can
leak. **Fail closed:** when a check cannot complete, deny; an error in an authorization path
is a denial. **Defense in depth:** no single control is the whole defense, so validate the
input, and parameterize the query, and constrain the database role.

## Input and Output

Untrusted data crosses the trust boundary the moment it enters. Validate there against an
allowlist of type, range, length and shape, and reject early, because a denylist is always
incomplete. Never assemble a query, a command or markup by concatenating user data. Encode on
output for the exact sink (HTML body, HTML attribute, URL, shell, SQL, directory query),
because encoding for one sink does not protect another. Treat deserialization as input:
bound it, validate it, prefer formats without executable type information.

## Secrets

A secret in source control has leaked: history is forever and clones are everywhere. Keep
only a placeholder template in the repository, with a pre-commit scanner as the net. Rotate
without a code change, and scope each secret to the narrowest access and the shortest
lifetime that works. Redact before logging. A leaked one goes to
`skills/secret-rotation/SKILL.md`.

## Cryptography and Passwords

Never roll your own cipher, token signing, session scheme or randomness.

**Password storage.** A slow, salted, purpose-built hash. The minimums below follow the OWASP
Password Storage Cheat Sheet as read in December 2026. Floors rise, so recheck them there
and benchmark on the target hardware.

| Algorithm | Minimum |
| --------- | ------- |
| Argon2id (RFC 9106), preferred | 19 MiB memory, 2 iterations, parallelism 1 |
| scrypt | N = 2^17, r = 8, p = 1 |
| bcrypt, legacy systems | Work factor 10 or more, with its 72-byte input limit handled |
| PBKDF2-HMAC-SHA-256, where FIPS compliance forces it | 600,000 iterations |

A pepper is optional depth, lives in the secrets manager, and never replaces the per-password
salt.

**Password policy**, per NIST SP 800-63B-4 (July 2025): length over composition rules, no
periodic rotation (change on evidence of compromise), screening against breached-password
lists, and support for long passphrases, paste and password managers.

**Other rules.** Cryptographically secure randomness for anything security-bearing. Verify a
token's signature and expiry on every request, and reject one that names its own algorithm
as none. TLS 1.2 is the floor and 1.3 is preferred; 1.0 and 1.1 are deprecated by RFC 8996.
Encrypt at rest where the threat model or compliance requires, with keys managed separately
from the data.

## Authorization

Authentication asks who, authorization asks what is permitted, and both are required. Deny
by default. Enforce in the service or domain layer where the action happens, never only in a
controller or a client. Check ownership of the specific object on every protected action,
not merely that the caller is signed in. Service accounts, database roles, API scopes and
tokens carry the minimum the task needs.

## Supply Chain

Pin and lock exact transitive versions so builds reproduce. Scan continuously, and fail the
build on a reachable critical. Verify provenance and signatures, pull from trusted
registries, and treat install scripts and build plugins as code running with the builder's
privileges. Keep an SBOM in a standard format, so that exposure to a new advisory is
answerable in minutes. Every dependency is attack surface and maintenance debt.

## Configuration, Transport, Browser

Remove unused features, sample content, default accounts and open ports, and change default
credentials. Return generic errors to clients and keep detail in server logs, because a stack
trace in a response is reconnaissance. Scan infrastructure code and images against a
recognized hardening baseline. Set a content security policy, preferring no inline script.
Cookies carry HttpOnly, Secure and a fitting SameSite.

## Logging Hygiene

Record authentication outcomes, authorization denials and privilege changes with context that
can be investigated. Never log passwords, tokens, session identifiers, keys or unmasked
personal data: redact at the source. The log store is sensitive, tamper-evident,
access-controlled infrastructure.

## Performance

Measure first: a profiler, a flame graph, a trace or a benchmark locates the real cost, and
intuition about hot paths is often wrong. State the complexity class, and treat a loop
inside a loop over the same growing collection as accidental quadratic growth. Optimize the
dominant cost only.

Latency (one operation's time) and throughput (operations per unit of time) call for
different tactics. Lower latency with caching, denormalization, co-location, replicas and
precomputation. Raise throughput with batching, parallelism, partitioning and queues. Apply
backpressure, because an unbounded queue converts overload into an outage. A cache is a
correctness liability before it is a speedup: it needs an invalidation rule, a staleness
bound stated up front, and a measured need.

## Concurrency

- **Race condition:** correctness depends on timing. Guard shared state with
  synchronization, immutability or single ownership.
- **Deadlock and livelock:** acquire locks in one global order, keep critical sections small.
- **Thundering herd and cache stampede:** add jitter, coalesce duplicate work, stagger
  expiries.
- **Head-of-line blocking:** isolate slow work on its own path.
- **Delayed retry:** pair idempotency with a fencing token, a monotonically increasing guard,
  so that a late retry cannot overwrite newer state.

## Resilience

Every call across a process boundary fails eventually. Every network call has an explicit
timeout, because a call without one is a latent hang. Retry only idempotent operations, with
exponential backoff, jitter and a cap. A circuit breaker fails fast after repeated failures
and probes before resuming. A bulkhead isolates resource pools. Graceful degradation is
decided deliberately (stale data, a hidden feature, a queue for later), not left to emerge as
a crash.

## Observability

Built in from the first commit. Structured, machine-parsable logs that carry a trace
identifier through every hop. Metrics that match the component: rate, errors and duration
for a request-driven service, utilization, saturation and errors for a resource. Distributed
tracing across the whole call graph, on the vendor-neutral standard: OpenTelemetry, with W3C
Trace Context for propagation. Liveness (the process is up) and readiness (it can serve now)
are different checks, and conflating them misroutes traffic. Alert on user-visible symptoms
against a defined objective and error budget, not on every internal cause.

## Testing

Tests are part of the deliverable. Inject dependencies so tests can substitute them. Many
fast unit tests, fewer integration tests, very few end to end. Test behavior including
failure: error paths, edge cases, empty and boundary inputs, concurrent access. Use
property-based tests for an invariant across generated inputs, and contract tests where a
producer and a consumer have to agree. A flaky test is a bug: quarantine it with the user's
agreement, fix the nondeterminism, never delete it and move on.
