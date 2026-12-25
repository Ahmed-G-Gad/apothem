## Pipeline Contract

**Pipeline position.** Standalone user workflow. It consumes either a Project export or a subject plus a target platform, and emits files the user places; it owns no downstream pipeline artifact.

**Consumed.** The direction, the Project export folder or pasted text (`import`) or the subject and source material (`export`), the `--platform` name (asked when unstated), the `--autonomous` opt-in, and the `document.projectify_budget_ratio` setting (`export`).

**Emitted.** `import`: the converted artifacts, the conversion ledger and the quality checklist result. `export`: the Description, the Instructions and the knowledge files, the budget computation and the quality checklist result. Both end with the pre-emission gate result and one recommended next step.

**Pre-flight inquiry set.** The scope step asks, per `rules/authority-inquiry.md`, for what this command cannot discover: the direction when unclear, the target tool (`import`) or platform (`export`), the audience, and every file partition, merge or naming choice. Each question carries the three-segment option annotation of `rules/interactive-questions.md` §3.

**Pre-emission gate.** The final step runs the fifteen-bar gate of `rules/pre-emission-gate.md` against the outputs, iterating on failure up to the `review.round_cap` setting (default 3), then BLOCKED.
