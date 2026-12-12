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


def _apply_bytes(tmp_path, input_bytes, change_text):
    """Run update() on exact input bytes and return the raw output bytes."""
    src = tmp_path / "in.txt"
    src.write_bytes(input_bytes)
    changes = tmp_path / "changes.txt"
    changes.write_text(change_text, encoding="utf-8")
    out = tmp_path / "out.txt"
    ubl.update(str(src), str(changes), str(out))
    return out.read_bytes()


def test_crlf_line_endings_are_preserved(tmp_path):
    out = _apply_bytes(tmp_path, b"alpha\r\nbeta\r\ngamma\r\n", "2 old beta\n2 new BETA\n")
    assert out == b"alpha\r\nBETA\r\ngamma\r\n"


def test_lf_line_endings_are_preserved(tmp_path):
    out = _apply_bytes(tmp_path, b"alpha\nbeta\n", "1 old alpha\n1 new ALPHA\n")
    assert out == b"ALPHA\nbeta\n"


def test_mixed_endings_are_preserved_per_line(tmp_path):
    out = _apply_bytes(tmp_path, b"one\ntwo\r\nthree\rfour\n", "1 old one\n1 new ONE\n")
    assert out == b"ONE\ntwo\r\nthree\rfour\n"


def test_missing_final_newline_is_preserved(tmp_path):
    out = _apply_bytes(tmp_path, b"a\nb\nc", "1 old a\n1 new A\n")
    assert out == b"A\nb\nc"


def test_insert_after_last_line_without_newline_keeps_file_unterminated(tmp_path):
    out = _apply_bytes(tmp_path, b"a\nb\nc", "3 old c\n3 ins AFTER-C\n")
    assert out == b"a\nb\nc\nAFTER-C"


def test_inserted_line_inherits_anchor_ending(tmp_path):
    out = _apply_bytes(tmp_path, b"alpha\r\nbeta\r\n", "1 old alpha\n1 ins inserted\n")
    assert out == b"alpha\r\ninserted\r\nbeta\r\n"


def test_bom_is_preserved(tmp_path):
    out = _apply_bytes(tmp_path, b"\xef\xbb\xbfalpha\r\nbeta\r\n", "2 old beta\n2 new BETA\n")
    assert out == b"\xef\xbb\xbfalpha\r\nBETA\r\n"


def test_untouched_records_stay_byte_identical(tmp_path):
    src = b"one\r\ntwo\r\nthree\nfour"
    out = _apply_bytes(tmp_path, src, "2 old two\n2 new TWO\n")
    assert out == b"one\r\nTWO\r\nthree\nfour"
