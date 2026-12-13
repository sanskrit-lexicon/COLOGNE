"""Regression tests for MEDIUM and LOW findings from the 02.12.2026 bug hunt."""

import sys
import types

import pytest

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


def test_update_keeps_inserted_line_when_new_follows_on_same_line(tmp_path):
    """L-8: a later ``new`` on the same input line must not drop an ``ins``."""
    from cologne_tools.changes import update

    src = tmp_path / "in.txt"
    src.write_text("alpha\nbeta\n", encoding="utf-8")
    chg = tmp_path / "chg.txt"
    chg.write_text(
        "1 old alpha\n1 ins inserted\n1 old alpha\n1 new replaced\n",
        encoding="utf-8",
    )
    out = tmp_path / "out.txt"
    update(str(src), str(chg), str(out))
    assert out.read_text(encoding="utf-8").splitlines() == [
        "replaced",
        "inserted",
        "beta",
    ]


def test_update_keeps_inserted_line_when_del_follows_on_same_line(tmp_path):
    """L-8: a later ``del`` on the same input line must not drop an ``ins``."""
    from cologne_tools.changes import update

    src = tmp_path / "in.txt"
    src.write_text("alpha\nbeta\n", encoding="utf-8")
    chg = tmp_path / "chg.txt"
    chg.write_text(
        "1 old alpha\n1 ins inserted\n1 old alpha\n1 del \n",
        encoding="utf-8",
    )
    out = tmp_path / "out.txt"
    update(str(src), str(chg), str(out))
    assert out.read_text(encoding="utf-8").splitlines() == ["inserted", "beta"]


def test_gather_open_tags_strips_self_closing_slash(tmp_path):
    """L-9: <pb/> counts as ``pb``, not ``pb/``."""
    from cologne_tools.xml_tags import gather_open_tags

    sample = tmp_path / "dict.txt"
    sample.write_text('<L>1\n<pb/>\n<div n="1"/>\n<LEND>\n', encoding="utf-8")
    assert gather_open_tags(str(sample)) == {"pb": 1, "div": 1}


def test_gather_open_tags_name_semantics(tmp_path):
    """Tag names end at the first space; closing/empty/unclosed forms are pinned."""
    from cologne_tools.xml_tags import gather_open_tags

    sample = tmp_path / "dict.txt"
    sample.write_text(
        "<L>1\n"
        '<chg n="1">x</chg> <a/b> < foo> <> <pb\n'
        "<LEND>\n",
        encoding="utf-8",
    )
    # ``</chg>`` is a closing tag (skipped); ``<a/b>`` keeps the inner slash;
    # ``< foo>`` and ``<>`` are malformed empty-name tags and are no longer
    # counted (13-12-2026, docs/specs/PERF_TAG_SCAN.md); an unclosed ``<pb`` is
    # not a tag.
    assert gather_open_tags(str(sample)) == {"chg": 1, "a/b": 1}


def test_unicode_audit_handles_unnamed_codepoints(tmp_path):
    """MEDIUM-6: C1 controls and private-use characters must not crash."""
    from cologne_tools.unicode_audit import (
        filter_by_unicode_prefix,
        format_summary_tsv_lines,
        summarize_dictionaries,
        write_extended_ascii_report,
    )

    counts = {"\x80": 1, "\ue000": 2}
    out = tmp_path / "ea.txt"
    write_extended_ascii_report(str(out), counts)
    assert "NO NAME" in out.read_text(encoding="utf-8")

    eacodes = summarize_dictionaries([("md", counts)])
    assert filter_by_unicode_prefix(eacodes, ("GREEK",)) == {}
    assert set(filter_by_unicode_prefix(eacodes, ("GREEK",), invert=True)) == set(counts)
    nchars, lines = format_summary_tsv_lines(eacodes)
    assert nchars == 2
    assert all("NO NAME" in line for line in lines[1:])


def test_xmlvalidate_exit_code_reflects_dtd_result(tmp_path):
    """MEDIUM-7: invalid XML must not exit 0."""
    pytest.importorskip("lxml")
    xmlvalidate = load_script("enhancements/code/xmlvalidate.py", "xmlvalidate_test")

    dtd = tmp_path / "t.dtd"
    dtd.write_text("<!ELEMENT root (a)>\n<!ELEMENT a EMPTY>\n", encoding="utf-8")
    good = tmp_path / "good.xml"
    good.write_text("<root><a/></root>", encoding="utf-8")
    bad = tmp_path / "bad.xml"
    bad.write_text("<root><b/></root>", encoding="utf-8")

    assert xmlvalidate.main([str(good), str(dtd)]) == 0
    assert xmlvalidate.main([str(bad), str(dtd)]) == 1
