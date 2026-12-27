// The wrapper of every page under a language prefix; an unknown prefix is a 404.

import type { ReactNode } from 'react';
import { notFound } from 'next/navigation';
import { LocaleOverride } from '@/components/locale-override';
import { ROUTED_NON_DEFAULT_LOCALES } from '@/lib/i18n';

/**
 * Wraps the pages under a language prefix; a prefix that names no routed language is
 * a 404.
 *
 * English is served at the root (`app/page.tsx`, `app/docs/`), never under `[lang]`.
 * `LocaleOverride` passes the language to Fumadocs, so the language menu marks the
 * right entry.
 */
export default async function LangLayout(props: {
  children: ReactNode;
  params: Promise<{ lang: string }>;
}) {
  const { lang } = await props.params;
  if (!ROUTED_NON_DEFAULT_LOCALES.includes(lang)) notFound();

  return <LocaleOverride locale={lang}>{props.children}</LocaleOverride>;
}

/** One folder per translated locale. */
export function generateStaticParams() {
  // English is served at the root, so it has no folder here.
  return ROUTED_NON_DEFAULT_LOCALES.map((lang) => ({ lang }));
}
