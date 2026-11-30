"""End-to-end CLI smoke tests: the three scripts must run from the repo root."""

import subprocess
import sys

from conftest import FIXTURES, ROOT

def run(script, *args):
    result = subprocess.run(
        [sys.executable, str(ROOT / script), *(str(a) for a in args)],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"{script} failed: {result.stderr}"
    return result


def test_update_by_line_cli(tmp_path):
    out = tmp_path / "out.txt"
    result = run(
        "enhancements/code/updateByLine.py",
        FIXTURES / "mini_input.txt",
        FIXTURES / "mini_changes.txt",
        out,
    )
    assert out.read_text(encoding="utf-8").splitlines()[0] == "LINE-ONE"
    assert "3 change transactions" in result.stdout


def test_xmltag_cli(tmp_path):
    out = tmp_path / "tags.txt"
    run("xmltag/xmltag.py", FIXTURES / "mini_dict.txt", out)
    assert out.read_text(encoding="utf-8").splitlines() == ["<> 1", "<b> 3", "<i> 1"]


def test_eascii_cli(tmp_path):
    out = tmp_path / "ea.txt"
    run("eascii/ea.py", FIXTURES / "mini_dict.txt", out)
    text = out.read_text(encoding="utf-8")
    assert "GREEK SMALL LETTER BETA" in text
    assert "GREEK SMALL LETTER GAMMA" in text
    assert "GREEK SMALL LETTER DELTA" in text
