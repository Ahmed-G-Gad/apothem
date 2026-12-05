<!-- SPDX-License-Identifier: MIT -->

<!-- REUSE-IgnoreStart -->
# Site build & guard scripts

Node build-and-guard scripts for the documentation site. Each is an `.mjs` file
anchored to its own location (`SCRIPT_DIR`) so
it resolves the same tree regardless of the working directory it is invoked from.
Most use only Node built-ins. `cut-at-word.mjs`, `update-reference-inventory.mjs`
and `github-slugger-table.mjs` also need the packages that `npm ci` installs.
it resolves the same tree regardless of the working directory it is invoked from.
Run any of them from `site/`.

## Scripts

- **`update-reference-inventory.mjs`** — source-generates the reference pages
  under `content/docs/reference/` from the Python package's public surface, plus
  the generated blocks on `architecture/source-layout.mdx` (top-level CLI
  commands), `conformity-gate/index.mdx` (validator table) and
  `pipeline/index.mdx` (command index), a page under `pipeline/` for every
  shipped command without a hand-written one, and the `pipeline/meta.json` nav in
  English and every locale. Each generated-reference block is also written
  into the copy of its page under every `content/docs/<locale>/` root that
  carries the same markers, so a translated page never keeps an older block;
  the translation `sourceHash` leaves those blocks out, so that never marks a
  translation stale. Runs as the `predev` and `prebuild` npm hooks; a dirty
  `git status` under `content/docs/` after a build signals a missed
  regeneration (the CI docs-reference-sync drift gate enforces it). Do not
  hand-edit the generated pages or blocks.
- **`cut-at-word.mjs`** — `cutAtWord`, which shortens the excerpts in the
  generated reference tables on a word boundary. It parses the text as GFM
  Markdown, counts only the characters the page shows, and keeps or drops
  whole inline nodes at the cut, so no code span, emphasis, bold,
  strikethrough or link is left open (a link the cut lands in keeps its label
  as plain text). It steps back to an earlier word boundary rather than end a
  cell inside an open parenthesis; it cuts inside one only when every earlier
  word boundary is inside it too (the excerpt opens with the parenthesis).
  Each cut is parsed again and checked before it is used; when no cut passes,
  the shown text is cut at a word boundary and written as escaped plain text
  ending in " …", within the limit counted in characters shown (at least one
  character is kept, so a limit under 3 can be passed). The Markdown packages it imports are
  declared in `package.json`, so `npm ci` installs them; the generator stops
  with that fix named when they are missing.
  Covered by `cut-at-word.test.mjs` under `npm test`, which also cuts every
  excerpt source that `update-reference-inventory.mjs` exports through
  `cutInputs()` (the script writes pages only when run directly).
- **`build-llms-txt.mjs`** — walks `content/docs/**` and emits the English-only
  `public/llms.txt` (compact index) and `public/llms-full.txt` (concatenated
  bodies). Runs in `prebuild`. `assertLocaleParity()` fails the build if its
  hard-coded locale set drifts from `lib/i18n.ts`, so a newly-routed locale
  cannot leak its translated pages into the English artifacts.
- **`author-ia.mjs`** — authors the Fumadocs `meta.json` information-architecture
  files (section ordering), except `pipeline/meta.json`, which
  `update-reference-inventory.mjs` generates. It writes the English metas and
  every locale's metas: a locale meta keeps its translated `title` and group
  labels and takes its page order from the English list, so each locale
  sidebar lists the same pages in the same order. Carries `assertNoDrift`, which
  fails if a live doc page is missing from a curated list; the 404 page is the
  one root page left out of the sidebar on purpose. Run `node scripts/author-ia.mjs` to
  regenerate the metas, or `--check` (the `ia:check` npm script, run by CI) to
  run the drift guards read-only without rewriting; the check also fails when
  any meta it owns, English or locale, differs from what it would write. The
  locale folders come from `ROUTED_LOCALES` in `lib/i18n.ts`. A locale meta that
  does not parse, or whose number of sidebar group labels differs from the
  English list, stops the run with the file named, so translated labels are
  never overwritten with English.
- **`check-built-docs.mjs`** — checks the built docs pages after a build
  (`check:built-docs` npm script, run by CI): every sidebar section opens and
  closes from a button that carries `aria-expanded` and `aria-controls`, each
  button's `aria-controls` and `aria-labelledby` name elements on the page, a
  list's `hidden` attribute and its button's `aria-expanded` match the list's
  open or closed state, no sidebar link holds the open/close icon, and no page
  shows a literal `**` or backtick outside code. Exits 1 with every defect,
  grouped by kind.
- **`check-search-index-sizes.mjs`** — guards the per-locale static search-index
  sizes in the built output. Re-derives `ROUTED_LOCALES` from `lib/i18n.ts` via
  `assertLocaleParity()` and fails on drift. Runs after a build
  (`check:search-index` npm script).
- **`export-to-dist.mjs`** — the `postbuild` step: renames Next's `out/` static
  export to `dist/`, the served tree the Pages publish pipeline deploys, baking
  the correct per-locale `lang`/`dir` into each locale's HTML, then writes the
  moved-page and trailing-slash redirect stubs.
- **`moved-page-redirects.mjs`** — writes a redirect stub at the URL of each
  removed docs page listed in `MOVED_PAGES`, in English and every locale, to
  the page that replaces it. Covered by `moved-page-redirects.test.mjs` under
  `npm test`.
- **`github-slugger-table.mjs`** — writes `../scripts/dev/github-slugger-removed.txt`,
  the code points github-slugger removes from a heading, read from the installed
  package. Every heading id on the site comes from github-slugger, and the Python
  anchor guard (`scripts/dev/check_site_anchor_links.py`) makes the same ids; it
  runs in a CI job with no `node_modules`, so it reads this table instead of the
  package. `--check` exits 1 when the committed table differs from the installed
  package. `github-slugger-table.test.mjs` runs that check under `npm test`.
- **`translation-sources.mjs`** — reports, per locale, which translated pages
  are current, stale (the English page changed since the translation) or
  unrecorded, and exits 1 only when a locale page records no `sourceHash` or has
  no English page. `--stamp <locale>/<path>` records the current English hash
  after a translation is refreshed; `--seed` recovers missing hashes from git
  history (needs a full clone). Run as `npm run translations`.
- **`trailing-slash-redirects.mjs`** — writes `<page>/index.html` redirect stubs
  so `/docs/install/` reaches `/docs/install` instead of a static-host 404. Each
  stub names the canonical URL, is marked noindex, and keeps the query string and
  fragment. Unit-tested by `trailing-slash-redirects.test.mjs` (run by `npm test`).

## Working in this folder

New `.mjs` files begin with the `// SPDX-License-Identifier: MIT` header. A
script that hard-codes a locale set MUST assert parity against `lib/i18n.ts`
rather than duplicating it silently — follow the `assertLocaleParity()` pattern
the sibling scripts use so a locale added to the i18n cohort fails the build here
instead of silently skewing an artifact.
<!-- REUSE-IgnoreEnd -->
