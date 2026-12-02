"""Facade re-exporting the canonical FSM transcoder in ``iast/transcoder.py``."""

import importlib.util
from pathlib import Path

_CANONICAL_PATH = Path(__file__).resolve().parents[1] / "iast" / "transcoder.py"


def _load_canonical():
    spec = importlib.util.spec_from_file_location("_cologne_iast_transcoder", _CANONICAL_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_impl = _load_canonical()
transcoder_get_dir = _impl.transcoder_get_dir
transcoder_set_dir = _impl.transcoder_set_dir
transcoder_processString = _impl.transcoder_processString
transcoder_processElements = _impl.transcoder_processElements
