# Submission Readiness

Reference surface for the [`research-suite`](../SKILL.md) skill. Houses the
check a deliverable passes before it goes to a target venue or audience: a
journal, a conference, a book or chapter editor, a thesis committee, a funder,
a client or an internal review board. `/research-publish` runs it as its gate;
`/research-review` reuses its items as a rubric. Loads selectively, beside
`SKILL.md`, so the router's entry-point stays tight.

This surface adds operational detail to existing rigor mandates (R4, R6, R8, R9
and R10); it introduces no new R-mandate, and R1–R10 stays a closed set of ten.
"Venue" below means whoever receives the deliverable; "deliverable" means the
paper, chapter, thesis, proposal or report.

## Before the check

Fetch the venue's live author guidelines, review form and policies (article
types, length, format, data and code policy, AI-use policy, ethics and
disclosure requirements) and record the address and the date read. When they
cannot be fetched, use the closest generic shape in
[`venue-profiles.md`](venue-profiles.md), say so in the report, and ask the user
for the guidelines. Never state a venue's criteria from memory. Read them again
close to the submission date, because they change.

Run the items in three passes, in order: **fit** (items 1 to 3), **trust**
(items 4 to 11 and 14) and **package** (items 12, 13, 16 and 17); item 15 holds
throughout. Formatting cannot fix a mismatch with the venue, and better wording
cannot fix an unsupported claim, so a failure in an earlier pass is fixed before
later passes are polished.

Many venues now screen a submission automatically before any reviewer sees it:
missing statements, references that do not resolve or are retracted, text
similarity, scope match and machine-written text. The checklist covers each of
these. Meet them by making the deliverable complete, sourced and disclosed,
never by rewording to avoid a detector.

## Checklist

1. **Decision defined.** The check ends in exactly one of: **submit now**, **revise first**, or **retarget**, with the reason.
2. **Fit, with a backup.** Read recent work the venue published and compare the question, design, evidence bar and audience. Confirm the article or submission type. Name a backup venue and why it fits. When choosing between candidates, compare who the result matters to (one field or several), how large the advance is against each venue's stated criteria, whether the broader claim is visible on the first page, and whether the evidence can carry it; acceptance rates, decision times and citation measures are context, never the deciding reason. Plan the order of venues in advance rather than after a rejection.
3. **First-page test.** The title, abstract, first figure or table, and the last paragraph of the introduction make the contribution and the fit obvious. A strong researcher one field away can say what changed and why it matters after reading only those.
4. **Claim trace.** Each claim in the abstract maps to a specific result, proof or source in the body. Verbs match the design: associational wording for associational evidence, causal wording only for designs that support it, "suggests" only where the hedge is earned. The discussion and any cover letter do not outrun the evidence: compare the verbs in the results with those in the discussion and the abstract, and correct each one that grew stronger on the way. A claim covers only the sites, seasons, strains, populations, datasets or instances that were studied, or says plainly that it extrapolates.
5. **Novelty.** The one-sentence contribution and the decision from [`novelty-check.md`](novelty-check.md) are present, and no "first" is unsupported.
6. **Methods a reader can audit.** A reader can judge the sample or corpus, inclusion rules, controls or comparisons, masking where it applies, analysis choices and how to reproduce the work (R2). Procedures give their values: a sentence such as "standard settings were used" is replaced by the settings, the versions and the stopping or convergence criteria.
7. **Statistics, where the work has them.** The method suits each primary outcome and matches how units were assigned or sampled (see [`analysis-discipline.md`](analysis-discipline.md)), and secondary analyses are labelled; missing data and multiple comparisons are handled; subgroup claims stay modest; counts agree across text, tables and figures; uncertainty is shown; statistical significance is kept apart from practical importance. Formal work checks instead that every theorem's assumptions are stated and every proof step is justified.
8. **Figures.** Each figure supports one claim, names its comparisons, and has a legend that stands alone; image adjustments are disclosed and raw data kept; prediction work shows its data splits, external checks and failure cases; format, resolution and permissions meet the venue's rules (see [`figure-integrity.md`](figure-integrity.md)). Every panel is discussed in the text or removed; figures agree with the text and with each other; the main result is in the main text, not only in the supplement; the source of every image and plot is recorded.
9. **Reporting and ethics.** The reporting standard recorded in the discipline profile (R9), the ethics and approval statements (R6), data, code and material availability (R8), and any registration are complete. Registered work is read against its registration line by line, and every change since is stated with its reason. A review that searched the literature gives the date of the last search and repeats the search when it has gone stale by the submission date.
10. **Citations.** Every reference passes the five-way check in `agents/citation-auditor.md`, and the closest recent comparator is cited. Check each cited work for retraction, correction or an expression of concern; cite the original rather than a correction or a review of it; replace a preprint with its published version where one exists and has changed. A reference list that any tool helped produce is checked in full, and every citation attached to a main result, sample size or effect direction is checked against the source's text, not only for existence.
11. **Overlap and reuse.** Reused data or reused interpretation counts as duplication and needs disclosure; reused wording is fixed by rewriting and citing. Results and discussion are the sensitive sections. Earlier methods are cited and summarised rather than copied. Related deliverables under review elsewhere are disclosed. Rights on reused text and figures are checked. A similarity score is only a screen.
12. **Cover letter or statement.** It carries the title, the submission type, the specific supported contribution with its main limitation, the fit argument, the declarations and contacts. It leaves out praise for the venue, a repeat of the abstract, claims beyond the evidence, and numbers not in the deliverable. Declarations are verified before signing, and template leftovers are removed.
13. **AI-use and file hygiene.** The venue's AI-use policy is checked, and a human-authored statement of any tool use is written where the policy asks for one (the user writes and signs it), naming the tool and version, what it did and how its output was checked, placed where this venue asks. Tools are never listed as authors. Images that stand for data are never generated or altered by such tools. A statement written for one venue is rewritten, not reused, when the deliverable moves to another. Hidden text, tracked changes, comments and document metadata are cleaned from every file before the package is shared with any tool or person.
14. **Reviewer-risk pass.** Write down the most likely first objection and answer it in the deliverable. Close the one missing experiment, control, source or proof step that fixes the most visible gap.
15. **Do not polish sound science for looks.** When the risks are scientific, fix the science; language editing does not repair a missing control.
16. **Authorship and credit.** Who qualifies as an author is settled before the order. Each author's contribution roles are recorded in the scheme the venue or discipline profile names; the corresponding author, any equal-contribution note and, for a cross-field team, the ordering convention are stated; every author has approved the final version. Names, affiliations and roles come from the user and are never invented (R6).
17. **Package against the live requirements.** For the chosen submission type: length and display-item limits, title, abstract and keyword rules, required sections, file formats and template, figure resolution and type, supplementary files and their labels, permissions for reused material, and every declaration. The answers typed into the submission form match the deliverable. Run the venue's own upload check where it has one. A late fix is carried through every place that repeats it: abstract, figures, supplement, data statement and cover letter.

