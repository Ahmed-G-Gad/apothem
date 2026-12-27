// The content loader: every docs page and the page tree of each language.

import { docs } from '@/.source/server';
import { loader } from 'fumadocs-core/source';
import { i18n } from '@/lib/i18n';
import { flattenIndexOnlyFolders } from '@/lib/page-tree';

/**
 * Every docs page, with the page tree of each language.
 *
 * With the `i18n` config, `getPage` and `generateParams` take a language, `pageTree` is
 * a map by language, and URLs carry a language prefix except for English
 * (`/docs/...`, `/es/docs/...`).
 */
export const source = loader({
  baseUrl: '/docs',
  i18n,
  source: docs.toFumadocsSource(),
  // A section whose only page is its overview shows as one plain link rather
  // than a folder with a chevron over an empty list (see lib/page-tree.ts).
  pageTree: {
    transformers: [{ root: flattenIndexOnlyFolders }],
  },
});
