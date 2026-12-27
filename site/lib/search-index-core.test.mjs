// Unit tests for the per-locale search-index page transform.
//
// The site has no JavaScript test framework, so its tests run on Node's own test runner.
// This file is `.mjs`, not `.ts`, because it imports the TypeScript module by its `.ts`
// name: Node needs the extension, and `tsc` rejects it in a file that `tsconfig.json`
// includes (every `**/*.ts`). Run:
//
//   cd site && node --test --experimental-strip-types lib/search-index-core.test.mjs
//
// `pageToIndex` decides what search finds of a page. It throws on a page without
// structured data, which stops the build of the index, so a test covers that too.

import assert from 'node:assert/strict';
import { describe, it } from 'node:test';
import { pageToIndex } from './search-index-core.ts';

/** A minimal structured-data body shaped like a Fumadocs page's searchable content. */
const sampleStructuredData = {
  headings: [{ id: 'overview', content: 'Overview' }],
  contents: [
    { heading: 'overview', content: 'Apothem installs harness configs.' },
  ],
};

/** A page carrying inline structured data (the common Fumadocs shape). */
function pageWithInlineData() {
  return {
    url: '/docs/install',
    path: 'install.mdx',
    data: {
      title: 'Install',
      description: 'How to install Apothem.',
      structuredData: sampleStructuredData,
    },
  };
}

describe('pageToIndex', () => {
  it('builds a complete index entry from inline structured data', async () => {
    const entry = await pageToIndex(pageWithInlineData());

    assert.equal(entry.id, '/docs/install');
    assert.equal(entry.url, '/docs/install');
    assert.equal(entry.title, 'Install');
    assert.equal(entry.description, 'How to install Apothem.');
    assert.deepEqual(entry.structuredData, sampleStructuredData);
  });

  it('resolves structured data exposed as an async thunk', async () => {
    const page = {
      url: '/docs/harnesses',
      path: 'harnesses.mdx',
      data: {
        title: 'Harnesses',
        structuredData: async () => sampleStructuredData,
      },
    };

    const entry = await pageToIndex(page);
    assert.deepEqual(entry.structuredData, sampleStructuredData);
    assert.equal(entry.title, 'Harnesses');
  });

  it('resolves structured data exposed via an async load()', async () => {
    const page = {
      url: '/docs/concepts',
      path: 'concepts.mdx',
      data: {
        title: 'Concepts',
        load: async () => ({ structuredData: sampleStructuredData }),
      },
    };

    const entry = await pageToIndex(page);
    assert.deepEqual(entry.structuredData, sampleStructuredData);
  });

  it('derives the title from the file basename when frontmatter omits it', async () => {
    const page = {
      url: '/docs/reference/cli',
      path: 'reference/cli.mdx',
      data: { structuredData: sampleStructuredData },
    };

    const entry = await pageToIndex(page);
    // basename('reference/cli.mdx', '.mdx') -> 'cli'
    assert.equal(entry.title, 'cli');
  });

  it('fails fast with a clear error when a page has no structured data', async () => {
    // A page with neither `structuredData` nor `load()` cannot be searched. The
    // build must stop, not leave the page out of the index with a warning.
    const page = {
      url: '/docs/orphan',
      path: 'orphan.mdx',
      data: { title: 'Orphan' },
    };

    await assert.rejects(
      () => pageToIndex(page),
      (err) => {
        assert.ok(err instanceof Error, 'expected an Error to be thrown');
        assert.match(err.message, /structured data/i);
        assert.match(err.message, /\/docs\/orphan/);
        return true;
      },
    );
  });
});
