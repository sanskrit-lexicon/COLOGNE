"""Verify docs/script_inventory.md covers every non-archival .py/.sh script."""

from conftest import ROOT

SCRIPT_INVENTORY = ROOT / "docs" / "script_inventory.md"
ARCHIVAL_PREFIXES = (
    "issues/407/",
    "issues/issue42",
    "issues/issue43",
    "eascii/eachanges-degree/",
)
IGNORED_PREFIXES = ("tests/", ".git/", "build/")


def test_every_non_archival_script_is_listed_in_inventory():
    assert SCRIPT_INVENTORY.is_file()
    inventory_text = SCRIPT_INVENTORY.read_text(encoding="utf-8")

    missing = []
    count = 0
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.suffix not in (".py", ".sh"):
            continue
        rel = path.relative_to(ROOT).as_posix()
        if rel.startswith(IGNORED_PREFIXES) or rel.startswith(ARCHIVAL_PREFIXES):
            continue
        count += 1
        if f"`{rel}`" not in inventory_text:
            missing.append(rel)

    assert count == 49
    assert missing == [], f"Scripts missing from docs/script_inventory.md: {missing}"
