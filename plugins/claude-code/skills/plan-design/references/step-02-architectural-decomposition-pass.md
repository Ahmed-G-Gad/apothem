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

**Externalize the decomposition surface.** Author the per-axis enumeration at the suite's `_inputs/design-decomposition.md`. Surface the inventory of open questions in PLAN-NOTES.md under a `## Open Architectural Questions` section so the operator can audit before Phase 2 begins.
