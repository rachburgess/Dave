# Elemental language

Elemental is a scientific scripting language in the Dave project. It uses
familiar, indentation-based syntax, but its goal is to make common scientific
work straightforward—not to implement Python or promise compatibility with it.
Programs use the `.el` extension.

## Current language

- Blocks use a colon and indentation. Four spaces are recommended; tabs are
  normalized by the interpreter.
- `true`, `false`, and `None` are the built-in literal values.
- Numbers, strings, booleans, and collections use ordinary arithmetic and
  collection behavior. Physical measurements are explicit quantities created
  with `quantity(value, unit)`; bare numbers are never assigned units.
- Strings support escaped quotes and newline escapes such as `\"` and `\n`.
  Triple-quoted strings (`"""..."""` or `'''...'''`) can span lines and contain
  either kind of quote without escaping it.
- The interpreter supports expressions, functions, classes, exceptions,
  generators, `match`, and async functions as described in the project README.
- Imports are limited to Elemental's exposed standard-library modules and
  neighboring `.el` modules, plus the lazily loaded Dave scientific API under
  `science`. Relative imports and arbitrary Python imports are not available.
- The `science` module exposes the legacy calculator's scientific function
  registry; optional packages load only when the corresponding function needs
  them. `dave calculator` opens the original calculator interface.
- The interactive prompt accepts `end` or a blank line to submit a multi-line
  block; `end` is a prompt command, not a token in a saved `.el` program.
- Unsupported constructs report an error instead of silently falling back to
  Python behavior.

Elemental does not currently provide static types, automatic unit inference,
arrays/data frames as language primitives, or Python's full object and module
systems. Those are not implied by the supported syntax.

## Quantities and units

Create a measurement and convert it explicitly:

```text
distance = quantity(1500, "m")
print(distance.to("km"))
```

Quantities expose `.value` in their current unit and `.unit` as a unit string.
Compatible quantities can be added, subtracted, compared, multiplied, divided,
and raised to integer powers. Addition and comparison reject incompatible
dimensions; conversion to incompatible units is an error. Multiplication and
division combine units (for example, `quantity(100, "m") / quantity(10, "s")`
prints `10 m/s`).

Supported units are `m`, `km`, `cm`, `mm`, `s`, `ms`, `min`, `h`, `kg`, `g`,
`mg`, `Hz`, `N`, `Pa`, `J`, `W`, `L`, `mL`, `m/s`, `km/h`, `m/s^2`, and
`kg/m^3`; common full names such as `"meters"` and `"seconds"` are accepted.
This initial set does not include temperature, arbitrary unit expressions,
uncertainty propagation, or automatic conversions.

## Dave scientific calculator

Install the Dave project, then type `dave` to start the Elemental prompt. The
legacy scientific function registry is available to programs and the prompt:

```text
import science
print(science.bmi(70, 1.75))
```

The registry includes the existing calculator's mathematics, chemistry,
astronomy, biology, data, visualization, and other scientific operations.
Optional third-party packages are not installed during startup. If a feature's
package is missing, call `science.scientific_package_status()` or use the
calculator-specific package status functions to inspect availability. Install
`dave-calculator[chemistry]` to enable Mendeleev-backed element-property features.

Use `dave program.el` to run a saved Elemental program or `dave calculator` to
open the legacy interactive calculator. From the Elemental prompt, type `dave`
to open that same calculator.

## Design direction

The scientific focus should make common tasks easier without hiding important
assumptions:

- Keep the core language small and predictable.
- Expand the explicit unit and conversion system only with documented
  dimensional rules; never infer a physical unit from a bare number.
- Provide approachable ways to work with measurements, tabular data, and plots.
- Prefer useful, source-aware diagnostics and discoverable built-in help.
- Keep optional scientific capabilities clearly distinguishable from the
  language core.

These are design goals, not claims that the current interpreter already
implements those features. Syntax and runtime behavior should be specified and
tested before new scientific conveniences are added.

## Running programs

From the repository root, run a program directly with:

```sh
python3 dave/Dave/elemental.py program.el
```

To use the module CLI, change into the `dave` package directory first:

```sh
cd dave
python3 -m Dave program.el
```

Omit `program.el` to start the interactive prompt. `python3 -m Dave --help`
shows the language guide.
