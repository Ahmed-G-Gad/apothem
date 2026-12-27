// The docs shell of a translated language.

import type { ReactNode } from 'react';
import { DocsShell } from '@/components/docs-shell';

/**
 * The docs frame with the page tree of the language in the address, so the sidebar
 * lists that language's pages (the English page where one is untranslated).
 */
export default async function LangDocsLayout(props: {
  children: ReactNode;
  params: Promise<{ lang: string }>;
}) {
  const { lang } = await props.params;
  return <DocsShell locale={lang}>{props.children}</DocsShell>;
}
