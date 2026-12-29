# Typeset Document Structure

Reference for the [`document-authoring`](../SKILL.md) skill, step 3. It describes a file layout for a long LaTeX document. When the project already has a template or a layout, follow that instead and use this only to fill gaps. The preambles for an article, a thesis and a book, with load order, cross-references and the compile audit, are in [latex-build.md](latex-build.md).

## Contents

- [Folder layout](#folder-layout)
- [Main file](#main-file)
- [Preamble](#preamble)
- [Macros file](#macros-file)
- [Chapters and appendices](#chapters-and-appendices)
- [Supplements](#supplements)
- [Authorship and metadata](#authorship-and-metadata)
- [Building and looking](#building-and-looking)
- [Publishing](#publishing)

## Folder layout

```text
<document>/
  sources/
    references.<bibliography format>
    figures/          figure sources and rendered images
    data/             data behind tables and charts
  drafts/
    main.tex
    preamble.tex
    macros.tex
    metadata.tex
    chapters/
      01-introduction.tex
      02-<topic>.tex
    appendices/
      a-<topic>.tex
    supplement/
      main.tex        the supplement's own main file
      s1-<topic>.tex
  published/          approved builds only, one per version
```

Build outputs and auxiliary files stay out of version control; only `published/` holds a built file, and only after approval.

## Main file

`main.tex` holds no prose. It loads the preamble, the macros, and the metadata, then includes each chapter and appendix in order, then prints the bibliography and any index. Reordering or dropping a chapter is a one-line change here.

## Preamble

`preamble.tex` holds the document class options, packages, page geometry, fonts, the bibliography setup, and cross-reference settings. Each package carries a one-line comment saying why it is there. Packages that conflict are not loaded together; when two do the same job, keep one.

## Macros file

`macros.tex` holds every custom command: notation for symbols used throughout, units, and repeated phrases such as a method's name. Defining notation once keeps it consistent; changing it is one edit. Each macro carries a comment with its meaning and an example of use.

## Chapters and appendices

- One file per chapter, named with a two-digit order prefix and the topic.
- Each chapter starts with its label, so cross-references survive reordering.
- Labels follow one scheme: `chap:`, `sec:`, `fig:`, `tab:`, `eq:`, `app:` prefixes and a short topic.
- Long proofs, full derivations, extra tables, and questionnaires go to appendices, each in its own file, referenced from the chapter that needs them.

## Supplements

Supplementary material that a publisher takes as a separate file is its own document, not an appendix. It lives in `supplement/` with its own `main.tex`, which loads the same `preamble.tex`, `macros.tex` and `metadata.tex` as the main document, so notation, fonts and authorship cannot drift apart.

- **Own numbering.** Prefix the counters for sections, figures, tables, equations and pages (`S1`, `Figure S1`, `Table S1`), set once in the supplement's main file.
- **Cross-references.** The two documents point at each other by label where the build supports external references, and both are built in the order that needs. Where the publisher builds the files separately, write the target's number out and check each one after the last build.
- **No repeated content.** The supplement extends the main text; it does not restate it. A result the main claim needs stays in the main document.
- **Own bibliography** only when the publisher asks for one; otherwise the supplement cites from the same source file.
- **Same anonymity.** When the main document is anonymous, the supplement and its file metadata are too.

## Authorship and metadata

`metadata.tex` is the single place for the title, the authors with their affiliations and identifiers, the date, keywords, funding, and the document properties written into the built file. Title pages, headers, and built-file properties all read from it, so a name or an affiliation is never spelled two ways.

## Building and looking

Build with the engine and bibliography tool the source requires, detected as in the skill's step 5. Then open the built file and look at it: the title page, the contents, every figure and table at its placed size, equations, and the bibliography. Check that fonts are embedded and that no line overruns the margin. A build that succeeded but looks wrong is not done.

## Publishing

Publishing is a separate step. After the user approves a build, copy it to `published/` under a name that carries the version or date, and record which source revision produced it. Never edit a file in `published/`; a correction is a new build.
