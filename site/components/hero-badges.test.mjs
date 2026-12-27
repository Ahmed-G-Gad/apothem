// Server-renders the homepage badge row (components/hero-badges.tsx) and checks
// what a screen reader hears. The new-tab hint belongs to the link, not to the
// image: an alt that ends in "(opens in new tab)" makes the hint part of the
// badge's description. Each external link instead carries the hint as visually
// hidden text, and every badge image's alt says only what the badge shows.
//
// The component is TSX, which Node's type stripping does not read, so the test
// bundles it with esbuild (installed with fumadocs-mdx) into node_modules/.cache
// and keeps every package import external, like sidebar-folder.test.mjs.

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { build } from 'esbuild';
import { createElement as h } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';

const SITE = join(dirname(fileURLToPath(import.meta.url)), '..');
const OUT = join(SITE, 'node_modules', '.cache', 'hero-badges-test', 'hero-badges.mjs');

/** Bundle the component with esbuild and import it; the query string avoids Node's module cache. */
async function loadComponent() {
  mkdirSync(dirname(OUT), { recursive: true });
  await build({
    entryPoints: [join(SITE, 'components', 'hero-badges.tsx')],
    outfile: OUT,
    bundle: true,
    format: 'esm',
    platform: 'node',
    jsx: 'automatic',
    packages: 'external',
    tsconfig: join(SITE, 'tsconfig.json'),
    logLevel: 'silent',
  });
  return import(`${pathToFileURL(OUT).href}?t=${Date.now()}`);
}

const { HeroBadges } = await loadComponent();
const html = renderToStaticMarkup(h(HeroBadges));
/**
 * The rendered links: attributes, content, the image's `alt` text, and whether the link
 * opens a new tab.
 */
const links = [...html.matchAll(/<a\b([^>]*)>(.*?)<\/a>/gs)].map(([, attrs, body]) => ({
  attrs,
  body,
  alt: body.match(/<img\b[^>]*\balt="([^"]*)"/)?.[1],
  external: /\btarget="_blank"/.test(attrs),
}));

test('the badge row renders links with images', () => {
  assert.ok(links.length >= 5, `expected the badge links, got ${links.length}`);
  assert.ok(links.some((link) => link.external));
  assert.ok(links.some((link) => !link.external));
});

test('no badge image alt carries the new-tab hint', () => {
  for (const link of links) {
    assert.ok(link.alt, `a badge image has no alt: ${link.body}`);
    assert.doesNotMatch(link.alt, /new tab/i, `alt "${link.alt}" describes the link`);
  }
});

test('each external link carries the new-tab hint as hidden text', () => {
  for (const link of links) {
    const hint = /<span class="sr-only">[^<]*opens in new tab[^<]*<\/span>/.test(link.body);
    assert.equal(hint, link.external, `link to ${link.attrs} has the wrong hint`);
  }
});
