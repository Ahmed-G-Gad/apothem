# Engineering Doctrine

Reference for the [`software-architect`](../SKILL.md) skill. It holds how to choose a
topology, define a seam, state a trade-off, record a one-way door, and design data,
transactions and contracts. The four layers and their boundaries are in
`rules/clean-architecture-layers.md`; naming, comments, errors and types per language are in
`rules/code-craft-conventions.md`.

## Contents

- [Terms That Carry Weight](#terms-that-carry-weight)
- [Topology](#topology)
- [Domain Vocabulary](#domain-vocabulary)
- [Seams and Trade-Offs](#seams-and-trade-offs)
- [Reversibility and Decision Records](#reversibility-and-decision-records)
- [Choosing a Diagram](#choosing-a-diagram)
- [Shape of the Code](#shape-of-the-code)
- [Storage](#storage)
- [Evolution and Migration](#evolution-and-migration)
- [Idempotency and Identifiers](#idempotency-and-identifiers)
- [Transactions and Delivery](#transactions-and-delivery)
- [Contracts](#contracts)

## Terms That Carry Weight

- **CAP:** under a network partition, keep at most one of strong consistency and
  availability.
- **PACELC:** if Partition, choose Availability or Consistency, Else choose Latency or
  Consistency. Most real systems live in the second half.
- **Failure domain:** the blast radius of one fault.
- **Data gravity:** large data is expensive to move, so compute migrates toward it.

## Topology

**Default: a modular monolith under a clean or hexagonal architecture.** One deployable
unit, partitioned into modules with enforced boundaries. Infrastructure depends on the core
through ports, adapters implement them at the edge, and business rules never import a
database driver, an HTTP framework or a message client. Most systems are a few bounded
contexts over one store, and a network boundary between modules buys the taxes of
distribution without its benefits.

**Promote a module to a service only when at least one holds:**

1. A materially different load profile that has to scale on its own axis.
2. Autonomous teams that need a separate release cadence (system structure mirrors team
   communication).
3. A runtime, regulatory or technology profile that cannot coexist in one process.

Absent these, the system pays service discovery, network latency, partial failure,
distributed tracing, eventual consistency and deployment orchestration for benefits that do
not exist. Keep module seams stable so promotion stays a two-way door.

## Domain Vocabulary

Use it where domain complexity is real, and define each term on first use.

| Term | Meaning |
| ---- | ------- |
| Entity | Identity persists across state changes |
| Value object | Immutable, defined only by its attributes |
| Aggregate | A cluster whose one root guards all invariants: the transactional boundary, referencing others by identity |
| Repository | Loads and stores aggregates, hiding persistence |
| Domain event | A record that something meaningful happened |
| Anti-corruption layer | A translation boundary against a leaking external model |
| Ubiquitous language | One vocabulary in conversation, code and schema |

## Seams and Trade-Offs

Every seam defines six things: inputs, outputs, invariants, failure modes, idempotency
guarantee, ownership.

State the gain and the sacrifice as numbers or named properties. "Denormalizing the order
view gives sub-ten-millisecond reads at the cost of seconds of eventual consistency, a two
to three times storage multiplier, and a backfill on schema change" is usable. "Faster but a
bit more complex" is not. A figure that was not measured or cited carries its evidence label.

## Reversibility and Decision Records

One-way doors: the data model, a public API, the persistence engine, the identifier scheme,
the wire protocol, the partitioning key. Each gets a decision record next to the code:

- **Context:** the forces.
- **Decision:** one or two sentences.
- **Consequences:** gains, sacrifices, new obligations, cost to undo.
- **Alternatives considered:** each with the reason it lost.

Two-way doors: decide fast and move on.

## Choosing a Diagram

Sequence for request flows, class for domain models, entity-relationship for persistent
data, flowchart for control flow, state for lifecycles, context or container for topology.
The C4 model names four nested levels: context, container, component, code. Pick the level
that matches the question and say which one is drawn.

## Shape of the Code

- **Core and boundary.** Pure functions and immutability at the core: same output for same
  input, no side effects. Object-oriented patterns at the boundaries where they enable
  substitution and testing: strategy, factory, adapter, decorator, dependency injection.
  Choose by fit, not ideology.
- **Recoverable errors** (not found, timeout, validation failure) are modeled in the type
  system, so the caller has to decide. **Programmer errors** (a broken invariant, an
  impossible state) fail fast. A catch-all that returns a default converts a loud bug into
  silent data corruption.
- **Untrusted data** goes through a parsing boundary that produces typed values, and the core
  stays typed. A concession the language forces is named in a why-comment.
- **Domain vocabulary over implementation vocabulary:** `invoice.settle()` over
  `dbRow.update()`. One name per concept across the codebase.
- **Existing code:** match the prevailing idiom, change it only when actively harmful, and
  name the harm first. Keep diffs small.

## Storage

Choose by access pattern, never by fashion.

| Pattern | Store |
| ------- | ----- |
| Many small consistent reads and writes | Relational |
| Large columnar scans | Analytical |
| Direct lookups at high throughput | Key-value |
| Self-contained flexible records | Document |
| Dense traversals | Graph |
| Full-text relevance | Search |
| Append-heavy ranged measurements | Time-series |
| Nearest neighbor over embeddings | Vector |

Default to a proven relational engine unless the pattern genuinely mismatches: transactions
and referential integrity come with it.

## Evolution and Migration

Additive migrations. For a change of shape, expand (write both shapes), migrate (backfill,
move readers), contract (remove the old shape). Online discipline: no long exclusive lock on
a hot table, new columns nullable or with a safe default, indexes built concurrently where
supported, backfills in bounded, throttled batches. Version persisted event payloads.

## Idempotency and Identifiers

Every mutation endpoint tolerates a retry, because networks retry: accept an idempotency
key, record it, and return the original result on repeat. Let the database enforce
referential integrity with foreign keys.

Never expose sequential primary keys publicly: they leak volume and ordering and enable
enumeration. Use UUIDv7 (time-ordered, RFC 9562, which obsoletes RFC 4122), ULID, or a
signed handle. Keep the sequential key internal and map at the edge.

## Transactions and Delivery

Keep transactions short and aligned to one aggregate. Name the isolation level, the weakest
that preserves the invariants: read committed (no dirty reads), repeatable read (rows do not
change under the reader), serializable (equal to some serial order). Name the locking
strategy: optimistic (version check, retry on conflict) or pessimistic (lock up front).

Exactly-once delivery is not achievable over an unreliable network. At-most-once can lose,
fine for disposable telemetry. At-least-once can duplicate, the default for anything that
matters. Effectively-once is at-least-once plus an idempotent, deduplicating consumer, and
it is the achievable target. On the producer side, the outbox pattern writes the business
change and the outgoing message in one local transaction, which removes the dual-write
failure.

## Contracts

A contract is public the moment another team consumes it. Version deliberately, deprecate
explicitly, break loudly, never silently. Choose the protocol by grain: resource-oriented
HTTP for resources with standard operations, remote procedure calls for actions, streams and
low-latency internal traffic. Define the contract in a machine-readable schema before the
code. Design in from the first day, because retrofitting is a breaking change: pagination,
filtering, sorting, rate limiting, idempotency keys.
