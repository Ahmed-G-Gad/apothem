## Pipeline Contract

**Pipeline position.** Consumes the deployed repository's behavior contracts (public-API surfaces, error-handling branches, documented invariants) and emits the test report downstream remediation cycles consume. **Upstream:** entered from `/plan-execute`'s implementation hand-off or invoked standalone against a deployed repository. **Downstream:** `/code-audit` (per-file craft and cross-file forensics) reads the coverage-gap findings.

**Consumed.** The deployed repository's source tree, its root manifest (`pyproject.toml` / `package.json` / `Cargo.toml` / `go.mod` / sibling), and its existing test corpus. No upstream manifest is required; the command operates against on-disk state.

**Emitted.** The report at `_inputs/test-suite-report.md` plus the authored test files at the host's adopted test location.

**Pre-flight inquiry set.** The Discover phase emits the typed inquiry set per `rules/authority-inquiry.md` when the host's test framework is ambiguous (no framework declared in the manifest, no existing test corpus to converge on, or multiple frameworks present). Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel, with the three-segment option annotation per `rules/interactive-questions.md` §3, when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md` — framework choice is a required-category naming decision and blocks test authoring until resolved.

**Pre-emission gate.** The Report phase runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate report and the authored test files before promotion; the gate attestation block lands inside the report. Failure on any bar blocks promotion until resolved per the iterate-on-failure protocol at the gate rule's §3.
