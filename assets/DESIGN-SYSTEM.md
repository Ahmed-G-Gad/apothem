# Apothem design system

The mark, colors, type, spacing and elevation of the Apothem brand. The values are in
[`design-tokens.css`](design-tokens.css) (CSS custom properties) and
[`design-tokens.json`](design-tokens.json), which has the same tokens except the
light-mode shadows. Nothing in this repository imports them: the site repeats the values in
`site/app/global.css`, so carry a token change into the site, the SVGs in `src/` and
`site/content/docs/brand/` by hand.

Dark mode is the default. Light mode remaps the aliases and the shadows, not the color
steps.

## The mark

The apothem of a regular polygon is the line from its center to the middle of a side. The
mark draws all six on a flat-top hexagon, and makes the one to the top side bold and
emerald. They end at the middle of each side, never at a corner. The mark has no frame, so
it works on any background.

In the 220-unit master the center is `(110, 110)`, the hexagon's radius `R` is 80, and the
apothem is `R × cos 30° ≈ 69.3`, so the emerald line runs from `(110, 110)` to
`(110, 40.7)`.

| Part | On light | On dark |
|------|----------|---------|
| Hexagon and center dot | `slate-700` | `slate-300` |
| Five quiet lines | `slate-400`, 70% opacity | `slate-500`, 85% opacity |
| Dots at the ends of the quiet lines | `slate-500`, 70% opacity | `slate-500`, 85% opacity |
| Circle through the six side midpoints | `slate-500`, 50% opacity | `slate-400`, 50% opacity |
| Emerald line, center to side | `emerald-700` to `emerald-500` | `emerald-600` to `emerald-300` |
| Emerald dots at its two ends | `emerald-600` | `emerald-400` |

`favicon.svg` has only the hexagon, the emerald line and its two dots, because the rest
blurs at 16 px.

[`README.md`](README.md) lists every asset, its source and how to regenerate it.

## Color

