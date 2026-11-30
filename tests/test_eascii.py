"""Golden test for eascii.check_ea — extended-ASCII counting inside entries."""

from conftest import FIXTURES, load_script

ea = load_script("eascii/ea.py", "eascii")


def test_check_ea_counts_only_entry_characters():
    lines = (FIXTURES / "mini_dict.txt").read_text(encoding="utf-8").splitlines()
    with_newlines = [line + "\n" for line in lines]
    assert ea.check_ea(with_newlines) == {"β": 1, "γ": 1, "δ": 1}
