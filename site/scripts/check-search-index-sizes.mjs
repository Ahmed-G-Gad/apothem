// Check the search index of every language in the built site.
//
// The build writes one index per language to `dist/api/search/<locale>` (see
// `app/api/search/[locale]/route.ts`). GitHub Pages does not serve a file over 100 MB,
// and an index that is missing or too large turns search off for that language without
// an error. For each of the twelve languages this script checks that the index:
//
//   1. exists,
//   2. is not empty or cut short (it is larger than a small floor), and
//   3. is below the 100 MB limit.
//
// The Static Site workflow runs it after `npm run build`. It prints one line per
// language and exits 1 on a defect, which stops the deploy.
//
// Run it after a local `npm run build`:
//   node scripts/check-search-index-sizes.mjs
// It reads `dist`, or `out` when there is no `dist`. SEARCH_INDEX_DIR names another
// folder:
//   SEARCH_INDEX_DIR=out node scripts/check-search-index-sizes.mjs

import { existsSync, readFileSync, statSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

// `dist` and `out` are looked for in the site folder, whatever folder the script runs
// from. SEARCH_INDEX_DIR is used as given.
const SCRIPT_DIR = dirname(fileURLToPath(import.meta.url));
const SITE_ROOT = join(SCRIPT_DIR, '..');

/**
 * The size limit GitHub Pages sets per file, 100 MB. A file of this size or more is
 * answered with an error, so an index that reaches the limit exactly fails too.
 */
const GITHUB_PAGES_MAX_BYTES = 100 * 1024 * 1024;

/** The size below which an index counts as empty; a real one has several megabytes. */
const MIN_INDEX_BYTES = 1024;

/**
 * The languages that must have an index: `ROUTED_LOCALES` of `lib/i18n.ts`, written out
 * so this script needs no TypeScript loader. assertLocaleParity() compares the two.
 */
const EXPECTED_LOCALES = [
  'en',
  'es',
  'zh-cn',
  'pt-br',
  'fr',
  'de',
  'ja',
  'ko',
  'ru',
  'id',
  'hi',
  'ar',
];

/**
 * Throw when EXPECTED_LOCALES differs from `ROUTED_LOCALES` in `lib/i18n.ts`, so the
 * check cannot skip a language the site has.
 */
function assertLocaleParity() {
  const src = readFileSync(new URL('../lib/i18n.ts', import.meta.url), 'utf8');
  const match = src.match(
    /export const ROUTED_LOCALES[^=]*=\s*\[([^\]]*)\]/,
  );
  if (!match) {
    throw new Error(
      'check-search-index-sizes: could not parse ROUTED_LOCALES from lib/i18n.ts',
    );
  }
  const routed = [...match[1].matchAll(/'([^']+)'/g)].map((m) => m[1]);
  const expectedSet = new Set(EXPECTED_LOCALES);
  const routedSet = new Set(routed);
  const missing = routed.filter((l) => !expectedSet.has(l));
  const extra = EXPECTED_LOCALES.filter((l) => !routedSet.has(l));
  if (missing.length || extra.length) {
    throw new Error(
      'check-search-index-sizes: routed-locale set drifted from lib/i18n.ts. ' +
        `In i18n but not in this script: [${missing.join(', ')}]. ` +
        `In this script but not in i18n: [${extra.join(', ')}].`,
    );
  }
}

/** Resolve the build-output directory to scan (`dist` preferred, then `out`). */
function resolveBuildDir() {
  const override = process.env.SEARCH_INDEX_DIR;
  if (override) return override;
  const dist = join(SITE_ROOT, 'dist');
  const out = join(SITE_ROOT, 'out');
  if (existsSync(dist)) return dist;
  if (existsSync(out)) return out;
  return dist;
}

// A size in MiB, to two decimals.
function formatMiB(bytes) {
  return `${(bytes / 1024 / 1024).toFixed(2)} MiB`;
}

// Compare every locale's index with its size limit; exit 1 on a miss.
function main() {
  assertLocaleParity();

  const buildDir = resolveBuildDir();
  const searchDir = join(buildDir, 'api', 'search');

  if (!existsSync(searchDir)) {
    console.error(
      `FAIL: search-index directory '${searchDir}' does not exist. ` +
        'Run `npm run build` first, or set SEARCH_INDEX_DIR to the build output.',
    );
    process.exit(1);
  }

  const failures = [];
  const report = [];

  for (const locale of EXPECTED_LOCALES) {
    // The route handler emits each index as an extensionless file named by the
    // locale path segment (`dist/api/search/en`, `.../zh-cn`, …).
    const file = join(searchDir, locale);
    if (!existsSync(file)) {
      failures.push(`MISSING  ${locale}: no index emitted at '${file}'`);
      report.push(`  ${locale.padEnd(6)}  MISSING`);
      continue;
    }
    const { size } = statSync(file);
    if (size < MIN_INDEX_BYTES) {
      failures.push(
        `EMPTY    ${locale}: index '${file}' is ${size} B ` +
          `(< ${MIN_INDEX_BYTES} B floor — build likely produced an empty index)`,
      );
      report.push(`  ${locale.padEnd(6)}  ${formatMiB(size)}  EMPTY`);
      continue;
    }
    if (size >= GITHUB_PAGES_MAX_BYTES) {
      failures.push(
        `OVERSIZE ${locale}: index '${file}' is ${formatMiB(size)} ` +
          `(>= GitHub Pages 100 MiB per-file limit — CDN will refuse to serve it)`,
      );
      report.push(`  ${locale.padEnd(6)}  ${formatMiB(size)}  OVERSIZE`);
      continue;
    }
    report.push(`  ${locale.padEnd(6)}  ${formatMiB(size)}  ok`);
  }

  console.log(`Per-locale search indices under '${searchDir}':`);
  console.log(report.join('\n'));

  if (failures.length) {
    console.error('\nFAIL: search-index check found violations:');
    for (const f of failures) console.error(`  - ${f}`);
    process.exit(1);
  }

  console.log(
    `\nPASS: all ${EXPECTED_LOCALES.length} per-locale search indices present, ` +
      'non-empty, and under the 100 MiB GitHub Pages limit.',
  );
}

main();
