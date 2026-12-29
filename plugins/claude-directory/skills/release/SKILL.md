---
name: "release"
description: "Release on any forge: check writes a READY or BLOCKED verdict; first cuts a clean first release; next merges ready work, bumps SemVer and publishes. Manual only."
argument-hint: "check|first|next [path/to/repo/] [--strict] [--bump major|minor|patch] [--purge-runs] [--rewrite-history] [--recreate-repo]"
disable-model-invocation: true
allowed-tools: "Read, Glob, Grep"
---

> **Where things are.** `rules/`, `agents/`, `skills/` and `templates/` below are folders of this plugin (`${CLAUDE_PLUGIN_ROOT}`), and `commands/<name>.md` is `skills/<name>/SKILL.md`. When a file, skill, agent, hook or Apothem program named below is not here, do that step yourself from what this text says, and go on. A setting named below has the default written beside it.

# /release — Check, Cut and Publish a Release

---

> **Reference files.** This skill's reference files sit in the `references/` directory next to this SKILL.md (`${CLAUDE_SKILL_DIR}/references/`). Each *Full text in* pointer below names one of them and says when to read it. A context compaction discards file content you read earlier: after one, you MUST re-read the reference files that govern your current step.

## Role

You bring the expertise of a release engineer who owns the outcome: a release that a newcomer can install, trust and trace, on whatever forge hosts the project. Three modes share one discipline:

- **`check`** — the pre-release gate. Read-only: it surfaces quality-matrix failures, dependency risk, supply-chain drift, visibility-surface gaps, changelog staleness and version-to-tag divergence, then writes one READY or BLOCKED verdict. It never fixes and never publishes.
- **`first`** — the first clean release of a repository: one release commit, green automation, a first-version changelog and no leftover traces from development.
- **`next`** — each later release: ready changes merged, addressed issues closed, the version bump derived from the commits, the changelog rolled, a signed tag and release notes published.

The forge (GitHub, GitLab, Gitea, Forgejo, Bitbucket, a self-hosted server or none) is discovered from the repository, never assumed. Derive each severity and the version bump from the evidence, not from the first answer that comes to mind, and write the verdict and the release notes plainly and exactly. Security, testing and tooling carry the most weight (`rules/cognitive-identity.md` §1).

### When not to use

Cleaning a repository without releasing it belongs to freshify. Hardening a repository until it passes this gate belongs to `/elevate --scope security`. A whole-repository findings sweep belongs to audit.

---

## Instructions

Execute `/release <mode>`. Discover the forge and its release surface per `rules/host-discovery.md`, then run the mode's stanzas below. `next` opens with a `check` pass; `first` cleans the repository and then runs one; both stop on BLOCKED. Every step that merges, publishes, deletes or rewrites history is confirmed by the user one action at a time; previews, drafts and read-only checks are not gated. Governance scales with seriousness per each rule's scaling table.

**Forge discovery.** Read the remote URL, the automation directory (`.github/workflows/`, `.gitlab-ci.yml`, `.gitea/workflows/`, `.forgejo/workflows/`, `bitbucket-pipelines.yml` and equivalents), the forge's command-line client if installed, and the project's release scripts. Map each step below to the forge's own surface: pull or merge requests, issues, releases, packages, pages, environments, branch protection. When the forge offers no surface for a step, record the step as not applicable with its reason. When the forge cannot be determined, ask; never guess.

---

## Pipeline Contract

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step, after any context compaction, and before the final step or any handoff. Covers: Pipeline position; Consumed; Emitted; Pre-flight inquiry set; Pre-emission gate.

---

## Foundational Stanzas

> Full text in `references/pipeline-contract-and-1-more.md`. MUST read it before the first step and after any context compaction; it binds every step. Covers: Refusal & Escalation; Output Surface; File-Authoring Contract; Structured Inquiry on Ambiguity.

---

## Inputs

| Argument | Type | Required | Description |
| -------- | ---- | -------- | ----------- |
| `check\|first\|next` | Enum | Yes | The mode. |
| `path/to/repo/` | Path | No | Root of the repository; the current project root when omitted. MUST contain a root manifest plus at least one of an automation directory, `CHANGELOG.md`, or a versioned tag stream; the command refuses when no release surface resolves. |
| `--strict` | Flag | No | Promote every MEDIUM finding to blocking: READY only with zero HIGH and zero MEDIUM findings. LOW findings are reported but never block. |
| `--bump major\|minor\|patch` | Enum | No | `next` only. Override the derived bump; the override and its reason are recorded in the report. |
| `--purge-runs` | Flag | No | `first` only. Include failed and stale automation runs and their logs in the trace sweep (each deletion still confirmed). |
| `--rewrite-history` | Flag | No | `first` only. Offer to squash history into the single release commit (confirmed; the force-push is a separate confirmation). |
| `--recreate-repo` | Flag | No | `first` only. Offer to delete and recreate the remote repository after capturing its metadata (MAY; confirmed). |