**An outside reader before submission.** When the user wants an independent read, brief the reader with the deliverable type, the two or three open questions, and what to return: an assessment of the central claim and ranked concerns tied to locations, each with the evidence that would settle it. Check for conflicts of interest and agree confidentiality in writing before sharing an unpublished draft. Judge the feedback against the brief; a private reader does not stand in for the venue's review.

## The submission system

Most venues take a submission through a web system with its own forms. The system, its steps and its limits differ by venue and change, so read the venue's own instructions for it, and record the address and the date read. Never state a system's steps from memory. The user signs in, types the declarations and submits; this check prepares what they will need.

1. **Name the system.** Find which system the venue uses from the venue's own submission page, and its author guide. Never follow a submission link from an email or a third-party page.
2. **Accounts and identifiers.** List what each author needs before the day: an account, a researcher identifier the venue asks for, a confirmed email address, an institution name spelled the way the system lists it. Creating an account is the author's own step.
3. **Text typed into the form.** Prepare as plain text, within each field's limit: title, short title, abstract, keywords or subject codes, highlights or a significance statement, cover letter, funding with grant numbers, declarations, data and code statements, suggested and opposed reviewers with the reason and their institutional contacts. Special characters and equations often break in form fields; check them after pasting. The form's answers match the deliverable's text.
4. **Files and item types.** Prepare a list of the files in upload order, each with the item type the system names (manuscript, title page, figure, table, supplement, source file), its format and its size limit. For an anonymous review, the title page and any identifying file go under the item types reviewers do not see.
5. **Built proof.** When the system builds one file from the uploads, open that file and read it in full before approving it: every page present, figures legible and in order, fonts and equations intact, no missing reference, no identity left in an anonymous submission. A source upload that fails to build is fixed from the system's own log.
6. **Co-author confirmation.** Note whether co-authors must confirm by email, by when, and what happens when one does not. Every author has approved the version uploaded.
7. **Save, then submit.** Know which step is final. Leave time before the deadline, and check its time zone. Keep the submission number, the confirmation and the exact files submitted.
8. **After submitting.** Read how the venue wants a revision (a response letter, a marked and a clean copy, new versions of changed files only, the same submission number), what each status means in the venue's own words, whom to ask when a status does not move, and how to withdraw properly before sending the work anywhere else.

## Score

Score each component out of its weight and report every component, not only the
total. The weights come from the `research.readiness_weights` setting; the
defaults below apply when it is unset, and a venue profile may override them.

| Component | Checklist items | Default weight |
|---|---|---|
| Fit | 2, 3 | 20 |
| Claim support | 4, 7 | 20 |
| Methods | 6 | 15 |
| Figures | 8 | 15 |
| Citations and novelty | 5, 10 | 10 |
| Reporting and files | 9, 11, 12, 13, 16, 17 | 10 |
| Reviewer risk | 14 | 10 |

The total maps to an action through the `research.readiness_bands` setting
(defaults: 90 and above, ready; 75 to 89, fix the top risks first; 60 to 74,
revise or retarget; below 60, diagnose before any more writing). A band never
overrides a blocking item: a fabricated number, an unacknowledged retracted
source, a missing required ethics statement, an unsigned declaration or an author
who has not approved the deliverable blocks
submission at any score.

## Output

`{suite}/_outputs/publication-record.md` (inside a suite) or the review report
(for `/research-review`) carries: the venue and the guideline source with its
date, the decision, each checklist item as pass, fail or not applicable with its
evidence, the component scores and the band, and the blocking items.

## Bindings

- **Drives →** ● The readiness gate in `/research-publish`. ● The readiness rubric `/research-review` applies before its submit / revise / retarget decision.
- **Satisfies →** ● The [`research-suite`](../SKILL.md) skill's reference-surface obligation (submission readiness loads selectively, beside the router).
- **Established by ↑** ● [`research-suite/SKILL.md`](../SKILL.md) (the knowledge surface this reference extends). ● [`references/rigor-mandates.md`](rigor-mandates.md) (R4, R6, R8, R9 and R10, which this surface operationalizes).
- **Cross-bound with ↔** ↔ [`references/venue-profiles.md`](venue-profiles.md) (generic shapes and their weight overrides). ↔ [`references/novelty-check.md`](novelty-check.md) (item 5). ↔ [`references/figure-integrity.md`](figure-integrity.md) (item 8). ↔ [`references/rebuttal-and-recovery.md`](rebuttal-and-recovery.md) (what happens after the decision). ↔ `agents/citation-auditor.md` (item 10).
