'use client';

// The search dialog, which reads the static index of the page's language.

import { useDocsSearch } from 'fumadocs-core/search/client';
import { oramaStaticClient } from 'fumadocs-core/search/client/orama-static';
import {
  SearchDialog,
  SearchDialogClose,
  SearchDialogContent,
  SearchDialogFooter,
  SearchDialogHeader,
  SearchDialogIcon,
  SearchDialogInput,
  SearchDialogList,
  SearchDialogOverlay,
  type SharedProps,
} from 'fumadocs-ui/components/dialog/search';
import { usePathname } from 'next/navigation';
import { localeFromPathname } from '@/lib/i18n';

/**
 * The search dialog of a site without a server.
 *
 * The build writes one search index per language
 * (`app/api/search/[locale]/route.ts`), and `oramaStaticClient` downloads the index
 * once and searches it in the browser. Fumadocs' default dialog sends each query to
 * a server route instead, which static hosting does not have.
 *
 * The language comes from the address, not from `useI18n()`: the root provider
 * mounts this dialog above the per-language `I18nProvider`
 * (`components/locale-override.tsx`), where the context always reports English.
 */
export default function StaticSearchDialog(props: SharedProps) {
  const locale = localeFromPathname(usePathname());
  const from = `/api/search/${locale}`;
  const { search, setSearch, query } = useDocsSearch(
    {
      // Each file holds one language, so the client gets no `locale`: with one it
      // looks for an index under that key, finds none and warns.
      client: oramaStaticClient({ from }),
    },
    // The dialog stays mounted across a soft locale switch, so the search
    // must re-bind when the index URL changes; the client's own dependency
    // list does not include `from`.
    [from],
  );

  return (
    <SearchDialog
      search={search}
      onSearchChange={setSearch}
      isLoading={query.isLoading}
      {...props}
    >
      <SearchDialogOverlay />
      <SearchDialogContent>
        <SearchDialogHeader>
          <SearchDialogIcon />
          <SearchDialogInput />
          <SearchDialogClose />
        </SearchDialogHeader>
        <SearchDialogList
          items={query.data !== 'empty' ? query.data : null}
        />
      </SearchDialogContent>
      <SearchDialogFooter />
    </SearchDialog>
  );
}
