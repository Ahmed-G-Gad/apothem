## Pipeline Contract

**Pipeline position — Initial.** This command heads the `/plan` pipeline. Canonical sequence: `/plan-spec → /plan-generate → /plan-review → /plan-design (CONDITIONAL) → /plan-verify (readiness) → /plan-execute → /plan-verify (conformance) → /plan-doc → /plan-verify (closing)` (`/plan-design` runs for architecture-bearing suites only); `/plan-status` is orthogonal read-only at any point. Input is free-form prose, raw notes, a brief, or source material of any file type in `{suite}/_inputs/`; output is the `_spec/` folder and the upstream Handoff Manifest downstream commands consume.

**Stage files.** This command writes the Intent and Spec stages of `rules/stage-files.md` §1: `_spec/mission.md` keeps the user's mission verbatim, and `_spec/spec.md` with its linked files is the spec every later stage reads.

**Handoff Manifest.**

- **Consumed.** None (initial-position command).
- **Emitted.** `{suite}/_inputs/handoff-manifest.yml` per `src/apothem/schemas/handoff-manifest.yaml`. Carries: the authored `_spec/spec.md` path; the five appendix files' paths and state (Consideration Log · Potency Map · Preservation Audit · Expertise-Gap Log · Question-Resolution Audit), each `appendices.*.path` naming its own file under `_spec/`; the Question-Resolution Audit's open-vs-resolved counts; the Deferral Ledger's downstream routing entries; the four-discipline attestation block.

**Pre-flight inquiry set.** Phase 1 (Discovery & Extraction) opens the inquiry set: the suite-name inquiry surfaces before any forge write per `rules/interactive-questions.md`; every Phase 2 contradiction enters the set at G3 (Pre-amendment); every authoritative-data gap surfaces as a `<USER-CONFIRM:kind=...>` placeholder per the standard-channel rule.

**Pre-emission gate.** G4 (Phase 4 Preservation Verification) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate `_spec/spec.md` before promotion from `_inputs/forge.md`. The G5 Handoff Manifest carries the gate attestation block; failure on any bar blocks promotion until resolved.

### Inquiry Cadence

Ask through the structured channel, never in free-form prose, only when the answer is genuinely uncertain and changes the result (`rules/interactive-questions-detail.md` §When to ask): a requirement with two readings that lead to different specs, a contradiction between two of the user's statements, an option set the evidence leaves open, or an authority datum found nowhere. Otherwise decide from the evidence, say what was decided and why, and record it in the Question-Resolution Audit. Always ask before using an identity, a scope direction, a security posture or a public name that no source settles, and before promoting the draft unless `--no-draft-review` is set. Each question carries the three-segment body per `rules/interactive-questions.md` §3 (`rationale:` / `recommendation:` / `default-pointer:`), and every non-neutral `recommendation:` cites a driver class per `rules/interactive-questions-canonical-shapes.md` §3.2.1. Batch related questions, up to the harness's own per-call limit. Read the input prose as a first sketch: look for every gap, then settle each one from evidence or by asking, never silently. Questions come during Phases 1–6 at gate points G0–G5; the closing question fires only when something is still open (see `End-of-Command Synthesis`).
