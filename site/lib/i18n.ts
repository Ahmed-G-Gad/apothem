// The site's languages: the twelve locales, their BCP-47 codes, names and text
// direction, and which of them have routes.
//
// This is the one place that declares them. Each language other than English has
// machine-translated pages under `content/docs/<locale>/`, and the loader's
// `fallbackLanguage: 'en'` serves the English text of a page it lacks. The
// alternate-language links name only the pages a language has (see `lib/hreflang.ts`
// and `lib/translated-pages.ts`).
//
// The `machineTranslated` frontmatter field marks a page no person has reviewed (see
// `source.config.ts`). No page shows it and nothing here records it.
//
// src/apothem/rules/i18n-discipline-locale-cohorts.md says why these twelve. A change
// of the set is a decision to put to the maintainer first.

import type { I18nConfig } from 'fumadocs-core/i18n';

/** Text direction for a locale's pages. */
export type LocaleDirection = 'ltr' | 'rtl';

/** One language of the site. */
export interface CohortLocale {
  /** BCP-47 language tag used in `hreflang` and `<html lang>` (e.g. `zh-CN`). */
  readonly code: string;
  /** URL path segment, kebab-cased per the routing convention (e.g. `zh-cn`). */
  readonly path: string;
  /** Native-language label for the locale switcher. */
  readonly label: string;
  /** Text direction; `rtl` for Arabic, `ltr` otherwise. */
  readonly dir: LocaleDirection;
}

/** The site's canonical absolute base URL, used to build absolute hreflang URLs. */
export const SITE_URL = 'https://apothem.ahmedgad.com';

/** The source locale. English is served at the site root (no path prefix). */
export const DEFAULT_LOCALE = 'en';

/** The twelve languages of the site: English, the source, and eleven translations. */
export const COHORT_LOCALES: readonly CohortLocale[] = [
  { code: 'en', path: '', label: 'English', dir: 'ltr' },
  { code: 'zh-CN', path: 'zh-cn', label: '简体中文', dir: 'ltr' },
  { code: 'es', path: 'es', label: 'Español', dir: 'ltr' },
  { code: 'pt-BR', path: 'pt-br', label: 'Português (Brasil)', dir: 'ltr' },
  { code: 'fr', path: 'fr', label: 'Français', dir: 'ltr' },
  { code: 'de', path: 'de', label: 'Deutsch', dir: 'ltr' },
  { code: 'ja', path: 'ja', label: '日本語', dir: 'ltr' },
  { code: 'ko', path: 'ko', label: '한국어', dir: 'ltr' },
  { code: 'ru', path: 'ru', label: 'Русский', dir: 'ltr' },
  { code: 'id', path: 'id', label: 'Bahasa Indonesia', dir: 'ltr' },
  // The one right-to-left language. `dir` ends up in `<html dir>` (see the head
  // script in app/layout.tsx, export-to-dist.mjs and
  // components/document-locale.tsx).
  { code: 'ar', path: 'ar', label: 'العربية', dir: 'rtl' },
  { code: 'hi', path: 'hi', label: 'हिन्दी', dir: 'ltr' },
] as const;

/**
 * The locales that have routes, all twelve.
 *
 * Each entry is the locale's path segment (`zh-cn`), which is also its content
 * folder and its Fumadocs language key. `en` is served at the site root, without a
 * prefix.
 */
export const ROUTED_LOCALES: readonly string[] = ['en', 'es', 'zh-cn', 'pt-br', 'fr', 'de', 'ja', 'ko', 'ru', 'id', 'hi', 'ar'] as const;

/** Non-default routed locales — the locales that carry a URL path prefix. */
export const ROUTED_NON_DEFAULT_LOCALES: readonly string[] = ROUTED_LOCALES.filter(
  (code) => code !== DEFAULT_LOCALE,
);

/**
 * The action half of each sidebar section's open/close button name, per routed
 * locale. The button is named by its section's link plus this hidden text
 * ("Install show or hide pages"), so a screen reader tells it apart from the
 * link that goes to the section's overview page (see
 * `components/sidebar-folder.tsx`). The site gives Fumadocs no translation
 * dictionary, so the strings live here.
 */
