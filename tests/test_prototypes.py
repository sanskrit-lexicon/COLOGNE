"""Verify prototype sunset documentation and entry-point notices stay synchronized."""

import csv

from conftest import ROOT

TAXONOMY_CSV = ROOT / "docs" / "cleanup" / "taxonomy_proposals.csv"
PROTOTYPE_DOCS = ROOT / "docs" / "PROTOTYPES.md"

PROTOTYPE_ENTRY_POINTS = (
    "issues/issue441/readme.md",
    "issues/issue442/transform_to_babylon.py",
    "issues/issue443/searchHighlight.js",
    "issues/issue445/readme.md",
    "issues/issue445/serve_api.py",
    "enhancements/autocomplete/listsanhw1.py",
    "enhancements/issue10/hw1list.py",
)


def _load_prototype_rows():
    with TAXONOMY_CSV.open(newline="", encoding="utf-8") as handle:
        return [
            row
            for row in csv.DictReader(handle)
            if row["human_decision"] == "promote-or-sunset"
        ]


def test_all_19_prototype_files_exist_and_are_documented():
    assert PROTOTYPE_DOCS.is_file()
    docs_text = PROTOTYPE_DOCS.read_text(encoding="utf-8")

    rows = _load_prototype_rows()
    assert len(rows) == 19
    assert all(row["lifecycle"] == "prototype" for row in rows)

    missing = [row["path"] for row in rows if not (ROOT / row["path"]).is_file()]
    assert missing == []

    for area in (
        "issues/issue441/",
        "issues/issue442/",
        "issues/issue443/",
        "issues/issue445/",
        "enhancements/autocomplete/listsanhw1.py",
        "enhancements/issue10/hw1list.py",
    ):
        assert area in docs_text


def test_prototype_entry_points_carry_sunset_or_retired_notices():
    for relative in PROTOTYPE_ENTRY_POINTS:
        text = (ROOT / relative).read_text(encoding="utf-8")
        assert "#485" in text
        assert "docs/PROTOTYPES.md" in text
        assert "SUNSET" in text or "RETIRED" in text

    for p1_file in ("issues/issue445/readme.md", "issues/issue445/serve_api.py"):
        assert "DO NOT DEPLOY" in (ROOT / p1_file).read_text(encoding="utf-8")
