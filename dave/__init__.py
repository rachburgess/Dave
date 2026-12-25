"""Dave - scientific command-line calculator.

Version 1.0.9

Importing :mod:`dave` exposes the public calculator API.

Basic usage::

    import dave

    # Basic math
    dave.bmi(70, 1.75)
    dave.summation("k**2", 1, 5, "k")

    # Statistics
    dave.mean([1, 2, 3, 4, 5])

    # Matrix math
    dave.matrix_multiply([[1, 2], [3, 4]], [[5, 6], [7, 8]])

    # Weather
    dave.vapor_pressure_deficit(25, 60)

    # Molecular
    dave.molecular_weight('H2O')

    # Thermodynamics
    dave.gibbs_free_enthalpy(100, 50, 300)

    # Biopython
    dave.dna_to_rna('ATCG')

    # Kinetics
    dave.half_life_first_order(0.693)

    # For a complete list of functions, type: help(dave)

The Elemental interpreter lives in :mod:`dave.Dave`.
"""

from __future__ import annotations

import sys

from . import dave as _calculator
from .dave import *  # noqa: F401,F403

VERSION = "1.0.9"


def get_platform() -> str:
    """Get the current platform."""
    mapping = {
        "win32": "windows",
        "darwin": "macos",
        "linux": "linux",
        "android": "android",
    }
    return mapping.get(sys.platform, f"unknown ({sys.platform})")


__all__ = [
    "VERSION",
    "get_platform",
    *sorted(name for name in vars(_calculator) if not name.startswith("_")),
]
