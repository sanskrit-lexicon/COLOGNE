"""Unit tests for the shared cologne_tools package and wrapper parity."""

import re

from conftest import FIXTURES, load_script

import cologne_tools
from cologne_tools.entries import iter_entry_lines
from cologne_tools.transliteration import transcoder_processString
from cologne_tools.unicode_audit import (
    count_extended_ascii,
    filter_by_unicode_prefix,
    format_summary_tsv_lines,
    summarize_dictionaries,
)
from cologne_tools.xml_tags import count_greek_lang, gather_chg_tags, gather_open_tags


def test_iter_entry_lines_supports_body_metaline_and_skip_options():
    lines = (FIXTURES / "mini_dict.txt").read_text(encoding="utf-8").splitlines()

    body = list(iter_entry_lines(lines))
    assert body == [
        "A <b>alpha</b> and <b n=\"x\">βETA</b>",
        "<> <i>γ</i>",
        "See <b>δ</b>",
    ]

    meta_only = list(
        iter_entry_lines(
            lines,
            metaline_only=True,
            skip_first_line=True,
            skip_page_lines=True,
        )
    )
    assert meta_only == ["<L>1 root1", "<L>2 root2"]


def test_count_extended_ascii_accepts_an_iterator():
    """The scanner consumes any iterable of lines, not just a materialised list."""
    sample = ["<L>1 α", "text β γ", "<LEND>"]
    assert count_extended_ascii(iter(sample)) == count_extended_ascii(sample)


def test_unicode_audit_summary_and_easummary_wrappers(tmp_path):
    easummary = load_script("eascii/easummary.py", "easummary_mod")
    easummary_meta = load_script("eascii/easummary_meta.py", "easummary_meta_mod")

    sample = [
        "% header Ω",
        "<L>1 α",
        "text β γ",
        "<LEND>",
    ]
    assert easummary.check_ea(sample) == {"α": 1, "β": 1, "γ": 1}
    assert easummary_meta.check_ea(sample) == {"α": 1}
    assert count_extended_ascii(sample, metaline_only=True) == {"α": 1}

    agg = summarize_dictionaries([("mw", {"α": 2, "β": 1}), ("pw", {"α": 3})])
    greek = filter_by_unicode_prefix(agg, ("GREEK",))
    nrec, lines = format_summary_tsv_lines(greek, chunksize=2)
    assert nrec == 2
    assert lines[0] == "char\thex\tcount\tchar name\tdict #\tdict #"
    assert "mw    2" in lines[1]
    assert "pw    3" in lines[1]


def test_xml_tags_and_chgtag_wrapper(tmp_path):
    sample = tmp_path / "chg.txt"
    sample.write_text(
        "<L>1 k\n<chg n='1'>old</chg> and <lang n=\"greek\">α</lang>\n<LEND>\n",
        encoding="utf-8",
    )
    chgtag = load_script("xmltag/chgtag.py", "chgtag_mod")

    assert gather_open_tags(str(sample)) == {"chg": 1, "lang": 1}
    assert gather_chg_tags(str(sample)) == ["<chg n='1'>old</chg>"]
    assert chgtag.gather(str(sample)) == ["<chg n='1'>old</chg>"]
    assert count_greek_lang(str(sample)) == (1, 1)


def test_gather_open_tags_counts_opening_and_self_closing_only(tmp_path):
    sample = tmp_path / "tags.txt"
    sample.write_text(
        '<L>1 k\n<b n="x">text</b> <pb/> <i>y</i>\n<LEND>\n',
        encoding="utf-8",
    )
    assert gather_open_tags(str(sample)) == {"b": 1, "pb": 1, "i": 1}


def test_gather_open_tags_does_not_count_empty_tags(tmp_path):
    """``<>`` is malformed; the tightened regex no longer counts an empty name."""
    sample = tmp_path / "empty.txt"
    sample.write_text("<L>1 k\n<> text\n<LEND>\n", encoding="utf-8")
    assert gather_open_tags(str(sample)) == {}


def _legacy_gather_open_tags(lines):
    """The pre-13-12-2026 algorithm, kept as a reference oracle for parity."""
    rx = re.compile(r"<([^ >]*)[^>]*>")
    counts = {}
    for line in lines:
        for tag in rx.findall(line):
            tag = tag.rstrip("/")
            if tag.startswith("/"):
                continue
            counts[tag] = counts.get(tag, 0) + 1
    return counts


def test_gather_open_tags_matches_legacy_algorithm(tmp_path):
    body = [
        '<b n="x">a</b> <pb/> <i>y</i>',
        '<lang n="greek">α</lang> <chg n=\'1\'>old</chg>',
        '<a/b> <x y="z/w">text</x> <a//>',
        '<self-closing-trailing-slash/> text',
        "no tags here",
    ]
    sample = tmp_path / "parity.txt"
    sample.write_text("\n".join(["<L>1 k", *body, "<LEND>"]) + "\n", encoding="utf-8")
    assert gather_open_tags(str(sample)) == _legacy_gather_open_tags(body)


def test_cologne_tools_transliteration_facade():
    assert transcoder_processString("rAma", "slp1", "roman") == "rāma"
    assert hasattr(cologne_tools, "update")
