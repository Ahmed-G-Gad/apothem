// The sitemap: every page with its address in each language.

import type { MetadataRoute } from 'next';
import { source } from '@/lib/source';
import { buildAlternates } from '@/lib/hreflang';
import {
  SITE_URL,
  DEFAULT_LOCALE,
  ROUTED_NON_DEFAULT_LOCALES,
} from '@/lib/i18n';
import { authoredSlugs } from '@/lib/translated-pages';

// Next.js writes the result to `/sitemap.xml`, which `public/robots.txt` names. It
// lists the landing pages, the docs index and every docs page, as absolute URLs
// under `SITE_URL`.
//
// English pages come from the content loader. Another language's pages come from its
// files (`authoredSlugs()`), because `source.getPages('<locale>')` also returns the
// English page for each one that has no translation. Each entry carries the page's
// alternate-language links from `buildAlternates`.

/** A static export needs the sitemap built with the site, not on request. */
export const dynamic = 'force-static';

/** The locale-agnostic docs paths that are not real indexable routes. */
const EXCLUDED_AGNOSTIC_PATHS = new Set(['/docs/404']);

/** Build one sitemap entry from a locale-agnostic-or-routed URL path. */
function entry(routedPath: string): MetadataRoute.Sitemap[number] {
  const alternates = buildAlternates(routedPath);
  return {
    url: alternates.canonical,
    alternates: { languages: alternates.languages },
  };
}

/** Every public URL once, each with its translated versions. */
export default function sitemap(): MetadataRoute.Sitemap {
  const seen = new Set<string>();
  const entries: MetadataRoute.Sitemap = [];

  const add = (routedPath: string) => {
    if (seen.has(routedPath)) return;
    seen.add(routedPath);
    entries.push(entry(routedPath));
  };

  // 1. The landing page and the docs index, explicitly.
  add('/');
  add('/docs');

  // 1b. The landing page of every other language, at `/<lang>`
  //     (app/[lang]/page.tsx).
  for (const lang of ROUTED_NON_DEFAULT_LOCALES) {
    add(`/${lang}`);
  }

  // 2. Every English (source-locale) docs page. `page.url` is the routed
  //    `/docs/...` path; the 404 placeholder page is not an indexable route.
  for (const page of source.getPages(DEFAULT_LOCALE)) {
    if (EXCLUDED_AGNOSTIC_PATHS.has(page.url)) continue;
    add(page.url);
  }

  // 3. Every translated docs page, by its own URL; a page that falls back to
  //    English is left out.
  for (const lang of ROUTED_NON_DEFAULT_LOCALES) {
    for (const slug of authoredSlugs(lang)) {
      const page = source.getPage(slug, lang);
      if (!page) continue;
      if (EXCLUDED_AGNOSTIC_PATHS.has(`/docs/${slug.join('/')}`)) continue;
      add(page.url);
    }
  }

  return entries;
}
