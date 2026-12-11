"""CLI ergonomics: every active tool answers ``-h`` and rejects missing args.

The positional arguments stay backward compatible with the shell workflows;
this module pins the argparse contract that was added on top of them.
"""

import importlib.util
import subprocess
import sys

import pytest

from conftest import ROOT

# script -> third-party modules imported at module load time
CLI_SCRIPTS = {
    "enhancements/code/updateByLine.py": (),
    "enhancements/code/xmlvalidate.py": ("lxml",),
    "enhancements/code/scanparse.py": (),
    "enhancements/code/unicode_dump.py": (),
    "enhancements/code/cp1252_utf8.py": (),
    "enhancements/code/utf8_cp1252.py": (),
    "iast/slp1_iast.py": (),
    "makemd/make_md.py": ("indic_transliteration",),
    "stardict/make_babylon.py": ("lxml",),
    "xmltag/xmltag.py": (),
    "xmltag/chgtag.py": (),
    "eascii/ea.py": (),
    "eascii/easummary.py": (),
    "eascii/easummary_meta.py": (),
}


def run(script, *args):
    return subprocess.run(
        [sys.executable, str(ROOT / script), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )


def skip_missing_deps(modules):
    missing = [m for m in modules if importlib.util.find_spec(m) is None]
    if missing:
        pytest.skip("missing optional dependency: " + ", ".join(missing))


@pytest.mark.parametrize("script,modules", CLI_SCRIPTS.items())
def test_help_exits_zero(script, modules):
    skip_missing_deps(modules)
    result = run(script, "-h")
    assert result.returncode == 0, result.stderr
    assert "usage:" in result.stdout


@pytest.mark.parametrize("script,modules", CLI_SCRIPTS.items())
def test_missing_args_exit_2_without_traceback(script, modules):
    skip_missing_deps(modules)
    result = run(script)
    assert result.returncode == 2
    assert "usage:" in result.stderr
    assert "Traceback" not in result.stderr
