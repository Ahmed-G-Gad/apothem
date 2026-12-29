# Authorship and Declarations

Reference for the [`document-authoring`](../SKILL.md) skill, read by `manuscript-architect`
in its Contribution and Dossier modes, by `/research-publish`, and by the reviewers who
check what a paper declares. It holds who counts as an author, how contributions and tool
use are disclosed, the declarations a submission carries, and the documents that travel
with it. Which reporting standard fits a study is in
`skills/research-suite/references/reporting-standards.md`.

## Contents

- [Who Is an Author](#who-is-an-author)
- [Contributor Roles](#contributor-roles)
- [Disclosing AI Tools](#disclosing-ai-tools)
- [Declarations](#declarations)
- [Data, Code and Registration](#data-code-and-registration)
- [Title, Abstract and Keywords](#title-abstract-and-keywords)
- [Submission Documents](#submission-documents)
- [Overlap With Earlier Work](#overlap-with-earlier-work)
- [Checking That a Rule Is Current](#checking-that-a-rule-is-current)

## Who Is an Author

An author meets all four criteria of the International Committee of Medical Journal
Editors (ICMJE):

1. A substantial contribution to the conception or design, or to acquiring, analyzing or
   interpreting the data.
2. Drafting the work, or revising it critically for important intellectual content.
3. Final approval of the version to be published.
4. Accountability for all aspects of the work.

Someone who meets fewer than four is thanked in the Acknowledgments. Funding, supervision
or resources alone never qualify. Refuse gift authorship (a name that did not contribute),
ghost authorship (a contributor who is not named) and honorary authorship (a name added
for standing). A field with its own convention, such as alphabetical order in mathematics,
keeps the convention and the same four tests.

## Contributor Roles

CRediT (ANSI/NISO Z39.104-2022) names fourteen roles: Conceptualization; Data curation;
Formal analysis; Funding acquisition; Investigation; Methodology; Project administration;
Resources; Software; Supervision; Validation; Visualization; Writing, original draft; and
Writing, review and editing.

A role describes work and does not confer authorship. Report the roles, then check each
named person against the four criteria:

| Person | CRediT roles | Contribution | Drafting or revision | Approval | Accountability | Placement |
| ------ | ------------ | ------------ | -------------------- | -------- | -------------- | --------- |
| Initials | Roles as supplied | yes or no | yes or no | yes or no | yes or no | Author or Acknowledgments |

An unknown cell is asked for, never assumed. In a multi-file project the statement goes to
`backmatter/author_contributions.tex`.

## Disclosing AI Tools

An AI tool cannot be an author, approve a version or be accountable. Its output is never
cited as a primary source. The human authors stay fully responsible.

| Use | Where it is disclosed |
| --- | --------------------- |
| Writing or editing help | Acknowledgments, and the cover letter |
| Collecting or analyzing data, or making a figure | Methods, with tool, version and use |

"During preparation of this work the authors used <tool> for <use>. The authors reviewed
and edited the output and take full responsibility for the content."

Open the outlet's current policy before submission, because these policies differ and
change. Some outlets forbid generated images outright.

## Declarations

Draft these from what the authors supply, into `backmatter/declarations.tex` where the
project has one. A missing item becomes a visible placeholder and a question.

- Ethics approval, with the body and the protocol number, or the exemption and its reason.
- Informed consent, and the data-protection regime that applies.
- The registration identifier, and biosafety approval where relevant.
- Funding, with grant numbers exactly as provided, and the funder's role.
- Competing interests, for every author.
- Prior presentation, preprints and related submissions.

## Data, Code and Registration

- **Data availability:** a statement aligned with the FAIR principles (findable,
  accessible, interoperable, reusable) that names the repository, links the identifier and
  states any restriction with the route to access. "Available on request" states who
  decides and on what terms.
- **Code availability:** the repository link, the version or archived release, the
  dependency manifest, and the captured environment.
- **Registration:** OSF, ClinicalTrials.gov or another WHO ICTRP registry, or PROSPERO for
  a review.
- **Preprints:** bioRxiv, medRxiv, arXiv, ChemRxiv, PsyArXiv or SSRN, by field and scope.
- **Repositories:** Zenodo, Dryad or Figshare for general data; GenBank and SRA, GEO,
  PRIDE, OpenNeuro or ICPSR by type; re3data and FAIRsharing to find others.
- **Identity:** ORCID links as supplied.

Encourage registration and persistent identifiers. Never write an identifier that nobody
supplied or resolved.

## Title, Abstract and Keywords

- **Title:** declarative, searchable, and inside the outlet's cap.
- **Abstract:** stands alone. Every acronym is defined again, there are no citations or
  cross-references, key numbers and units stay readable, and the structure follows the
  outlet.
- **Keywords:** five to eight that complement the title, from a controlled vocabulary such
  as MeSH where one exists.
- **Highlights:** three to five single sentences under the cap.
- **Plain-language summary:** the question, the finding, and why it matters.
- **Significance statement:** what changes for the field, in the outlet's length.

## Submission Documents

Each one is a separate file, calibrated to the outlet, and each compiles by itself.

- **Cover letter**, five elements in this order: the advance over prior work; the fit with
  the scope; originality and no duplicate submission; suggested and excluded reviewers,
  with a reason each; and the declarations (funding, competing interests, prior
  presentation, AI use). No reviewer, grant or venue is invented.
- **Response to reviewers and summary of changes**, per
  `skills/research-suite/references/rebuttal-and-recovery.md`.
- **Internal review file**, the most serious finding first, for the authors only.
- **Data and code availability**, whose authoritative copy is the submission file. The
  declarations mirror it.
- Highlights, plain-language summary and significance statement when the outlet asks.

## Overlap With Earlier Work

Flag suspected overlap with prior work, the authors' own included. Recommend a paraphrase,
or a disclosure that names the earlier work, its relationship to this one and what is new
here, before a reviewer finds it.

## Checking That a Rule Is Current

Checklist versions, authorship wording, disclosure policy, licenses and outlet limits can
change. With web access, open the governing body's page, quote it and cite it with the
date. Without it, say "I cannot confirm this", name the body, and assert nothing specific.

| Subject | Governing source |
| ------- | ---------------- |
| Format, structure, length, submission steps | The outlet's current author instructions |
| Authorship, disclosure, tool use | ICMJE Recommendations; COPE |
| Contributor roles | NISO, CRediT |
| Identifiers that resolve | DOI Foundation, Crossref, DataCite, ORCID |
| Citing data | FORCE11 data citation principles |
| Citation style | The style's owner: APA, Chicago, AMA, IEEE, ICMJE |
| License text | The issuer, for example Creative Commons |

The ICMJE Recommendations were last found updated in January 2026, with a separate section
on AI in publishing (checked 2026-12-27).
