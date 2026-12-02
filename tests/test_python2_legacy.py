"""Slice 6: the needed workflow runs on Python 3; the rest are marked retired."""

import shutil
import subprocess
import sys

from conftest import FIXTURES, ROOT

RETIRED = (
    "enhancements/code/updateByLine_python2.py",
    "enhancements/issue10/levenshtein.py",
    "enhancements/issue10/suggest.py",
)


def _make_sandbox(tmp_path, with_table):
    """Reproduce the stardict/ + iast/ layout the exporter relies on."""
    (tmp_path / "stardict").mkdir()
    (tmp_path / "iast").mkdir()
    (tmp_path / "output").mkdir()
    for name in ("make_babylon.py", "transcoder.py"):
        shutil.copy(ROOT / "stardict" / name, tmp_path / "stardict" / name)
    shutil.copy(ROOT / "iast" / "transcoder.py", tmp_path / "iast" / "transcoder.py")
    if with_table:
        shutil.copy(FIXTURES / "tables" / "slp1_deva.xml", tmp_path / "iast" / "slp1_deva.xml")
    dic = tmp_path / "dicts" / "md" / "mdxml" / "xml"
    dic.mkdir(parents=True)
    shutil.copy(FIXTURES / "mini_babylon.xml", dic / "md.xml")
    return tmp_path


def _run_export(sandbox):
    return subprocess.run(
        [sys.executable, "stardict/make_babylon.py", "dicts", "md"],
        cwd=sandbox,
        capture_output=True,
        text=True,
    )


def test_make_babylon_runs_under_python3(tmp_path):
    sandbox = _make_sandbox(tmp_path, with_table=True)
    result = _run_export(sandbox)
    assert result.returncode == 0, result.stderr
    out = (sandbox / "output" / "md.babylon").read_text(encoding="utf-8")
    assert "राम" in out  # slp1 'rAm' transcoded through the shimmed table
    assert "is a test entry" in out


def test_missing_table_fails_before_writing_partial_output(tmp_path):
    sandbox = _make_sandbox(tmp_path, with_table=False)
    result = _run_export(sandbox)
    assert result.returncode != 0
    assert "Missing transcoder table(s) slp1_deva.xml" in result.stderr
    assert not (sandbox / "output" / "md.babylon").exists()


def test_make_babylon_creates_missing_output_dir(tmp_path):
    sandbox = _make_sandbox(tmp_path, with_table=True)
    shutil.rmtree(sandbox / "output")
    result = _run_export(sandbox)
    assert result.returncode == 0, result.stderr
    assert (sandbox / "output" / "md.babylon").is_file()


def test_unneeded_legacy_scripts_are_explicitly_marked_retired():
    for relative in RETIRED:
        assert "RETIRED (cleanup slice #484" in (ROOT / relative).read_text(encoding="utf-8")
