// Shorten Markdown text for the generated reference tables without leaving
// markup the page would show as literal characters.
//
// `cutAtWord(text, limit)` shortens `text` to at most `limit` visible
// characters, on a word boundary, and ends it with " …". Visible characters
// are what the page shows: text, code-span content and link labels, not the
// markup around them or a link's target. Text that already fits is returned
// unchanged.
//
// The text is parsed as GFM Markdown (micromark and mdast, the parser the docs
// site already ships), so the cut sees the same inline nodes the page renders.
// Every node that ends before the cut is kept as its exact source text. The one
// node the cut lands in is handled whole, so no markup is ever left open:
//
//   - text keeps the part before the cut, sliced from its source so escapes
//     and character references stay whole;
//   - a code span, image, HTML tag or other atomic node is dropped;
//   - an emphasis, bold or strikethrough run is dropped with its content;
//   - a link keeps the part of its label before the cut, as plain text.
//
// When that leaves nothing (the text opens with one long code span or bold
// run, for example), a second pass keeps more of the node the cut lands in: a
// code span is shortened and closed again, and an emphasis, bold or
// strikethrough run keeps the content before the cut without its markers. The
// cut there is still on a word boundary when the first `limit` visible
// characters hold a space, and a hard cut at `limit` otherwise.
//
// A parenthesis is plain text, not markup, but a table cell that ends inside
// an open "(" reads as broken, so the cut steps back to an earlier word
// boundary where every "(" in the text is closed. Only when every earlier
// boundary is inside the parenthesis too (the excerpt opens with it) may the
// cut end inside one.
//
// When no cut keeps the markup whole, the shown text itself is cut at the last
// word boundary that fits and written out as escaped plain text, so the result
// still ends in " …" within the limit.

import { fromMarkdown } from 'mdast-util-from-markdown';
import { gfmFromMarkdown, gfmToMarkdown } from 'mdast-util-gfm';
import { toMarkdown } from 'mdast-util-to-markdown';
import { gfm } from 'micromark-extension-gfm';
import { decodeString } from 'micromark-util-decode-string';

// GFM's autolink-literal step also finds URLs the tokenizer skipped (after a
// "[" or a code span, for example) by rewriting text nodes after the parse,
// and the nodes it makes carry no source position. That step is left out: such
// a URL stays plain text, which shows the same characters.
const PARSE_OPTIONS = {
	extensions: [gfm()],
	mdastExtensions: gfmFromMarkdown().map((extension) =>
		extension.transforms ? { ...extension, transforms: [] } : extension,
	),
};
const SERIALIZE_OPTIONS = { extensions: [gfmToMarkdown()] };

// Parents whose children are inline (phrasing) content. The children of any
// other parent are blocks, which the visible text separates with one space.
const PHRASING_PARENTS = new Set([
	'paragraph',
	'heading',
	'tableCell',
	'emphasis',
	'strong',
	'delete',
	'link',
	'linkReference',
]);

const WRAPPERS = new Set(['emphasis', 'strong', 'delete']);
const LINKS = new Set(['link', 'linkReference']);

/** Return the Markdown syntax tree of `text`. */
export function parseMarkdown(text) {
	return fromMarkdown(text, PARSE_OPTIONS);
}

/**
 * Return the text that `node` (any mdast node, the root included) shows on the
 * page: '' for a node that shows nothing, one space between two blocks.
 */
export function visibleText(node) {
	switch (node.type) {
		case 'text':
		case 'inlineCode':
		case 'html':
			return node.value;
		case 'image':
		case 'imageReference':
			return node.alt || '';
		case 'break':
			return ' ';
		case 'footnoteReference':
			return node.label || node.identifier || '';
		default:
			break;
	}
	if (!node.children) return '';
	const parts = node.children.map(visibleText);
	return parts.join(PHRASING_PARENTS.has(node.type) ? '' : ' ');
}

