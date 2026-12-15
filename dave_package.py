"""PyPI-friendly import and command-line facade for Dave.

The scientific functions are loaded lazily from Dave's packaged calculator,
so importing this module does not start the interactive prompt.

Examples::

    from dave_package import derivative, scientific_constant

    derivative("x**3")
    scientific_constant("boltzmann_constant")

    import dave_package
    dave_package.main(["--help"])
"""

from __future__ import annotations

from functools import lru_cache
from importlib import import_module
from typing import Any

from dave import VERSION as __version__


@lru_cache(maxsize=1)
def _scientific_exports() -> dict[str, Any]:
    """Load Dave's registered scientific API on first use."""
    from dave.Dave.science import load_scientific_exports

    return load_scientific_exports()


def run_calculator() -> None:
    """Start Dave's full interactive scientific calculator."""
    from dave.Dave.science import run_legacy_calculator

    run_legacy_calculator()


def main(arguments: list[str] | None = None) -> int:
    """Run Dave's Elemental prompt or a saved ``.el`` program."""
    from dave.Dave.elemental import main as elemental_main

    return elemental_main(arguments)


def __getattr__(name: str) -> Any:
    """Expose the full scientific function registry as module attributes."""
    if name == "science":
        return import_module("dave.Dave.science")
    if name == "variables":
        return _scientific_exports()
    if name == "__all__":
        return sorted(_scientific_exports()) + [
            "__version__",
            "main",
            "run_calculator",
            "science",
            "variables",
        ]

    exports = _scientific_exports()
    try:
        return exports[name]
    except KeyError as error:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}") from error


def __dir__() -> list[str]:
    """List Dave's registered scientific functions and constants."""
    return sorted(set(globals()) | set(_scientific_exports()) | {
        "science",
        "variables",
    })


if __name__ == "__main__":
    raise SystemExit(main())
