"""Dave - scientific command-line calculator.

Importing :mod:`dave` exposes the public calculator API from
``dave_macos.py`` directly::

    import dave

    dave.bmi(70, 1.75)
    dave.summation("k**2", 1, 5, "k")

The Elemental interpreter lives in :mod:`dave.Dave`.
"""

from __future__ import annotations

import sys

from . import dave_macos as _calculator
from .dave_macos import *  # noqa: F401,F403

VERSION = "1.0.4"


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