// Characters that are markup in one place and plain text in another, and the
// parentheses, which are always plain text.
const MARKUP = /[*_~[`]/g;
const PARENS = /[()]/g;

// What a node shows, and where that text holds characters that are not markup
// although they look like it. The result, which `out` collects over the tree:
//
//   shown    the text the page shows
//   literal  the indexes in `shown` of the MARKUP characters that show as text
//   parens   the parentheses that show as text, in order: { index, open }
function literalMarkup(node, out = { shown: '', literal: new Set(), parens: [] }) {
	if (node.type === 'text') {
		for (const m of node.value.matchAll(MARKUP)) out.literal.add(out.shown.length + m.index);
		for (const m of node.value.matchAll(PARENS)) out.parens.push({ index: out.shown.length + m.index, open: m[0] === '(' });
		out.shown += node.value;
	} else if (!node.children) {
		out.shown += visibleText(node);
	} else {
		node.children.forEach((child, index) => {
			if (index > 0 && !PHRASING_PARENTS.has(node.type)) out.shown += ' ';
			literalMarkup(child, out);
		});
	}
	return out;
}

// Whether `cut` (a cut of the source, " …" included) shows the start of what
// the source shows and no markup character as literal text that the source
// did not show as literal text. A cut can change how the markup before it
// pairs (a "_" closer that a following word turns into an inner-word "_"), so
// every candidate is parsed again and checked. With `balanced`, the cut must
// also leave no "(" in its text open.
function faithful(cut, original, balanced) {
	const result = literalMarkup(parseMarkdown(cut));
	if (!result.shown.endsWith(' …')) return false;
	const body = result.shown.slice(0, -2);
	if (!original.shown.startsWith(body)) return false;
	for (const index of result.literal) {
		if (index < body.length && !original.literal.has(index)) return false;
	}
	return !balanced || openParens(result.parens, body.length) === 0;
}

// How many "(" before `end` are still open there.
function openParens(parens, end) {
	let depth = 0;
	for (const { index, open } of parens) {
		if (index >= end) break;
		depth = open ? depth + 1 : Math.max(0, depth - 1);
	}
	return depth;
}

/**
 * Cut `shown`, the text a page shows, to at most `limit` characters with " …"
 * included, and return it as plain text with every markup character escaped.
 *
 * This is the last resort of `cutAtWord`. The cut is at the last word boundary
 * that leaves room for " …", or in the middle of a word when there is none.
 * Returns null when nothing is left to show.
 */
export function plainCut(shown, limit) {
	const room = Math.max(1, limit - 2);
	const at = shown.lastIndexOf(' ', room);
	const body = shown.slice(0, at > 0 ? at : room).trim();
	if (!body) return null;
	return `${serialize({ type: 'paragraph', children: [{ type: 'text', value: body }] })} …`;
}

// The Markdown a node was read from.
function source(node, text) {
	if (!node.position) return serialize(node);
	return text.slice(node.position.start.offset, node.position.end.offset);
}

// The node written out as Markdown again.
function serialize(node) {
	return toMarkdown(node, SERIALIZE_OPTIONS).replace(/\n+$/, '');
}

// The source of a text node that shows its first `count` characters: the
// shortest source prefix that decodes to them, so a backslash escape or a
// character reference is never split. When no prefix decodes exactly (a
// reference that decodes to two code units, cut between them), the shown
// characters are serialized again instead.
function textPrefix(node, text, count) {
	const raw = source(node, text);
	const want = node.value.slice(0, count);
	for (let end = count; end <= raw.length; end += 1) {
		const decoded = decodeString(raw.slice(0, end));
		if (decoded === want) return raw.slice(0, end);
		if (decoded.length > want.length + 32) break;
	}
	return serialize({ type: 'paragraph', children: [{ type: 'text', value: want }] });
}

// Render `tree` cut at visible offset `at`. `keepMore` is the second pass: a
// code span the cut lands in is shortened and closed, and an emphasis, bold or
// strikethrough run keeps its content without its markers.
function render(tree, text, at, keepMore) {
	let offset = 0;

	// The rendered children of `node`, with the source between kept children
	// (for blocks, the line breaks and markers between them); null when none
	// is kept.
	function children(node) {
		const flow = !PHRASING_PARENTS.has(node.type);
		let out = '';
		let previous = null;
		for (const child of node.children) {
			if (flow && previous) offset += 1;
			const rendered = emit(child);
			if (rendered === null) break;
			if (previous) out += text.slice(previous.position.end.offset, child.position.start.offset);
			out += rendered;
			previous = child;
		}
		return out.trim() ? out : null;
	}

	// The rendered part of `node` before the cut, with `offset` moved past it;
	// null when nothing of the node is kept.
	function emit(node) {
		const start = offset;
		const length = visibleText(node).length;
		if (start >= at) return null;
		if (start + length <= at) {
			offset += length;
			return source(node, text);
		}
		const room = at - start;
		if (node.type === 'text') {
			offset += room;
			return textPrefix(node, text, room);
		}
		if (node.type === 'inlineCode') {
			const value = node.value.slice(0, room).trimEnd();
			if (!keepMore || !value) return null;
			offset += room;
			return serialize({ type: 'inlineCode', value });
		}
		if (node.type === 'html' && keepMore) {
			offset += room;
			return node.value.slice(0, room);
		}
		if ((node.type === 'image' || node.type === 'imageReference') && keepMore) {
			offset += room;
			return serialize({ type: 'paragraph', children: [{ type: 'text', value: node.alt.slice(0, room) }] });
		}
		if (!node.children || !node.position) return null;
		if (WRAPPERS.has(node.type)) return keepMore ? children(node) : null;
		if (LINKS.has(node.type)) return children(node);
		const inner = children(node);
		if (inner === null || node.children.length === 0) return null;
		// A block or paragraph keeps its own opening markers ("- ", "> ").
		return text.slice(node.position.start.offset, node.children[0].position.start.offset) + inner;
	}

	return (emit(tree) ?? '').trim();
}

/**
 * Cut the Markdown `text` to at most `limit` shown characters at a word, with
 * " …" included, and return it. Text that fits is returned as it is.
 */
export function cutAtWord(text, limit) {
	if (text.length <= limit) return text;
	const tree = parseMarkdown(text);
	const shown = visibleText(tree);
	if (shown.length <= limit) return text;
	const original = literalMarkup(tree);
	const accept = (cut, balanced) => (cut && faithful(`${cut} …`, original, balanced) ? `${cut} …` : null);
	// Each word boundary at or before the limit, latest first.
	const boundaries = [];
	for (let at = shown.lastIndexOf(' ', limit - 1); at > 0; at = shown.lastIndexOf(' ', at - 1)) boundaries.push(at);
	// First a boundary that closes every "(", then any boundary.
	for (const balanced of [true, false]) {
		for (const at of boundaries) {
			const cut = render(tree, text, at, false) || render(tree, text, at, true);
			const result = accept(cut, balanced);
			if (result) return result;
		}
	}
	// No cut keeps the markup whole (a code span that opens with spaces, cut to
	// one character, say): the shown text is cut as escaped plain text.
	return accept(render(tree, text, limit, true), false) ?? plainCut(shown, limit) ?? text;
}
