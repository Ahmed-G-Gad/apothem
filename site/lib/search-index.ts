// Builds the search index of each language.
//
// The build writes one file per language, served at `/api/search/<locale>`, and the
// browser searches it. Fumadocs' `createFromSource` would write one file for all
// twelve languages instead, which is larger than the 100 MB GitHub Pages allows per
// file.

import { source } from '@/lib/source';
import {
  createSearchAPI,
  type AdvancedIndex,
  type AdvancedOptions,
} from 'fumadocs-core/search/server';
import { pageToIndex } from '@/lib/search-index-core';

/**
 * The Orama language (its stemmer and tokenizer) of each locale; {@link languageFor}
 * names the ones of English and Spanish itself.
 *
 * Orama derives a language from a bare ISO code, but does not know `ko`, `hi`, `ar`,
 * `id` or the hyphenated `pt-br`, and the build stops with `LANGUAGE_NOT_SUPPORTED` on
 * a language it does not know. So every locale is mapped by name.
 *
 * Portuguese, French, German and Russian use their own stemmers. Korean, Arabic, Hindi
 * and Indonesian have no tokenizer in `@orama/tokenizers` and use the English one,
 * which indexes the words most searches there look for: `apothem`, commands, flags
 * and code. Chinese and Japanese have a tokenizer of their own (see
 * {@link CJK_TOKENIZER}).
 */
const LOCALE_LANGUAGE: Record<string, string> = {
  'pt-br': 'portuguese',
  fr: 'french',
  de: 'german',
  ru: 'russian',
  ko: 'english',
  id: 'english',
  hi: 'english',
  ar: 'english',
};

/**
 * The locales with a tokenizer of their own from `@orama/tokenizers`.
 *
 * Chinese and Japanese put no spaces between words, so the English tokenizer takes a
 * whole run of text as one word and a search misses every word inside it. Each
 * tokenizer is imported when its locale is built, not before.
 */
const CJK_TOKENIZER: Record<string, () => Promise<{ createTokenizer: () => unknown }>> =
  {
    'zh-cn': () => import('@orama/tokenizers/mandarin'),
    ja: () => import('@orama/tokenizers/japanese'),
  };

/** A tokenizer as Fumadocs' search options take it. */
type OramaTokenizer = NonNullable<AdvancedOptions['tokenizer']>;

/** The tokenizers loaded so far, by locale. */
const _tokenizerCache = new Map<string, OramaTokenizer>();

/**
 * The dedicated CJK tokenizer for a routed locale, or `undefined` when the
 * locale is served by a `language` string instead. Cached per locale so the
 * tokenizer module loads at most once per build.
 */
async function tokenizerFor(locale: string): Promise<OramaTokenizer | undefined> {
  const loader = CJK_TOKENIZER[locale];
  if (!loader) return undefined;
  const cached = _tokenizerCache.get(locale);
  if (cached) return cached;
  const { createTokenizer } = await loader();
  const tokenizer = createTokenizer() as OramaTokenizer;
  _tokenizerCache.set(locale, tokenizer);
  return tokenizer;
}

/**
 * The Orama language for a routed-locale path segment. `en` and `es` are bare
 * ISO codes Orama recognizes directly (English/Spanish), so they fall through
 * to auto-derivation via the locale code; every other Latin-script code is
 * mapped above. Returns `undefined` for the CJK locales (`zh-cn`, `ja`), which
 * carry a custom tokenizer instead — Orama forbids passing both.
 */
function languageFor(locale: string): string | undefined {
  if (locale in CJK_TOKENIZER) return undefined;
  if (locale === 'en') return 'english';
  if (locale === 'es') return 'spanish';
  return LOCALE_LANGUAGE[locale];
}

/**
 * The search entry of one page of the content loader: {@link pageToIndex} with the
 * type of `source.getPages()`.
 */
async function buildIndex(
  page: ReturnType<typeof source.getPages>[number],
): Promise<AdvancedIndex> {
  return pageToIndex(page);
}

/**
 * Build the single-locale Fumadocs `SearchAPI` for one routed locale. Its
 * `staticGET` emits the locale's static index file at build time.
 *
 * CJK locales (`zh-cn`, `ja`) carry a dedicated `@orama/tokenizers` tokenizer
 * and no `language`; Orama rejects passing both. Every other locale carries a
 * `language` string (built-in stemmer) and no custom tokenizer.
 */
export async function localeSearchAPI(locale: string) {
  const [indexes, tokenizer] = await Promise.all([
    Promise.all(source.getPages(locale).map(buildIndex)),
    tokenizerFor(locale),
  ]);
  return createSearchAPI(
    'advanced',
    tokenizer
      ? { indexes, tokenizer }
      : { indexes, language: languageFor(locale) },
  );
}
