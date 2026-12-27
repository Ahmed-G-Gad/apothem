// The docs shell of the English pages.

import type { ReactNode } from 'react';
import { DocsShell } from '@/components/docs-shell';
import { DEFAULT_LOCALE } from '@/lib/i18n';

/**
 * The docs frame with the English page tree. `app/[lang]/docs/layout.tsx` does the same
 * for every other language.
 */
export default function Layout({ children }: { children: ReactNode }) {
  return <DocsShell locale={DEFAULT_LOCALE}>{children}</DocsShell>;
}
