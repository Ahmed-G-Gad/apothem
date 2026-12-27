// The static search index of one language.

import { localeSearchAPI } from '@/lib/search-index';
import { ROUTED_LOCALES } from '@/lib/i18n';

/**
 * Only the languages `generateStaticParams` lists have a search index.
 *
 * The site is a static export, so the build writes each language's index to
 * `dist/api/search/<locale>` and the browser queries that file. One file per
 * language keeps each one far below the 100 MB limit GitHub Pages sets per file. The
 * `GET` handler reads its `params` and never the request, which a static export
 * requires.
 */
export const dynamicParams = false;

/** One search index per routed locale, English included. */
export function generateStaticParams(): { locale: string }[] {
  return ROUTED_LOCALES.map((locale) => ({ locale }));
}

/** The locale's search index, written to a file at build time. */
export async function GET(
  _request: Request,
  { params }: { params: Promise<{ locale: string }> },
): Promise<Response> {
  const { locale } = await params;
  const api = await localeSearchAPI(locale);
  return api.staticGET();
}