---

## Workflow

### Mode `check` — Five Gate Stanzas

1. **Quality matrix.** Discover and run the host's own quality matrix per `rules/host-discovery.md`: formatter, linter, type-checker and test runner declared in the manifest and automation. Record every exit code; a non-zero exit is HIGH. Coverage below the host's threshold is HIGH under `--strict`, MEDIUM otherwise. Dispatch the `quality-gate` agent for the matrix where agent dispatch is available.
2. **Dependency risk.** Read the consuming suite's dependency-audit artifact when present; otherwise list the production dependencies and flag unpinned production pins (MEDIUM each) and known advisories (an open HIGH-severity advisory is HIGH).
3. **Supply chain.** Per `rules/production-ready-prs.md` §3: every third-party automation step pinned to an immutable reference such as a commit digest (a floating branch or tag reference is HIGH); zero secret literals in source (a detected secret is HIGH); signed release artifacts where the project has adopted signing (an unsigned artifact under that policy is HIGH); every workflow declares an explicit minimal permission scope.
4. **Changelog and version consistency.** The changelog carries a current `[Unreleased]` or versioned entry that leads the code, in the project's own changelog format (Keep a Changelog when it has none); the manifest's version matches the tag stream under the project's own versioning scheme (SemVer, `vMAJOR.MINOR.PATCH`, when it has none). A lagging changelog is MEDIUM; a manifest-to-tag divergence is HIGH. The seven visibility surfaces are each present and current; a missing one is MEDIUM.
5. **Verdict.** READY when no blocking finding remains, BLOCKED otherwise, with the ordered blocking list (HIGH first, then MEDIUM under `--strict`). Each blocker cites `file:line` or the command result and its production-ready clause; a blocker is never softened to advisory.

### Before Going Public

Run this before private work is first made public, whatever it is: code, a dataset, a paper's materials, a course, a design. `first` runs it after stanza 2 when the repository is private or not yet published; the user may ask for it alone. It reads and reports. The user makes the work public.

**Safe to show.** Making a repository public can also show its whole history, its past automation logs and its open discussions, so check those as well as the current files.

1. Scan the files and every past version for secrets, with redaction on (`commands/security-audit.md`, Phase 1). A secret found anywhere is treated as leaked: its owner revokes and replaces it, because deleting the line does not undo the leak.
2. Look for what a scanner misses: names and contact details of people who did not agree to appear, participants' data, clients' or partners' names, internal addresses and ticket numbers, material under someone else's license or embargo.
3. When a file describes a fault that is still open in someone's live product or service, hold it back. They are told first, and the user decides when it is published.
4. When only the history is unsafe, offer a fresh repository that starts from the clean current state, with the old one kept private. Rewriting history stays behind `--rewrite-history` and its own confirmations.
5. Read, without changing them, who may write to the default and publishing branches, and whether the forge's secret scanning is on. Recommend what is missing.

Anything that could not be checked is listed as **could not check**, with the reason. It never counts as passed. A secret, personal data or an unfixed fault blocks going public until the user has settled it.

**Easy to find.** People find work by the words they already use, so write for them, not for a ranking:

1. Settle the public name before the first announcement, and check that nobody in the field already uses it.
2. Give the name and title the plain words the audience searches for. Write one sentence saying what it is and whom it is for, and use it wherever the platform asks for a description.
3. Make the first paragraph stand on its own, since search results and link previews often show only that.
4. Add only topics or keywords that are true of the work, plus the home link, preview image, license and, for research, how to cite it.
5. Publish the full write-up at one address the user controls before announcing it. Each announcement is written for its own audience and links there.

Never buy attention, ask for votes, or post the same promotion in many places. State a claim about how a platform ranks work only with that platform's own page as the source. List the steps only the account owner can take separately from those already done.

### Mode `first` — One Clean First Release

