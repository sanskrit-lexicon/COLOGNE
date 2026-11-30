"""Compatibility shim — the canonical implementation is ``iast/transcoder.py``.

This file used to be a divergent ~390-line copy whose FSM tables resolved to
``stardict/data/transcoder/`` (a directory that does not exist), so a missing
table silently returned the input unchanged. Keep the ``import transcoder``
contract for legacy callers such as ``make_babylon.py``, but delegate every
function to the single maintained source so fixes cannot drift between copies.
"""

import os
import runpy

_CANONICAL = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "iast", "transcoder.py")
)
globals().update(runpy.run_path(_CANONICAL, run_name="cologne_iast_transcoder"))
