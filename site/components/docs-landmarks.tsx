'use client';

// The Fumadocs docs layout and page, with the landmarks a screen reader needs.

import type { ComponentProps } from 'react';
import { DocsLayout, type DocsLayoutProps } from 'fumadocs-ui/layouts/docs';
import { DocsPage, useDocsPage, type DocsPageProps } from 'fumadocs-ui/layouts/docs/page';
import {
  Sidebar,
  SidebarProvider,
  SidebarTrigger,
  useSidebar,
  type SidebarProps,
} from 'fumadocs-ui/layouts/docs/slots/sidebar';
import { cn } from '@/lib/utils';
import { DisclosureFolder } from '@/components/sidebar-folder';

/**
 * Two slots of the Fumadocs docs layout, with landmarks.
 *
 * Fumadocs renders the page content as an `<article>` and the sidebar as an
 * `<aside>`, which leaves a docs page without a `main` and a `nav` landmark (axe
 * `landmark-one-main`), so a screen-reader user cannot jump between the sidebar and
 * the content. These wrappers keep Fumadocs' markup and classes and add the
 * landmarks:
 *
 * - the page container renders as `<main id="main-content">`, which is also
 *   the target of the root layout's "Skip to content" link;
 * - the sidebar is wrapped in a `<nav>` with `display: contents`, so the nav
 *   box adds no grid cell and the sidebar keeps its `[grid-area:sidebar]`
 *   placement in the layout grid.
 *
 * The slots hold functions, which cannot cross from a server component into a
 * client one, so the slot wiring lives here in a client module and the server
 * shells pass only serializable props.
 */

/** The page body as the `<main>` landmark the skip link jumps to. */
function MainContainer({ className, ...props }: ComponentProps<'article'>) {
  const { full } = useDocsPage();
  return (
    <main
      id="main-content"
      tabIndex={-1}
      data-full={full}
      {...props}
      className={cn(
        // Fumadocs' own page-container classes (layouts/docs/page/slots/container).
        'flex flex-col w-full max-w-[900px] mx-auto [grid-area:main] px-4 py-6 gap-4 md:px-6 md:pt-8 xl:px-8 xl:pt-14',
        full && 'max-w-[1168px]',
        // A programmatic focus target for the skip link, not a control.
        'focus:outline-none',
        className,
      )}
    />
  );
}

/**
 * The sidebar inside a labelled `nav` landmark.
 *
 * A section folder is a `DisclosureFolder`: the section title is the link to its
 * overview page, and the open/close chevron is a button of its own (see
 * `components/sidebar-folder.tsx`).
 */
function NavSidebar({ components, ...rest }: SidebarProps) {
  const props = { ...rest, components: { Folder: DisclosureFolder, ...components } };
  return (
    <nav aria-label="Documentation" className="contents">
      <Sidebar {...props} />
    </nav>
  );
}

// Module-level so the slot's component identity is stable across renders (an
// inline component would remount the sidebar and drop its open/collapsed state).
const SIDEBAR_SLOT = {
  provider: SidebarProvider,
  root: NavSidebar,
  trigger: SidebarTrigger,
  useSidebar,
};

/** Fumadocs `DocsLayout` with the sidebar inside a labelled `nav` landmark. */
export function LandmarkDocsLayout(props: DocsLayoutProps) {
  return <DocsLayout {...props} slots={{ ...props.slots, sidebar: SIDEBAR_SLOT }} />;
}

/** Fumadocs `DocsPage` whose content container is the page's `main` landmark. */
export function LandmarkDocsPage(props: DocsPageProps) {
  return <DocsPage {...props} slots={{ ...props.slots, container: MainContainer }} />;
}
