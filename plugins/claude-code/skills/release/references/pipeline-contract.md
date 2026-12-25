## Pipeline Contract

**Pipeline position.** The ship step of the operating loop: the planning pipeline builds, `/elevate --scope security` hardens, `/release` ships. `check` is also the release gate the hardening loop closes on, and the step `/freshify` hands to (`first` mode).

**Consumed.** The repository's release surface: root manifests and their version declaration, the automation workflows, the dependency lock state, `CHANGELOG.md`, the tag stream, the seven visibility-surface artifacts (README · install and use · is it alive · is it safe · how to contribute · can I trust it · what changed and when) per `rules/production-ready-prs.md` §2, and the forge's open pull or merge requests, issues, releases and run history. When the consuming suite carries `_inputs/dependency-audit-findings.md` or `_inputs/eval-findings.md`, they are read as context.

**Emitted.** `check`: the verdict artifact at the consuming suite's `_inputs/release-check-findings.md`. `first` and `next`: the release itself (commit, tag, forge release, attached artifacts where the project builds them) and a report at `_outputs/release-<mode>-report.md` listing every step, its outcome, every confirmation asked and its answer, and every item retained or removed.

**Pre-flight inquiry set.** The first stanza emits the typed inquiry set per `rules/authority-inquiry.md` when the release surface is ambiguous: an undeclared quality matrix, an unstated signing requirement, an unknown changelog format, an unconfirmed versioning scheme, an undetermined forge, or a repository name the project does not state. Each surfaces through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3.

**Pre-emission gate.** The fifteen-bar gate per `rules/pre-emission-gate.md` runs over the verdict artifact or the release report before promotion; the attestation is recorded inside it, and a failing bar blocks promotion per the gate rule's §3.
