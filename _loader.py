"""
_loader.py  — placed at the project root next to app.py
Provides load_util() so any page can import utils by filename
regardless of where they are nested in the folder tree.
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).parent


def _find(filename: str) -> Path:
    matches = list(ROOT.rglob(filename))
    if not matches:
        raise FileNotFoundError(
            f"Cannot find '{filename}' anywhere under {ROOT}. "
            f"Check that the file exists."
        )
    return sorted(matches, key=lambda p: len(p.parts))[0]


def load_util(module_name: str, filename: str):
    """Load a utility module by filename, searching the whole project tree."""
    key = f"_util_{module_name}"
    if key in sys.modules:
        return sys.modules[key]
    path = _find(filename)
    spec = importlib.util.spec_from_file_location(key, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[key] = mod
    spec.loader.exec_module(mod)
    return mod