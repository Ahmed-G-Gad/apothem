// The frame around every docs page: sidebar, header and page tree.

import type { ReactNode } from 'react';
import { source } from '@/lib/source';
import { DEFAULT_LOCALE, i18n } from '@/lib/i18n';
import { BrandMark } from '@/components/brand-mark';
import { GithubIcon } from '@/components/github-icon';
import { LandmarkDocsLayout } from '@/components/docs-landmarks';
import { ThemeToggle } from '@/components/theme-toggle';

const REPO_URL = 'https://github.com/ahmed-g-gad/apothem';

/**
 * The docs frame of every language: the brand mark, the theme button, the GitHub
 * link and the sidebar. Both docs layouts render it, `app/docs/layout.tsx` for
 * English and `app/[lang]/docs/layout.tsx` for the others.
 *
 * The `locale` selects which per-language page tree the sidebar renders;
 * `i18n` enables Fumadocs' built-in language switcher. The current locale and
 * the available locale list are supplied by the enclosing layout's
 * `RootProvider` i18n prop. The sidebar sits in a `nav` landmark and each
 * page's content in the `main` landmark the skip link targets (see
 * `docs-landmarks.tsx`).
 */
export function DocsShell({
  locale,
  children,
}: {
  locale: string;
  children: ReactNode;
}) {
  return (
    <LandmarkDocsLayout
      tree={source.getPageTree(locale)}
      // Enables Fumadocs' built-in language switcher in the docs chrome so
      // readers can move to any routed locale (the twelve cohort locales) from
      // any docs page.
      i18n={i18n}
      // Surfaces the repository link as a GitHub icon in the docs chrome, so
      // the source is reachable from every docs page. The link is declared
      // here rather than through `githubUrl`: Fumadocs' built-in icon is an
      // untitled `svg role="img"` (axe svg-img-alt, WCAG 1.1.1), while the
      // site's glyph is `aria-hidden` inside a link the `label` names.
      links={[
        {
          type: 'icon',
          url: REPO_URL,
          label: 'GitHub',
          text: 'GitHub',
          icon: <GithubIcon />,
          external: true,
        },
      ]}
      nav={{
        // The brand link returns to the home page of the current locale,
        // rather than always to the English root.
        url: locale === DEFAULT_LOCALE ? '/' : `/${locale}`,
        title: (
          <span className="flex items-center gap-2 font-semibold">
            <BrandMark size={22} decorative />
            Apothem
          </span>
        ),
        // The theme button sits top right, as it does on the landing pages.
        children: <ThemeToggle className="ms-auto" />,
      }}
      // The header has the theme button, so Fumadocs' own one in the sidebar
      // footer is off.
      themeSwitch={{ enabled: false }}
      sidebar={{
        // Open the top-level section groups by default so the full information
        // architecture is visible on first load without a click.
        defaultOpenLevel: 1,
      }}
    >
      {children}
    </LandmarkDocsLayout>
  );
}