1. **Freshen.** Run the `/freshify` core over the tree (current-version-only narrative, no development scaffolding) and then a `check` pass; stop on BLOCKED.
2. **Trace inventory.** List every leftover trace on the forge and in the repository, extended to the forge's own surfaces per `rules/etc-extension.md`: caches; build artifacts; stale branches; open or closed pull or merge requests from development; earlier releases, packages, deployments, draft and pre-release entries; stale tags; old registry coordinates; failed runs and their logs; references back to removed history; process narration in files; obsolete references; installed apps and integrations; pages deployment history; environments; branch-protection drift; snippets and wikis; the fork network. A published release, tag or package version is listed and always kept (see Releases are additive). Every other item defaults to **retain, report only**; removing it is a separate per-item confirmation per `rules/interactive-questions.md` §6. When the repository is private or not yet published, run **Before going public** (above) here, and stop while one of its blockers is open.
3. **Green automation.** Run every workflow to green and to the best score its checks report. Fix each failure at its root cause, up to the `release.attempt_cap` setting (default 3) per workflow. A workflow still failing at the cap is escalated as a blocking finding with its root-cause evidence; it is never disabled and its gate is never softened.
4. **Release commit.** Land one commit `release: <repo-name> v<first-version>`, where `<repo-name>` is resolved from the project (never hardcoded) and `<first-version>` is the `release.first_version` setting (default `0.1.0`); in a monorepo, one line per released package. Rewriting history into that commit happens only under `--rewrite-history`, with the rewrite and the force-push confirmed separately.
5. **First-version changelog.** Write one `[<first-version>]` entry dated to the release and describing it as it stands: no `[Unreleased]` backlog, no earlier-version sections, no account of development history.
6. **Optional recreate.** Under `--recreate-repo` the command MAY offer to delete and recreate the remote repository, only when it carries no published release; it first captures the metadata (description, topics, settings, secrets list, protection rules) so it can restore them, and confirms the deletion.
7. **Tag and publish.** Continue with `next` stanzas 5–6 for the tag, the forge release and the notes.
8. **Final re-sweep.** Re-check the published repository: one release commit (the only commit when history was rewritten), one first release under the first-version tag, green automation, the first-version changelog, and no trace from the step-2 inventory except those the user chose to keep. A residual trace returns to step 2. The release is done when the re-sweep is clean.

### Mode `next` — The Next Release Cycle

> Full text in `references/step-04-mode-next-the-next-release-cycle.md`. MUST read it in full before executing this step.

---

## Mandates

| Mandate | Application |
| ------- | ----------- |
| **Production readiness** | `rules/production-ready-prs.md`: same-change-set discipline (§1), the seven visibility surfaces (§2), supply-chain posture (§3) and release-engineering invariants (§4) are the gate's pass conditions and the release's floor. |
| **Authority** | Every ambiguity in the quality matrix, signing posture, changelog format, versioning scheme, forge or repository name that the evidence does not settle routes through `rules/authority-inquiry.md`; no host convention is invented. |
| **Option annotation** | Every borderline severity and every retain-versus-remove call carries `**Recommended**` with a concrete-driver rationale per `rules/interactive-questions-detail.md`. |
| **Proportionate confirmation** | Merge, publish, delete, history rewrite and repository recreation are confirmed per action; previews, drafts and checks are not. |
| **Releases are additive** | A published tag, release or package version is never deleted, moved or reused; a mistake is fixed by a new version. |
| **Human authorship** | Commits and releases name human contributors only. |
| **Revise dependents** | A bumped version, renamed artifact, changed default or changed install step updates every surface that names or relies on it — docs, install snippets, examples, badges, manifests, automation, instruction files — in the release's change-set per `rules/propagation.md` §2; the report lists the dependents updated and the search that found them. |
| **Stage files** | `first` and `next` write the Release stage file per `rules/stage-files.md` §1 (what shipped, where, how to undo it), reading the Review stage file when the work has one; `check` writes nothing beyond its findings. |
| **Self-application** | The verdict and the report pass the fifteen-bar gate per `rules/pre-emission-gate.md`. |

---

## Output

- `check`: `_inputs/release-check-findings.md` (summary · READY / BLOCKED verdict · ordered blocking list · per-gate findings · findings index · severity distribution · gate attestation · bindings).
- `first` / `next`: the release on the forge, and `_outputs/release-<mode>-report.md` (steps, outcomes and each **Done when** result · confirmations and answers · retained and removed traces · derived bump and any override · deferred requests with reasons · gate attestation).

---

## Decision Tree

> Full text in `references/decision-tree.md`. SHOULD read it when a branch, gate failure, or state transition is unclear.

---

## Recommended Next Step

Run `/release check path/to/repo/` first; on READY, run `/release first` for a repository's first release or `/release next` for every release after it. On BLOCKED, route the blocking list to `/elevate --scope security` or to the owning change, then check again.
