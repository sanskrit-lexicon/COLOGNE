"""Golden tests for updateByLine.py (new / ins / del and its stop-on-mismatch rule)."""

import pytest

from conftest import FIXTURES, load_script

ubl = load_script("enhancements/code/updateByLine.py", "update_by_line")

INPUT = FIXTURES / "mini_input.txt"


def test_new_ins_del_apply_in_input_line_order(tmp_path):
    out = tmp_path / "out.txt"
    ubl.update(str(INPUT), str(FIXTURES / "mini_changes.txt"), str(out))
    assert out.read_text(encoding="utf-8").splitlines() == [
        "LINE-ONE",
        "line-two",
        "inserted-after-two",
        "line-four",
    ]


def test_old_line_mismatch_stops_without_output(tmp_path):
    changes = tmp_path / "mismatch.txt"
    changes.write_text("1 old WRONG\n1 new x\n", encoding="utf-8")
    out = tmp_path / "out.txt"
    with pytest.raises(SystemExit):
        ubl.update(str(INPUT), str(changes), str(out))
    assert not out.exists()


def test_odd_transaction_count_is_rejected(tmp_path):
    changes = tmp_path / "odd.txt"
    changes.write_text("1 old line-one\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        ubl.init_changein(str(changes))


def test_out_of_range_line_is_rejected(tmp_path):
    changes = tmp_path / "out_of_range.txt"
    changes.write_text("99 old nope\n99 new x\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        ubl.update(str(INPUT), str(changes), str(tmp_path / "out.txt"))


def test_malformed_pair_is_rejected(tmp_path):
    changes = tmp_path / "malformed.txt"
    changes.write_text("1 new x\n1 new y\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        ubl.init_changein(str(changes))


def test_zero_line_number_is_rejected_and_writes_nothing(tmp_path):
    """lnum == 0 must not wrap to recs[-1] (it silently rewrote the last line)."""
    changes = tmp_path / "zero.txt"
    changes.write_text("0 old line-four\n0 new SILENT-WRONG-LINE\n", encoding="utf-8")
    out = tmp_path / "out.txt"
    with pytest.raises(SystemExit):
        ubl.update(str(INPUT), str(changes), str(out))
    assert not out.exists()
