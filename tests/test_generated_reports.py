"""Verify generated-report markings stay synchronized with cleanup taxonomy."""

import csv
from pathlib import Path

from conftest import ROOT

TAXONOMY_CSV = ROOT / "docs" / "cleanup" / "taxonomy_proposals.csv"
GITATTRIBUTES = ROOT / ".gitattributes"
GENERATED_DOCS = ROOT / "docs" / "GENERATED_REPORTS.md"


def _parse_generated_patterns():
    patterns = []
    for raw_line in GITATTRIBUTES.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if "linguist-generated=true" in parts[1:]:
            patterns.append(parts[0])
    return patterns


def test_gitattributes_marks_all_taxonomy_generated_reports():
    assert GITATTRIBUTES.is_file()
    assert GENERATED_DOCS.is_file()

    with TAXONOMY_CSV.open(newline="", encoding="utf-8") as handle:
        expected = sorted(
            row["path"]
            for row in csv.DictReader(handle)
            if row["human_decision"] == "mark-generated"
        )

    assert len(expected) == 90

    patterns = _parse_generated_patterns()
    matched = sorted(
        {
            path.relative_to(ROOT).as_posix()
            for pattern in patterns
            for path in ROOT.glob(pattern)
        }
    )

    assert matched == expected
