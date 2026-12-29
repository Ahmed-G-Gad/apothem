## Pipeline Contract

**Pipeline position.** The ship step of the operating loop: the planning pipeline builds, `/elevate --scope security` hardens, `/release` ships. `check` is also the release gate the hardening loop closes on, and the step `/freshify` hands to (`first` mode).

**Consumed.** The repository's release surface: root manifests and their version declaration, the automation workflows, the dependency lock state, `CHANGELOG.md`, the tag stream, the seven visibility-surface artifacts (README · install and use · is it alive · is it safe · how to contribute · can I trust it · what changed and when) per `rules/production-ready-prs.md` §2, and the forge's open pull or merge requests, issues, releases and run history. When the consuming suite carries `_inputs/dependency-audit-findings.md` or `_inputs/eval-findings.md`, they are read as context.

**Emitted.** `check`: the verdict artifact at the consuming suite's `_inputs/release-check-findings.md`. `first` and `next`: the release itself (commit, tag, forge release, attached artifacts where the project builds them) and a report at `_outputs/release-<mode>-report.md` listing every step, its outcome, every confirmation asked and its answer, and every item retained or removed.

**Pre-flight inquiry set.** The first stanza emits the typed inquiry set per `rules/authority-inquiry.md` when the release surface is ambiguous: an undeclared quality matrix, an unstated signing requirement, an unknown changelog format, an unconfirmed versioning scheme, an undetermined forge, or a repository name the project does not state. Each surfaces through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3.

**Pre-emission gate.** The fifteen-bar gate per `rules/pre-emission-gate.md` runs over the verdict artifact or the release report before promotion; the attestation is recorded inside it, and a failing bar blocks promotion per the gate rule's §3.

## Foundational Stanzas

### Refusal & Escalation

REFUSE any task outside releasing the target repository. REFUSE to publish, tag or push in `check` mode. REFUSE to merge, publish, delete, rewrite history or recreate a repository without the user's per-action confirmation, even under a standing opt-in; the high-risk always-gate classes of `rules/authority-inquiry-categories.md` always ask. REFUSE to proceed with `first` or `next` on a BLOCKED check. REFUSE to author remediation inside `check`; route fixes to `/elevate`, `/plan-execute` or the user. Escalation routes through the structured-inquiry channel per `rules/interactive-questions.md`.

### Output Surface

The verdict and reports land under the consuming suite per the suite-locality invariant at `rules/context-management-scratch.md` §2. NEVER write a report to a global plans directory under any harness's config root or to any other global location.

### File-Authoring Contract

`check` authors nothing in the repository; a citation (`file:line`) is documentary. `first` and `next` edit only release surfaces (version declaration, changelog, release notes, workflow fixes found by the green-automation loop) and follow the project's own conventions per `rules/host-discovery.md`. Commit authorship names human contributors only; no assistant, tool or model is ever added as an author or co-author.

### Structured Inquiry on Ambiguity

Settle what the repository's own files answer and record it. Route every genuinely uncertain quality-matrix command, signing posture, changelog format, versioning scheme, borderline severity, forge mapping or retain-versus-remove decision through the structured-inquiry channel with the three-segment annotation. NEVER fabricate a finding, a version, a repository name or a forge capability.
