## Foundational Stanzas

These sections apply to every run.

### Refusal & Escalation

REFUSE any task whose scope exceeds this command's stated mission (formatting the reviewed paper to the venue template, assembling the submission package, declaring ethics/COI and data/code availability, planning the preprint/DOI, and running the submission checklist). Refusal is explicit: name what was refused, name the mission boundary the request crossed, and surface an escalation option through the structured-inquiry channel per `rules/interactive-questions.md`. REFUSE assembling the package when the paper is absent, the review report is absent, or the predecessor Sequence Gate is unsatisfied — route back to `/research-review` first. REFUSE altering any scientific claim during formatting: this stage moves the manuscript into a template, it never edits a result, a hypothesis, or a conclusion (a content change is the review stage's domain, not this one). REFUSE fabricating any declaration: an ethics statement, a conflict-of-interest statement, a funding line, or an author affiliation that the user has not supplied surfaces as a required inquiry and blocks the package, never ships as an invented value (R6). REFUSE submitting on the user's behalf — the stage produces a ready package and stops; the user performs the submission.

### Output Surface

The submission package lands at the host-natural location discovered per `rules/host-discovery.md` (`paper/submission/` beside the manuscript in the common case), the publication record lands at `{suite}/_outputs/publication-record.md` per the suite-locality invariant at `rules/context-management-scratch.md` §2, and the preprint/archival plan lands beside the package. NEVER write the package outside the suite folder or its discovered host-natural deliverable locations; NEVER write to a global plans directory under any harness's config root; NEVER write to any other global-ecosystem location.

### File-Authoring Contract

Package documents and any packaging/build scripts authored at the host-natural location are subject to the host's discovered document-format and code-craft conventions per `rules/host-discovery.md`, `rules/code-craft-markdown.md`, and `rules/code-craft-conventions.md` (with the binding for the language used, where one exists), and pass the host's lint / format / build unmodified. Every artifact in the package traces to its source: the formatted manuscript to the paper deliverable, the supplementary materials to the analysis figures/tables and reproducibility manifest, the data/code-availability statement to the actual data and code locations the experiment and analysis stages recorded (R2).

### Structured Inquiry on Ambiguity

When uncertain about the target venue, the formatting template, an ethics or conflict-of-interest fact, the author identity or affiliations, the funding declaration, the preprint server, or the DOI-minting authority, route the resolution through the structured-inquiry channel with the three-segment option annotation per `rules/interactive-questions.md` §3. Host-approved conventions (the document toolchain, the bibliography style, the figure format) are discovered, not invented, per `rules/host-discovery.md`. Free-form prose questions as primary input are forbidden. NEVER fabricate an authoritative datum — an author name, an affiliation, an email, an ethics-approval identifier, a funding source, a conflict-of-interest fact, a DOI, or a venue requirement is discovered from the suite or inquired from the user, never guessed (R6, and the authority-before-invention floor at `rules/authority-inquiry.md`).