export const SIDEBAR_TOGGLE_HINT: Readonly<Record<string, string>> = {
  en: 'show or hide pages',
  es: 'mostrar u ocultar páginas',
  'zh-cn': '显示或隐藏页面',
  'pt-br': 'mostrar ou ocultar páginas',
  fr: 'afficher ou masquer les pages',
  de: 'Seiten ein- oder ausblenden',
  ja: 'ページを表示または非表示',
  ko: '페이지 표시 또는 숨기기',
  ru: 'показать или скрыть страницы',
  id: 'tampilkan atau sembunyikan halaman',
  hi: 'पृष्ठ दिखाएँ या छिपाएँ',
  ar: 'إظهار الصفحات أو إخفاؤها',
};

/**
 * The routed locale a URL path belongs to: its first segment when that is a
 * routed non-default locale (`/ja/docs/x` → `ja`), else the default locale
 * (English is served at the root). For client components that render above the
 * per-locale i18n provider — the search dialog is mounted by the root provider —
 * and so cannot read the locale from context.
 */
export function localeFromPathname(pathname: string): string {
  const first = pathname.split('/').filter((segment) => segment.length > 0)[0];
  return first !== undefined && ROUTED_NON_DEFAULT_LOCALES.includes(first)
    ? first
    : DEFAULT_LOCALE;
}

/**
 * The `<html lang>` and `dir` for a URL path: the language tag and text
 * direction of the cohort locale its first segment names, else English, left
 * to right. The head script in `app/layout.tsx` applies the same mapping on a
 * document's first load; `components/document-locale.tsx` reapplies it after
 * each client-side navigation, which that script never sees.
 */
export function documentLocaleFromPathname(pathname: string): {
  lang: string;
  dir: LocaleDirection;
} {
  const routed = localeFromPathname(pathname);
  const locale = COHORT_LOCALES.find((entry) => (entry.path || DEFAULT_LOCALE) === routed);
  return locale ? { lang: locale.code, dir: locale.dir } : { lang: DEFAULT_LOCALE, dir: 'ltr' };
}

/**
 * The live Fumadocs i18n configuration consumed by the content `loader()`.
 *
 * - `languages` is the full routed cohort — every cohort locale is routed and
 *   machine-seeded from the English page set, so the routed page count is the
 *   English page set fanned across all twelve locales, with `fallbackLanguage`
 *   covering any not-yet-authored page.
 * - `defaultLanguage: 'en'` keeps English as the source locale.
 * - `hideLocale: 'default-locale'` strips the `en` prefix from generated URLs
 *   so English pages keep their existing root URLs (`/docs/...`), unchanged.
 * - `parser: 'dir'` selects the directory-per-locale file layout
 *   (`content/docs/es/...`), keeping English content at `content/docs/...`.
 * - `fallbackLanguage: 'en'` lets a locale with partial translation fall back
 *   to the English page tree for not-yet-translated pages, so a seeded locale
 *   is navigable across the whole site rather than only its seeded pages.
 */
export const i18n: I18nConfig = {
  languages: [...ROUTED_LOCALES],
  defaultLanguage: DEFAULT_LOCALE,
  hideLocale: 'default-locale',
  parser: 'dir',
  fallbackLanguage: DEFAULT_LOCALE,
};

/**
 * The locale-switcher item list Fumadocs' `RootProvider` consumes. Only routed
 * locales are offered, since a switcher entry for an unrouted locale would
 * point at a non-existent page. The `locale` value is the URL-path form (the
 * Fumadocs language key, matching `i18n.languages` = ROUTED_LOCALES), NOT the
 * BCP-47 code — otherwise code≠path locales (zh-CN→zh-cn, pt-BR→pt-br) would be
 * filtered out and, if listed, would route to a non-existent upper-cased path.
 */
const routeKey = (locale: CohortLocale): string =>
  locale.code === DEFAULT_LOCALE ? locale.code : locale.path;

/** The language menu's entries, in the order of `COHORT_LOCALES`. */
export const LOCALE_SWITCHER_ITEMS = COHORT_LOCALES.filter((locale) =>
  ROUTED_LOCALES.includes(routeKey(locale)),
).map((locale) => ({ name: locale.label, locale: routeKey(locale) }));
