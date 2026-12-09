"""Regression tests for MEDIUM and LOW findings from the 02.12.2026 bug hunt."""

import sys
import types

from conftest import ROOT, load_script

from cologne_tools.unicode_audit import count_extended_ascii


def test_make_md_sanitizes_slash_in_headword(tmp_path, monkeypatch):
    if "indic_transliteration" not in sys.modules:
        fake_pkg = types.ModuleType("indic_transliteration")
        fake_pkg.sanscript = types.SimpleNamespace(transliterate=lambda s, *_: s)
        monkeypatch.setitem(sys.modules, "indic_transliteration", fake_pkg)

    make_md = load_script("makemd/make_md.py", "make_md_test")
    monkeypatch.chdir(tmp_path)
    make_md.create_md({"aर/": [("a/", "a/", "1", "2", "text")]}, "md")

    written = tmp_path / "MD" / "md" / "aर_.md"
    assert written.is_file()
    content = written.read_text(encoding="utf-8")
    assert "title: aर/\n" in content


def test_scanparse_yields_trailing_group():
    scanparse = load_script("enhancements/code/scanparse.py", "scanparse_test")
    lines = [
        "1-2:a:b:c",
        "scan found here",
        "3-4:d:e:f",
        "other note",
        "5-6:g:h:i",
        "scan note for LAST item",
    ]
    groups = list(scanparse.generate_items(lines))
    assert len(groups) == 3
    assert groups[-1] == ["5-6:g:h:i", "scan note for LAST item"]


def test_count_extended_ascii_keeps_first_line_when_it_is_a_metaline():
    lines = ["<L>1 ¦", "body β", "<LEND>"]
    assert count_extended_ascii(lines) == {"¦": 1, "β": 1}


def test_slp1_iast_does_not_emit_bogus_chk_line_and_returns_count(tmp_path, capsys):
    sys.path.insert(0, str(ROOT / "iast"))
    try:
        slp1_iast = load_script("iast/slp1_iast.py", "slp1_iast_test")
    finally:
        sys.path.remove(str(ROOT / "iast"))

    out = tmp_path / "out.txt"
    recs = [slp1_iast.INOUT("a", "a")]
    slp1_iast.write_recs(str(out), recs)
    captured = capsys.readouterr().out
    assert "possible problems found -- see CHK" not in captured
    assert slp1_iast.check1_invert(recs) == 0


def test_xmltag_catall_matches_redo_all_codes():
    redo = (ROOT / "xmltag" / "redo_all.sh").read_text(encoding="utf-8")
    cat = (ROOT / "xmltag" / "catall.sh").read_text(encoding="utf-8")
    for code in ("ap", "pd", "pwkvn", "lrv", "abch", "acph", "acsj", "fri"):
        assert code in redo
        assert code in cat
