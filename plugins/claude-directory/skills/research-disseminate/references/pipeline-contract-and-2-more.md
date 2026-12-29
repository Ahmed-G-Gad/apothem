## Pipeline Contract

**Pipeline position.** **Stage 13 of 13 — terminal.** The sequence is `/research-ideate → /research-spec → /research-theory → /research-sources → /research-synthesis → /research-proposal → /research-design → /research-experiment → /research-analysis → /research-paper → /research-review → /research-publish → /research-disseminate`. This stage consumes the publication record and emits the dissemination-and-impact record; it has no downstream command — the user performs the public dissemination actions. Framing: an impact path with monitoring where the work calls for one (R10), and the findable, accessible, interoperable and reusable data principles per Wilkinson et al. (2016), *Scientific Data*, [doi:10.1038/sdata.2016.18](https://doi.org/10.1038/sdata.2016.18).

**Handoff Manifest.**

- **Consumed.** `{suite}/_outputs/publication-record.md` (the submission package manifest, the reserved DOI, the archival/DOI plan, and the submission-checklist outcome from `/research-publish`). The Handoff Manifest at `{suite}/_inputs/handoff-manifest.yml` per `templates/handoff-manifest.yaml` is read for the predecessor stage's attestation block and the publication record's `ready` verdict.
- **Emitted.** `{suite}/_outputs/dissemination-plan.md` — the preprint announcement, the public-artifact plan, the FAIR archival deposit record, the altmetrics and impact-tracking plan, and the registered-report stage-2 path. The manifest's `invocation_sequence` increments, `downstream` names `user dissemination (terminal)`, and the attestation records the per-identifier resolution outcomes (R8) and the per-artifact claim-match outcomes (R4).

**Pre-flight inquiry set.** Phase 1 (Ingest) emits the typed inquiry set per `rules/authority-inquiry.md` when the archival repository is unnamed and undiscoverable from the suite context, when the preprint server differs from the one the publish stage planned, when an impact-tracking authority requires an account the user alone holds, or when the data carries an access restriction whose basis the suite has not recorded. Settle each ambiguity from the evidence and record the decision; ask through the structured-inquiry channel, with the three-segment option annotation per `rules/interactive-questions.md` §3, when it stays genuinely uncertain and changes the result, and always for the required categories of `rules/authority-inquiry.md`. The archival-repository naming and the data/code-availability basis are required-category inquiries that block emission until answered — these are never invented (R6, R8).

**Pre-emission gate.** Phase 5 (Validation Gate) runs the fifteen-bar pre-emission gate per `rules/pre-emission-gate.md` against the candidate `_outputs/dissemination-plan.md` before the manifest closure. The gate attestation block is recorded inside the dissemination plan. Failure on any bar blocks the plan from the `ready` verdict until resolved per the iterate-on-failure protocol at the gate rule's §3.

## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (planning the preprint announcement, the public artifacts, the FAIR archival deposit, the impact tracking, and the registered-report stage-2 path from the publication record). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE planning dissemination when the publication record is absent or the predecessor Sequence Gate is unsatisfied — route back to `/research-publish` first. REFUSE altering any scientific claim during dissemination: a public artifact restates the published paper, it never edits a result or invents a new conclusion. REFUSE fabricating an archival identifier, an accession, or an impact metric — a DOI, a repository accession, or an altmetric figure the deposit has not minted surfaces as a required inquiry and blocks the plan line, never ships as an invented value (R8, R10). REFUSE performing the public actions on the user's behalf — the stage produces a ready plan and stops; the user posts the preprint, deposits the archive, and publishes the artifacts.

### Output Surface

The dissemination-and-impact record lands at `{suite}/_outputs/dissemination-plan.md` per the suite-locality invariant at `rules/context-management-scratch.md` §2. Host-natural public-artifact source files (a blog draft, a talk script, a poster source) honor the host's document conventions per `rules/host-discovery.md`. NEVER write the plan outside the suite folder or its discovered host-natural deliverable locations; NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location.

### File-Authoring Contract

Public-artifact documents authored at the host-natural location are subject to the host's discovered document-format and code-craft conventions per `rules/host-discovery.md`, `rules/code-craft-markdown.md`, and `rules/code-craft-conventions.md` (with the binding for the language used, where one exists). Every plan line traces to its source: the preprint announcement to the publish stage's reserved DOI, the archival deposit to the actual data and code locations the experiment and analysis stages recorded (R2, R8), the impact-tracking plan to the proposal's use and impact path (R10).

### Structured Inquiry on Ambiguity

When uncertain about the archival repository, the preprint server, the data/code-availability basis, an impact-tracking authority, or a public-artifact venue, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Host-approved conventions are discovered, not invented, per `rules/host-discovery.md`. Free-form prose questions as primary input are forbidden. NEVER fabricate an authoritative datum — an archival accession, a persistent identifier, an altmetric figure, or a repository name is discovered from the suite or inquired from the user, never guessed (R8, R10, and the authority-before-invention floor at `rules/authority-inquiry.md`).

## Output

| Artifact | Path | Purpose |
| -------- | ---- | ------- |
| Dissemination plan | `{suite}/_outputs/dissemination-plan.md` | The dissemination-and-impact record: preprint announcement + public-artifact plan + FAIR archival deposit record + reach/impact-tracking plan + registered-report stage-2 path + the readiness-checklist outcome, ready for the user to execute. |
| Public artifacts | host-natural (a blog draft, a talk script, a poster source) | Optional artifact drafts authored at the host-natural location, each restating the paper's claims. |
| Dissemination-requirement inventory | `{suite}/_inputs/dissemination-requirements.md` | Optional Phase 1 working file (the public-artifact, archival, and impact-tracking requirement list). |
| Handoff Manifest | `{suite}/_inputs/handoff-manifest.yml` | Closed at Phase 5 with `downstream: user dissemination (terminal)`, the per-identifier and per-claim verification attestation, and the readiness-checklist outcome. |

The `dissemination-plan.md` carries these sections: `## §1 Publication Recap & Preprint Announcement` (the `ready` package recap, the reserved DOI, the preprint server and timing); `## §2 FAIR Archival Deposit` (the repository, the persistent identifier, the access terms and any restriction basis; R8); `## §3 Public Artifacts` (the talk / poster / blog plan, each claim traced to the paper; for a talk, the intake, time budget, cut plan, and question and backup list; for a poster, the budgets, section-to-panel map, and dropped list; the figure-provenance table; the compiled-artifact outcome); `## §4 Altmetrics & Impact Tracking` (the reach-and-impact measurement plan traced to the use and impact path; R10); `## §5 Registered-Report Path & Revisions` (the stage-2 path, and the pointer to `/research-review --rebuttal` for any revision); `## §6 Identifier-Integrity Report` (the Phase 4 per-identifier resolution outcomes; R8); `## §7 Dissemination-Readiness Checklist` (the requirement × verdict table; the `ready` / `not-ready` verdict); `## §8 Validation Gate Outcome` (the Phase 5 gate attestation); `## §Bindings`.
