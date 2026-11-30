"""Provenance guards for archival issue workspaces (#481)."""

import csv
from pathlib import Path

from conftest import ROOT

TAXONOMY_CSV = ROOT / "docs" / "cleanup" / "taxonomy_proposals.csv"
ISSUES_README = ROOT / "issues" / "README.md"

ARCHIVAL_DIRS = (
    "407",
    "issue422",
    "issue423",
    "issue424",
    "issue425",
    "issue426",
    "issue427",
    "issue428",
    "issue429",
    "issue431",
    "issue432",
    "issue438",
)
PROTOTYPE_DIRS = ("issue441", "issue442", "issue443", "issue445")


def test_archival_issue_files_remain_intact_on_disk():
    with TAXONOMY_CSV.open(newline="", encoding="utf-8") as handle:
        issues_rows = [
            row for row in csv.DictReader(handle) if row["top_level"] == "issues"
        ]

    archival = [r for r in issues_rows if r["human_decision"] == "archive-no-refactor"]
    prototypes = [r for r in issues_rows if r["human_decision"] == "promote-or-sunset"]

    assert len(archival) == 248
    assert len(prototypes) == 17
    assert len(archival) + len(prototypes) == len(issues_rows)

    missing = [r["path"] for r in archival if not (ROOT / r["path"]).is_file()]
    assert missing == [], f"Archival files missing from provenance tree: {missing}"


def test_issues_readme_documents_policy_and_all_subdirectories():
    assert ISSUES_README.is_file()
    text = ISSUES_README.read_text(encoding="utf-8")
    assert "archive-no-refactor" in text
    assert "#481" in text
    assert "#485" in text

    for name in ARCHIVAL_DIRS + PROTOTYPE_DIRS:
        assert f"{name}/" in text, f"issues/README.md missing directory {name}/"
