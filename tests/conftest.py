"""Shared helpers for golden-file tests of the standalone tooling scripts.

The scripts are intentionally loaded from their original locations: slice 4
adds regression coverage *before* any import/path refactor, so no production
file is moved or edited to make it importable.
"""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).resolve().parent / "fixtures"


def load_script(relative_path, module_name):
    """Load a standalone script as a module without touching its source."""
    spec = importlib.util.spec_from_file_location(module_name, ROOT / relative_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
