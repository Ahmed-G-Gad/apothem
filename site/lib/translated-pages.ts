// Lists the pages that have a translation in a language.

import { readdirSync, statSync } from 'node:fs';
import { join, relative, sep } from 'node:path';

/**
 * The slugs of the pages a locale has its own translation of.
 *
 * Reads the files under `content/docs/<locale>/`. The content loader cannot tell: it
 * also returns the English page for each one a locale lacks.
 *
 * A slug has the shape Fumadocs' `getPage` takes, without the locale and the file
 * extension. An `index` file stands for its folder: `index.mdx` is `[]` and
 * `install/index.mdx` is `['install']`. A locale without a folder has no slugs.
 */
export function authoredSlugs(locale: string): string[][] {
  const contentRoot = join(process.cwd(), 'content', 'docs', locale);

  let entries: string[];
  try {
    entries = walk(contentRoot);
  } catch {
    // The locale has no content folder.
    return [];
  }

  const slugs: string[][] = [];
  for (const absPath of entries) {
    if (!/\.mdx?$/.test(absPath)) continue;
    const rel = relative(contentRoot, absPath);
    const withoutExt = rel.replace(/\.mdx?$/, '');
    const parts = withoutExt.split(sep).filter((p) => p.length > 0);
    // `index` files collapse to their parent directory's slug.
    if (parts[parts.length - 1] === 'index') parts.pop();
    slugs.push(parts);
  }
  return slugs;
}

/** Recursively list every file under `dir`. */
function walk(dir: string): string[] {
  const out: string[] = [];
  for (const name of readdirSync(dir)) {
    const full = join(dir, name);
    if (statSync(full).isDirectory()) {
      out.push(...walk(full));
    } else {
      out.push(full);
    }
  }
  return out;
}
