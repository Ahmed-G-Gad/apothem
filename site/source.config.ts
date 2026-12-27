// The docs collection: page frontmatter and code highlighting.

import { defineDocs, defineConfig, frontmatterSchema } from 'fumadocs-mdx/config';
import { z } from 'zod';
import { CODE_COLOR_REPLACEMENTS } from './lib/code-theme.mjs';

/**
 * The docs pages under `content/docs`, with two frontmatter fields of their own. The
 * default schema drops a field it does not know, so both are declared here.
 *
 * `machineTranslated: true` marks a translated page no person has reviewed, for the
 * reviewers; no page shows it, and a page without it counts as reviewed. `sourceHash`
 * ties a translated page to its English text.
 */
export const docs = defineDocs({
  dir: 'content/docs',
  docs: {
    schema: frontmatterSchema.extend({
      machineTranslated: z.boolean().optional(),
      // The hash of the English page a translation was made from
      // (lib/translation-source.mjs). The docs route compares it with the English
      // page and marks a translation that is out of date.
      sourceHash: z
        .string()
        .regex(/^[0-9a-f]{16}$/)
        .optional(),
    }),
  },
});

/**
 * Code blocks use Fumadocs' default themes, named because the option type requires
 * them, with the colours that fail WCAG 1.4.3 contrast replaced (see
 * `lib/code-theme.mjs`). The options merge over Fumadocs' defaults.
 */
export default defineConfig({
  mdxOptions: {
    rehypeCodeOptions: {
      themes: { light: 'github-light', dark: 'github-dark' },
      colorReplacements: CODE_COLOR_REPLACEMENTS,
    },
  },
});
