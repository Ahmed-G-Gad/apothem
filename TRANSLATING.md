# Translating Apothem

The documentation is in twelve languages. English is the source, and the other eleven
follow it. The translated pages were made by machine and need a human reader: that is
where you can help.

## Languages

Each language's pages are in `site/content/docs/<folder>/`, with the same file names as
the English pages. A page that a language does not have is shown in English.

| Language | Folder | Write |
| --- | --- | --- |
| Arabic (العربية) | `ar` | Right to left; see [Arabic](#arabic) |
| Chinese, Simplified (简体中文) | `zh-cn` | Simplified characters only |
| French (Français) | `fr` | |
| German (Deutsch) | `de` | |
| Hindi (हिन्दी) | `hi` | |
| Indonesian (Bahasa Indonesia) | `id` | |
| Japanese (日本語) | `ja` | |
| Korean (한국어) | `ko` | |
| Portuguese, Brazil (Português) | `pt-br` | Brazilian forms only |
| Russian (Русский) | `ru` | |
| Spanish (Español) | `es` | One variant throughout; where a word differs, prefer neutral Latin American |

In every language, keep the English tone: direct, technical, and "you" where English
says "you". Do not add honorifics that the English does not imply.

## How to help

1. Say which language and section you want in a
   [GitHub Discussion](https://github.com/ahmed-g-gad/apothem/discussions). One person
   leads a language at a time; several can share its sections.
2. Read the English page and its translation side by side, and correct the translation.
   Keep the same headings at the same levels, and the same links and code.
   [Links on translated pages](https://apothem.ahmedgad.com/docs/internationalization/#links-on-translated-pages)
   covers links to a section.
3. Remove `machineTranslated: true` from the page's header. It marks a page that nobody
   has reviewed, and readers do not see it.
4. Record the English text you worked from:

   ```bash
   cd site
   node scripts/translation-sources.mjs --stamp <folder>/<path>.mdx
   ```

   Without `--stamp <page>`, the script lists the pages whose English source has changed
   since they were translated.
5. Open a pull request, and tag anyone else who works on that language.

The goal is a human review for at least 80% of each language's pages. It does not block
anything: a page goes live before it is reviewed.

## Words

Use one translation for each term across the whole language. Read your language's glossary
page first, `site/content/docs/<folder>/glossary.mdx`, and record a new choice there.

- **Apothem** is the product's name. Never translate or transliterate it, in any script.
- `apothem` in code formatting is the command. Leave it as it is, like all code, commands,
  options, file paths and config keys.
- **harness**: use your language's agreed word for a coding assistant.
- **hook**, **adapter**, **materialize**, **profile** and **conformity gate**: one
  translation each.

## Arabic

The site sets the direction to right to left. Keep code blocks, commands and paths left to
right, and wrap an English name or command inside a sentence in `<bdi>`.

## Questions

Ask in a [GitHub Discussion](https://github.com/ahmed-g-gad/apothem/discussions), or open a
[documentation issue](https://github.com/ahmed-g-gad/apothem/issues/new?template=documentation.yml)
with the language in the title.
