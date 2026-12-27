// The page-to-index step of search.
//
// It imports `node:path` and a `fumadocs-core` type only, so `node --test` can load it
// without the content loader. `lib/search-index.ts` runs it on the site's pages.

import { basename, extname } from 'node:path';
import type { AdvancedIndex } from 'fumadocs-core/search/server';

/**
 * The frontmatter-and-loader shape {@link pageToIndex} reads off a Fumadocs
 * page's `data`. A page exposes its searchable body either as a
 * `structuredData` field (a value or an async thunk) or via an async `load()`
 * — Fumadocs uses one or the other depending on the content adapter.
 */
export interface SearchablePageData {
  title?: string;
  description?: string;
  structuredData?:
    | AdvancedIndex['structuredData']
    | (() => Promise<AdvancedIndex['structuredData']>);
  load?: () => Promise<{ structuredData: AdvancedIndex['structuredData'] }>;
}

/** What {@link pageToIndex} reads of a page: its address, its source path and its data. */
export interface SearchablePage {
  url: string;
  path: string;
  data: unknown;
}

/**
 * Transform a Fumadocs page into an `AdvancedIndex` entry.
 *
 * The entry has the shape Fumadocs builds itself (its `buildIndexDefault` is not
 * exported): `id` and `url` from the page's address, `title` and `description` from
 * its frontmatter, and its structured data as the text to search.
 *
 * Throws when a page has neither `structuredData` nor `load()`. Such a page cannot be
 * found by a search, so the build stops rather than leave it out unnoticed.
 */
export async function pageToIndex(page: SearchablePage): Promise<AdvancedIndex> {
  const raw = page.data as SearchablePageData;

  let structuredData: AdvancedIndex['structuredData'] | undefined;
  if (raw.structuredData) {
    structuredData =
      typeof raw.structuredData === 'function'
        ? await raw.structuredData()
        : raw.structuredData;
  } else if (typeof raw.load === 'function') {
    structuredData = (await raw.load()).structuredData;
  }
  if (!structuredData) {
    throw new Error(
      `Cannot find structured data for search index entry: ${page.url}`,
    );
  }

  return {
    id: page.url,
    title: raw.title ?? basename(page.path, extname(page.path)),
    description: raw.description,
    url: page.url,
    structuredData,
  };
}
