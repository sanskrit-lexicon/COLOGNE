"""Verify reference, inventory, and governance ownership docs stay in sync with taxonomy."""

import csv

from conftest import ROOT

TAXONOMY_CSV = ROOT / "docs" / "cleanup" / "taxonomy_proposals.csv"
OWNERSHIP_DOCS = ROOT / "docs" / "REFERENCE_OWNERSHIP.md"

TARGET_LIFECYCLES = {"reference-doc", "external-inventory", "repo-governance"}


def _load_taxonomy_rows():
    with TAXONOMY_CSV.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def test_all_reference_inventory_and_governance_files_exist_and_are_documented():
    assert OWNERSHIP_DOCS.is_file()
    docs_text = OWNERSHIP_DOCS.read_text(encoding="utf-8")

    rows = [r for r in _load_taxonomy_rows() if r["lifecycle"] in TARGET_LIFECYCLES]
    assert len(rows) == 33

    doc_owners = [r for r in rows if r["human_decision"] == "document-owner"]
    assert len(doc_owners) == 6

    missing = [r["path"] for r in rows if not (ROOT / r["path"]).is_file()]
    assert missing == []

    for r in doc_owners:
        assert r["path"] in docs_text

    for r in rows:
        if r["lifecycle"] == "repo-governance" or r["path"] == "ARCHITECTURE_REVIEW.md":
            assert r["path"] in docs_text

    for area in (
        "aws/awsintro.txt",
        "aws/aws_*.txt",
        "misc/",
        "Cologne Digital Sanskrit Dictionaries Harvard Bibliography.pdf",
        "Sandhi-Table-27.04.15-Likhushina-ed.doc",
        "Sandhi-Table-27.04.15-Likhushina-ed.pdf",
    ):
        assert area in docs_text


def test_document_owner_headers_record_status_and_safety_notes():
    xss = (ROOT / "xsswork" / "readme.txt").read_text(encoding="utf-8")
    api = (ROOT / "api" / "readme.md").read_text(encoding="utf-8")
    new_dict = (ROOT / "readme_new_dict_addition.md").read_text(encoding="utf-8")

    assert "HISTORICAL SECURITY NOTE" in xss
    assert "Do NOT copy the str_replace blacklist" in xss
    assert "HISTORICAL / UNFINALIZED DESIGN SPEC" in api
    assert "CANONICAL RUNBOOK" in new_dict