Each step is `--apothem-color-<ramp>-<step>`. Use the [aliases](#aliases) in a design, not
the steps.

| Step | Slate | Emerald |
|------|-------|---------|
| 50 | `#f8fafc` | `#ecfdf5` |
| 100 | `#eef2f7` | `#d1fae5` |
| 200 | `#dce3ec` | `#a7f3d0` |
| 300 | `#c2ccda` | `#6ee7b7` |
| 400 | `#94a2b8` | `#34d399` |
| 500 | `#65748c` | `#10b981` |
| 600 | `#475066` | `#059669` |
| 700 | `#333c50` | `#047857` |
| 800 | `#1c2434` | `#065f46` |
| 900 | `#0f172a` | `#064e3b` |
| 950 | `#080c15` | `#022c22` |

`slate-900`, `slate-50`, `emerald-500` and `emerald-400` are the brand's fixed colors.

| Ramp | 400 | 500 | 700 |
|------|-----|-----|-----|
| Amber | `#fbbf24` | `#f59e0b` | `#b45309` |
| Red | `#f87171` | `#ef4444` | `#b91c1c` |
| Sky | `#7dd3fc` | `#38bdf8` | `#0369a1` |

### Aliases

| Alias | Dark (default) | Light |
|-------|----------------|-------|
| `--apothem-surface` | `slate-900` | `slate-50` |
| `--apothem-surface-raised` | `slate-800` | `#ffffff` |
| `--apothem-surface-sunken` | `slate-950` | `slate-100` |
| `--apothem-text` | `slate-50` | `slate-900` |
| `--apothem-text-muted` | `slate-300` | `slate-600` |
| `--apothem-text-subtle` | `slate-400` | `slate-500` |
| `--apothem-border` | `slate-700` | `slate-200` |
| `--apothem-border-strong` | `slate-600` | `slate-300` |
| `--apothem-accent-graphic` | `emerald-400` | `emerald-600` |
| `--apothem-accent-text` | `emerald-400` | `emerald-700` |
| `--apothem-accent-strong` | `emerald-500` | `emerald-700` |
| `--apothem-success` | `emerald-400` | `emerald-700` |
| `--apothem-warning` | `amber-400` | `amber-700` |
| `--apothem-danger` | `red-400` | `red-700` |
| `--apothem-info` | `sky-400` | `sky-700` |

Use `accent-graphic` for icons, borders and the mark, and `accent-text` for text and
links. On a light surface one emerald step cannot do both.

### Contrast

WCAG 2.1 AA needs 4.5:1 for normal text, and 3:1 for large text and graphics.

| Foreground | Background | Ratio | Use |
|------------|------------|------:|-----|
| `slate-50` | `slate-900` | 17.1:1 | Text, dark |
| `slate-300` | `slate-900` | 11.0:1 | Muted text, dark |
| `slate-400` | `slate-900` | 6.9:1 | Subtle text, dark |
| `emerald-400` | `slate-900` | 9.3:1 | Links and accents, dark |
| `slate-900` | `slate-50` | 17.1:1 | Text, light |
| `slate-600` | `slate-50` | 7.7:1 | Muted text, light |
| `slate-500` | `slate-50` | 4.5:1 | Subtle text, light |
| `emerald-700` | `slate-50` | 5.2:1 | Links, light |
| `emerald-600` | `slate-50` | 3.6:1 | Graphics only, light |

`emerald-500` on white is 2.5:1. Use it only as a graphic on a dark surface.

## Typography

No font files are shipped: the stacks fall back to system fonts, and SVG text uses them too.

- **Sans:** `Inter, Segoe UI, system-ui, -apple-system, Helvetica Neue, Arial, sans-serif`
- **Mono:** `JetBrains Mono, SFMono-Regular, Consolas, Liberation Mono, monospace`

| Token | rem | px | Use |
|-------|-----|----|-----|
| `--apothem-font-size-0` | 0.75 | 12 | Fine print, chips |
| `--apothem-font-size-1` | 0.875 | 14 | Captions, secondary text |
| `--apothem-font-size-2` | 1 | 16 | Body |
| `--apothem-font-size-3` | 1.25 | 20 | Lead, h4 |
| `--apothem-font-size-4` | 1.5625 | 25 | h3 |
| `--apothem-font-size-5` | 1.9531 | 31 | h2 |
| `--apothem-font-size-6` | 2.4414 | 39 | h1 |
| `--apothem-font-size-7` | 3.0518 | 49 | Display |

From size 2 up, each size is 1.25 times the one before.

| Token | Values |
|-------|--------|
| `--apothem-font-weight-*` | `regular` 450, `medium` 550, `semibold` 650, `bold` 760 |
| `--apothem-leading-*` | `tight` 1.15, `snug` 1.35, `normal` 1.5, `relaxed` 1.7 |
| `--apothem-tracking-*` | `tight` -0.01em, `normal` 0, `wide` 0.02em |

## Spacing, radius and elevation

| Token | Values |
|-------|--------|
| `--apothem-space-*` | 1, 2, 3, 4, 6, 8, 12 and 16, each times 4 px: `space-4` is 16 px |
| `--apothem-radius-*` | `0` none, `1` 4 px (chips, inline code), `2` 8 px (buttons, inputs), `3` 12 px (cards), `4` 20 px (panels), `full` |
| `--apothem-shadow-*` | `0` none, then `1` to `4`. Dark mode adds a 1 px highlight along the top edge; light mode uses softer shadows without it |

## Using the tokens

```css
@import url("./design-tokens.css");

.button {
  background: var(--apothem-accent-graphic);
  color: var(--apothem-surface);
  padding: var(--apothem-space-2) var(--apothem-space-4);
  border-radius: var(--apothem-radius-2);
  font: var(--apothem-font-weight-semibold) var(--apothem-font-size-2) / var(--apothem-leading-snug) var(--apothem-font-sans);
}
```

Without a `data-theme` attribute, the page follows the system setting. Set
`data-theme="light"` or `data-theme="dark"` to choose the colors yourself; the shadows
still follow the system. In the JSON file, tokens refer to each other as
`{color.slate.900}`, which your build tool resolves.
