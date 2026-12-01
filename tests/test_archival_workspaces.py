"""Verify full 270-row archival-issue coverage and docs/ARCHIVAL_WORKSPACES.md parity."""

import csv

from conftest import ROOT

TAXONOMY_CSV = ROOT / "docs" / "cleanup" / "taxonomy_proposals.csv"
ARCHIVAL_DOCS = ROOT / "docs" / "ARCHIVAL_WORKSPACES.md"
ISSUES_DIR = ROOT / "issues"
# Added in #504 after the 464-row taxonomy snapshot was frozen.
POST_TAXONOMY_ISSUES_DOCS = {"issues/README.md"}


def _load_taxonomy_rows():
    with TAXONOMY_CSV.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def test_all_270_archival_issue_rows_exist_and_are_documented():
    assert ARCHIVAL_DOCS.is_file()
    docs_text = ARCHIVAL_DOCS.read_text(encoding="utf-8")

    archival_rows = [
        row for row in _load_taxonomy_rows() if row["lifecycle"] == "archival-issue"
    ]
    assert len(archival_rows) == 270
    assert all(row["human_decision"] == "archive-no-refactor" for row in archival_rows)

    missing = [row["path"] for row in archival_rows if not (ROOT / row["path"]).is_file()]
    assert missing == []

    for sub in sorted(p.name for p in ISSUES_DIR.iterdir() if p.is_dir()):
        assert f"issues/{sub}/" in docs_text

    for non_issue_target in (
        "eascii/eachanges-degree/",
        "enhancements/autocomplete/",
        "enhancements/issue10/hw11.txt",
    ):
        assert non_issue_target in docs_text


def test_issues_tree_has_no_untracked_files_beyond_taxonomy_and_readme():
    csv_issues = {
        row["path"] for row in _load_taxonomy_rows() if row["path"].startswith("issues/")
    }
    disk_issues = {
        path.relative_to(ROOT).as_posix()
        for path in ISSUES_DIR.rglob("*")
        if path.is_file()
    }
    assert disk_issues - POST_TAXONOMY_ISSUES_DOCS == csv_issues
