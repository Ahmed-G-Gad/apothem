// The alternate-language (hreflang) links of a page.
//
// Next.js renders the `alternates.languages` map as
// `<link rel="alternate" hreflang="…" href="…">` tags in the page's `<head>`. A
// language is in the map only when it has its own translation of the page under
// `content/docs/<locale>/`. A page that falls back to English is left out, so search
// engines are not sent to an English text under another language's address
// (src/apothem/rules/i18n-discipline.md).
//
// English and `x-default` are always in the map, both at the address without a
// prefix. A page and its translations carry the same set, because it is built from
// the path without its language prefix.

import {
  SITE_URL,
  DEFAULT_LOCALE,
  COHORT_LOCALES,
  ROUTED_NON_DEFAULT_LOCALES,
  type CohortLocale,
} from '@/lib/i18n';
import { authoredSlugs } from '@/lib/translated-pages';

/**
 * Per-locale set of locale-agnostic docs paths that have an authored
 * translation. Computed once from the filesystem at module load (build time).
 * A path here is the `/docs/...` form with no locale prefix, e.g.
 * `/docs/install/quickstart` or `/docs` (the docs index).
 */
const TRANSLATED_PATHS: Record<string, Set<string>> = Object.fromEntries(
  ROUTED_NON_DEFAULT_LOCALES.map((lang) => {
    const paths = new Set<string>();
    for (const slug of authoredSlugs(lang)) {
      paths.add(slug.length === 0 ? '/docs' : `/docs/${slug.join('/')}`);
    }
    return [lang, paths];
  }),
);

/** Strip a leading routed-locale segment, yielding the locale-agnostic path. */
function localeAgnosticPath(pathname: string): string {
  const segments = pathname.split('/').filter((s) => s.length > 0);
  const first = segments[0];
  if (
    first &&
    first !== DEFAULT_LOCALE &&
    ROUTED_NON_DEFAULT_LOCALES.includes(first)
  ) {
    segments.shift();
  }
  const joined = `/${segments.join('/')}`;
  return joined === '/' ? '/' : joined.replace(/\/$/, '');
}

/**
 * Build the absolute URL for a locale's version of a locale-agnostic path.
 *
 * The source locale (English) is served at the site root with no prefix; every
 * other locale is served under its kebab-cased path segment.
 */
function localeUrl(locale: CohortLocale, agnosticPath: string): string {
  const normalized = agnosticPath === '/' ? '' : agnosticPath;
  if (locale.code === DEFAULT_LOCALE) {
    return `${SITE_URL}${normalized || '/'}`;
  }
  return `${SITE_URL}/${locale.path}${normalized}`;
}

/**
 * Whether `locale` has its own translation of a path without a language prefix.
 *
 * Looks the language up by its path segment (`zh-cn`), the name of its content folder
 * and its `TRANSLATED_PATHS` key, not by its BCP-47 `code` (`zh-CN`).
 */
function hasTranslation(locale: CohortLocale, agnosticPath: string): boolean {
  if (locale.code === DEFAULT_LOCALE) return true; // English is the source.
  // Every routed language has a landing page (app/[lang]/page.tsx). Only the docs
  // pages are looked up in TRANSLATED_PATHS.
  if (agnosticPath === '/') return ROUTED_NON_DEFAULT_LOCALES.includes(locale.path);
  return TRANSLATED_PATHS[locale.path]?.has(agnosticPath) ?? false;
}

/**
 * Build the `alternates` object for a page at `pathname`.
 *
 * `pathname` may be locale-prefixed (e.g. `/es/docs/install`) or un-prefixed
 * (English). The returned `canonical` is the page's own absolute URL (never a
 * cross-locale URL); `languages` covers English, `x-default`, and any
 * non-default locale that has an authored translation of this page.
 *
 * The set is symmetric across locales because it is derived from the
 * locale-agnostic path, not from which locale's page is rendering.
 */
export function buildAlternates(pathname: string): {
  canonical: string;
  languages: Record<string, string>;
} {
  const agnostic = localeAgnosticPath(pathname);

  // Determine which locale this page is rendering, to build the self-canonical.
  const segments = pathname.split('/').filter((s) => s.length > 0);
  const first = segments[0];
  const renderingLocale =
    first && ROUTED_NON_DEFAULT_LOCALES.includes(first) && first !== DEFAULT_LOCALE
      ? first
      : DEFAULT_LOCALE;

  const languages: Record<string, string> = {};
  for (const locale of COHORT_LOCALES) {
    if (!hasTranslation(locale, agnostic)) continue;
    languages[locale.code] = localeUrl(locale, agnostic);
  }
  // x-default points to the source-locale URL — the fallback for visitors whose
  // Accept-Language matches no emitted cohort entry.
  languages['x-default'] = localeUrl(
    COHORT_LOCALES.find((l) => l.code === DEFAULT_LOCALE)!,
    agnostic,
  );

  // `renderingLocale` is DEFAULT_LOCALE for English and a path segment otherwise,
  // so English matches by code and every other language by path.
  const selfLocale =
    COHORT_LOCALES.find((l) =>
      l.code === DEFAULT_LOCALE
        ? renderingLocale === DEFAULT_LOCALE
        : l.path === renderingLocale,
    ) ?? COHORT_LOCALES.find((l) => l.code === DEFAULT_LOCALE)!;

  return {
    canonical: localeUrl(selfLocale, agnostic),
    languages,
  };
}
