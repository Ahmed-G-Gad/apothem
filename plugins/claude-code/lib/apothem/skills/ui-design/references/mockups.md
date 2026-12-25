# Mockups

Reference for the [`ui-design`](../SKILL.md) skill, mockup mode. Mockups let the user choose a direction by clicking through real screens instead of reading a description. They are quick, throwaway, and never shipped as they are.

## Contents

- [1. When to offer them](#1-when-to-offer-them)
- [2. Variants](#2-variants)
- [3. Building a mockup](#3-building-a-mockup)
- [4. Checking and comparing](#4-checking-and-comparing)
- [5. The pick becomes the spec](#5-the-pick-becomes-the-spec)

## 1. When to offer them

- On `--mockup`.
- When `dev-toolkit` starts a complex project that has an interface, before its spec is frozen.
- When the intake (SKILL Step 1) leaves the tone or the layout open and the user cannot choose from words alone.

Skip them when `DESIGN.md` already fixes the direction, unless the user asks.

## 2. Variants

Build the number of variants the `ui.mockup_variants` setting gives (default 3). Make them clearly different: each takes a different direction from [direction and themes](direction-and-themes.md) or a different page shape from [page shapes](page-shapes.md), not three shades of one idea. Name each variant by its direction in two or three words, and write one line on who it suits and what it gives up.

## 3. Building a mockup

- One self-contained HTML file per variant, with its styles inline and no build step, so it opens straight from disk in any browser.
- Use the user's real material from intake. A missing item is a sized, labelled placeholder, never invented copy, figures, or logos ([copy and honesty](copy-and-honesty.md)).
- Make the key flow clickable: the main screen, one step into the core task, and one empty or error state. Links and buttons that lead nowhere say so on click.
- Meet the baseline in the [rule catalog](rule-catalog.md) for contrast, focus visibility, and readable type, even in a throwaway file; a mockup that fails them misleads the choice.
- Save the files under `<project-root>/.apothem/ui-design/mockups/`, with an index page that links every variant side by side.

## 4. Checking and comparing

Open each variant in a browser at a phone width and a desktop width, and once with the keyboard alone. Fix anything clipped, overlapping, or unreachable before showing it. Then show the index page and ask the user to pick through the structured-inquiry channel: one option per variant with its one-line trade-off, a recommended pick with the reason, and an option to combine named parts of several.

## 5. The pick becomes the spec

Write the chosen variant into the front-end part of the spec: the direction, the page shape, the token decisions it implies (type, colour, spacing, radii), the flow it shows, and every placeholder still awaiting material. When `dev-toolkit` routed here, hand that section back to its spec. The build then runs through SKILL Steps 3 to 7 as usual; the mockup file itself is a reference, not a starting point to copy from. Keep the unchosen variants in the mockups folder until the build is reviewed, then they may be removed with the user's agreement.
