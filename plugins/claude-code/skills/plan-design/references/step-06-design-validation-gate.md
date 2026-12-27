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
