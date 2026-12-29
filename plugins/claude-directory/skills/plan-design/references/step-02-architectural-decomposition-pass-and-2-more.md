### Phase 1 — Architectural Decomposition Pass

Walk the seven expertise axes at `rules/cognitive-identity.md` §1 against the spec's architectural surface. Read each axis in the terms of the field the discipline profile names:

| Axis | In software | In other work, for example |
|---|---|---|
| Architecture | Modules, layers, interfaces | Sections of an argument, study arms, course units, event tracks, screens and flows |
| Concurrency | Threads, processes, shared state | Work that runs side by side: parallel sessions, overlapping field work, several writers |
| Performance | Latency, memory, throughput | Reader or learner time, sample size and power, budget, room capacity |
| Security | Trust boundaries, secrets, access | Consent, privacy, safety, confidential material, rights to use a source |
| Testing | Tests at each level | A source per claim, a pilot, a rehearsal, a usability check |
| Tooling | Build, lint and release tools | The formats, templates and instruments the field uses |
| Observability | Logs, metrics, traces | How a problem is noticed while the work runs: attendance, data-quality checks, feedback |

For each axis, enumerate:

- **Components in scope.** The discrete parts the axis admits (modules, packages, services, schemas, agents, adapters or scripts; chapters, study arms, sessions, process steps, screens). Each component carries a stable identifier.
- **Inter-component edges.** Every component pair carrying a dependency, data-flow, control-flow, or binding relationship. Edges are typed (function call · message pass · file read · schema validation · entry-point discovery · symlink resolution; builds on · supplies data to · must finish before · shares a person or room with).
- **Open architectural questions.** Every decomposition decision the spec leaves implicit — naming choices, layer-assignment choices, configuration-surface choices, infrastructure-pin choices. An open question that is genuinely uncertain and changes the design routes through the structured-inquiry channel per `rules/authority-inquiry.md` with the three-segment annotation; the rest are decided from the evidence and recorded with their reason; required-category placeholders block subsequent phases until resolved.

**Apply the thinking steps.** Step 1 (set the obvious answer aside) — discard the first decomposition that comes to mind; the obvious decomposition is what everyone in the field would produce. Steps 2–4 — look from another field, invert an assumption, combine what has not been combined — fire on every non-trivial decomposition decision. Step 5 (ask for elegance) — the decomposition has a soul, a shape, conceptual elegance.

**Externalize the decomposition surface.** Author the per-axis enumeration at the suite's `_inputs/design-decomposition.md`. Surface the inventory of open questions in PLAN-NOTES.md under a `## Open Architectural Questions` section so the user can audit before Phase 2 begins.

### Phase 2 — Component-Interface Design

For every component identified at Phase 1, design its public interface: what it promises the others, and what it needs from them. In work other than software, state for each part what it takes in, what it delivers, in which form, by when, and the condition that shows it is done (a methods section promises the reader enough detail to repeat the study; a session promises the skill the next one assumes; a supplier promises the room ready at a stated time). In software, state it as:

- **Function signatures.** Per public function: name, argument list with types, return type, exceptions raised, pre-conditions, post-conditions per `rules/definitiveness.md`.
- **Protocol contracts.** For interfaces consumed by multiple components: declare the interface in the host language's own form (an interface, trait, protocol, abstract base, type class, module signature or service contract), with each method's contract specified. Prefer narrow interfaces over one large one (interface segregation), per `rules/code-craft-conventions.md` and the host language's code-craft rule where one exists.
- **Configuration schemas.** For surfaces consuming user-supplied configuration: declare the schema in the form the host already uses (a JSON Schema, a typed configuration class, a typed record) with field types, defaults, and validation rules.
- **Runtime invariants.** For surfaces with stateful behavior: declare the invariants that hold across every method invocation (idempotency · thread-safety · order-preservation · failure-atomicity).

Let the parts that change often depend on the parts that stay stable, never the reverse. In software, apply the Dependency Inversion Principle (DIP) per `rules/clean-architecture-layers.md` §2.3. Outer layers depend on inner-layer abstractions; concrete implementations inject at the composition root. Cite design patterns explicitly where applicable: Strategy, Adapter, Repository, Factory, Observer, Visitor, Command, Mediator. Pattern citations route through `rules/interactive-questions-canonical-shapes.md` §3.2.1 concrete-driver class 5 (rule citation) — the pattern's canonical reference is the rationale, not the pattern name alone.

### Phase 5 — Design Validation Gate

Run the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the emitted artifact:

- **M1 host-discovery.** Every identifier / interface / convention honors the host's discovered idioms per `rules/host-discovery.md`.
- **M2 editorial disclosure.** Every amendment / extension / refinement during design authoring is disclosed in the artifact's working trace per `rules/disclosure-ledger.md`.
- **M3 ten-dimension check.** Each of the ten dimensions per `rules/ten-dimension-check.md` passes individually.
- **M4 Self-application.** The gate attestation block is present in the artifact's §Validation Gate Outcome section.
- **M5 authority.** Zero authoritative-confirmation placeholders remain unfilled; no fabricated authoritative data.
- **M6 expertise.** A surfaced-gaps section is present where adjacent gaps exist.
- **M7 option annotation.** Every multi-option choice surfaced inline carries `**Recommended**` + concrete-driver rationale per `rules/interactive-questions-detail.md` §1.
- **M8 definitiveness.** Hedging vocabulary absent in prescriptive contexts; pre / post / failure conditions stated per `rules/definitiveness.md`.
- **M9 visual leverage.** Every structural section carries its diagram with a `verified:` date per `rules/visual-leverage.md`. Every design artifact made has a complete row in `_outputs/design/index.md`, was opened, run, watched or listened to, and answers the question it was made for.
- **M10 bidirectional binding.** Every binding is reciprocally closed; no half-edges per `rules/bidirectional-binding.md`.
- **M11 agile sprints.** N/A — design authoring is a single-sprint surface.
- **M12 phase reporting & layout.** The design artifact lands at the canonical `_inputs/design.md` per `rules/canonical-layout.md`.
- **M13 code craft.** N/A unless the artifact emits executable code blocks; when present, code blocks honor `rules/code-craft-conventions.md` and the code-craft rule for their language where one exists.
- **M14 systemicity.** Every new component declared at Phase 1 carries its upstream / downstream / peers / enforcers per `rules/systemic-participation.md`.
- **M15 production-ready.** N/A at the design tier; production-ready discipline applies at `/plan-execute` time when the design is built.

**Iterate on failure.** One bar failure blocks promotion. Fix the failed bar, then recheck it and any bar the fix touched, up to the `review.round_cap` setting (default 3); past the cap the verdict is BLOCKED. `rules/pre-emission-gate-bars.md` §3 has the protocol, and its table names the rule that owns each bar's revision. Then emit the attestation block.
