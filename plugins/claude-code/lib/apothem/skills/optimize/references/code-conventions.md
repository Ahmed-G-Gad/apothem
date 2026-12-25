# Code Conventions for Optimization Work

Reference for the [`optimize`](../SKILL.md) skill. Code written for a model, a solve, or a benchmark follows the project's own conventions first; where the project has none for these points, apply the ones below. They hold in any language.

## Contents

- [Layout](#layout)
- [Documentation comments](#documentation-comments)
- [Inline comments](#inline-comments)
- [Reproducibility](#reproducibility)

## Layout

Keep four parts apart, each in its own function or module:

1. **Data loading** — reads the instance from files, with units checked on entry.
2. **Model building** — turns data into variables, objective, and constraints; knows nothing about any one solver where the language makes that cheap.
3. **Solving** — calls the solver with the settings (`optimize.device`, `optimize.time_limit`, `optimize.gap_tolerance`, the seed) passed in, never fixed in the code.
4. **Checking** — recomputes the objective and every constraint from the returned values without the solver, so a solver fault cannot pass its own check.

Settings arrive as parameters or from the project's configuration file. A number that a user might want to change is never written inline.

## Documentation comments

Each module, class, and public function carries a documentation comment in the form the language uses. Use one style per file and keep it in step with the signature: a renamed, added, or removed parameter changes the comment in the same edit.

- **Module header:** one or two sentences on what the file is for. No licence line, author, or date banner; the project's licence and its version control carry those.
- **Summary line:** what the function or class does, in one sentence. For a method from the literature, name the method and its family.
- **Parameters:** each with its type, its allowed range in one notation used throughout the file, its default, and its unit.
- **Returns:** each returned value with its type and meaning; label each one when there are several.
- **Raises:** every error the function can raise and the condition that raises it.
- **Example:** a short runnable example that builds a tiny instance, solves it, and shows the expected result, in the language's doctest or example form.
- **References:** the source of any published method, with authors, year, title, venue, and a persistent identifier.
- **Notes:** design choices, and every place the code departs from the published method, with the reason.
- **Attributes:** for a class, each public attribute with its type and meaning.

## Inline comments

- Explain why, not what. A comment that repeats the code is removed.
- Tie each constraint and each objective term in the code to the numbered equation or named constraint in the written model, so a reader can check one against the other.
- Mark groups of steps in a long routine with one short heading comment each.
- Write comments in one language throughout the project.

## Reproducibility

- Record the seed, the solver and its version, the settings, the hardware, and the instance file for every reported run, beside the results.
- Write results to a data file and build tables and figures from that file.
- A script that produced a reported number can be re-run alone, from a clean checkout, to produce the same number within the stated tolerance.
