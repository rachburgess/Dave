"""Lazy bridge to the import-safe legacy Dave scientific calculator."""

import importlib.util
import inspect
import sys
from pathlib import Path
from types import ModuleType

_LEGACY_MODULE: ModuleType | None = None
_LEGACY_MODULE_NAME = "_dave_legacy_calculator"


def _load_legacy_module() -> ModuleType:
    global _LEGACY_MODULE
    if _LEGACY_MODULE is None:
        path = Path(__file__).resolve().parent.parent / "dave_macos.py"
        spec = importlib.util.spec_from_file_location(_LEGACY_MODULE_NAME, path)
        if spec is None or spec.loader is None:
            raise ImportError(f"Could not load Dave's calculator module at {path}")

        module = importlib.util.module_from_spec(spec)
        sys.modules[_LEGACY_MODULE_NAME] = module
        try:
            spec.loader.exec_module(module)
        except Exception:
            del sys.modules[_LEGACY_MODULE_NAME]
            raise

        exports = getattr(module, "variables", None)
        if not isinstance(exports, dict):
            del sys.modules[_LEGACY_MODULE_NAME]
            raise RuntimeError("The legacy Dave calculator has no function registry")
        _LEGACY_MODULE = module
    return _LEGACY_MODULE


def load_scientific_exports() -> dict[str, object]:
    module = _load_legacy_module()
    exports = module.variables.copy()
    for name, value in vars(module).items():
        if (
            not name.startswith("_")
            and name != "main"
            and inspect.isfunction(value)
            and value.__module__ == module.__name__
        ):
            exports.setdefault(name, value)
    return exports


def run_legacy_calculator() -> None:
    module = _load_legacy_module()
    module.main()
