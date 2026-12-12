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


def _change_file(tmp_path, name, text):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def test_combined_files_apply_in_one_pass_where_sequential_breaks(tmp_path):
    from cologne_tools.changes import update_combined

    src = tmp_path / "in.txt"
    src.write_text("a\nb\nc\nd\n", encoding="utf-8")
    c1 = _change_file(tmp_path, "c1.txt", "1 old a\n1 ins A2\n")
    c2 = _change_file(tmp_path, "c2.txt", "3 old c\n3 new C\n")
    out = tmp_path / "out.txt"
    update_combined(str(src), [str(c1), str(c2)], str(out))
    assert out.read_text(encoding="utf-8").splitlines() == ["a", "A2", "b", "C", "d"]

    # Sequential application is the defect this mode removes: c2 is addressed
    # to the pristine input, so after c1 inserted a line its anchors shifted.
    with pytest.raises(SystemExit):
        seq = tmp_path / "seq.txt"
        ubl.update(str(src), str(c1), str(seq))
        ubl.update(str(seq), str(c2), str(tmp_path / "seq2.txt"))


def test_combined_preserves_crlf_endings(tmp_path):
    from cologne_tools.changes import update_combined

    src = tmp_path / "in.txt"
    src.write_bytes(b"one\r\ntwo\r\nthree\r\n")
    c1 = _change_file(tmp_path, "c1.txt", "1 old one\n1 ins ONE-A\n")
    c2 = _change_file(tmp_path, "c2.txt", "3 old three\n3 new THREE\n")
    out = tmp_path / "out.txt"
    update_combined(str(src), [str(c1), str(c2)], str(out))
    assert out.read_bytes() == b"one\r\nONE-A\r\ntwo\r\nTHREE\r\n"


def test_combined_rejects_two_different_replacements_on_one_line(tmp_path):
    from cologne_tools.changes import update_combined

    src = tmp_path / "in.txt"
    src.write_text("a\n", encoding="utf-8")
    c1 = _change_file(tmp_path, "c1.txt", "1 old a\n1 new X\n")
    c2 = _change_file(tmp_path, "c2.txt", "1 old a\n1 new Y\n")
    with pytest.raises(SystemExit):
        update_combined(str(src), [str(c1), str(c2)], str(tmp_path / "out.txt"))


def test_combined_allows_identical_replacements_from_two_files(tmp_path):
    from cologne_tools.changes import update_combined

    src = tmp_path / "in.txt"
    src.write_text("a\n", encoding="utf-8")
    c1 = _change_file(tmp_path, "c1.txt", "1 old a\n1 new X\n")
    c2 = _change_file(tmp_path, "c2.txt", "1 old a\n1 new X\n")
    out = tmp_path / "out.txt"
    update_combined(str(src), [str(c1), str(c2)], str(out))
    assert out.read_text(encoding="utf-8") == "X\n"


def test_combined_rejects_delete_plus_insert_on_one_line(tmp_path):
    from cologne_tools.changes import update_combined

    src = tmp_path / "in.txt"
    src.write_text("a\nb\n", encoding="utf-8")
    c1 = _change_file(tmp_path, "c1.txt", "1 old a\n1 del \n")
    c2 = _change_file(tmp_path, "c2.txt", "1 old a\n1 ins AFTER-DELETED\n")
    with pytest.raises(SystemExit):
        update_combined(str(src), [str(c1), str(c2)], str(tmp_path / "out.txt"))


def test_combined_rejects_old_text_mismatch(tmp_path):
    from cologne_tools.changes import update_combined

    src = tmp_path / "in.txt"
    src.write_text("a\n", encoding="utf-8")
    c1 = _change_file(tmp_path, "c1.txt", "1 old WRONG\n1 new X\n")
    with pytest.raises(SystemExit):
        update_combined(str(src), [str(c1)], str(tmp_path / "out.txt"))


def test_cli_extra_changes_flag_combines_files(tmp_path):
    src = tmp_path / "in.txt"
    src.write_text("a\nb\n", encoding="utf-8")
    c1 = _change_file(tmp_path, "c1.txt", "1 old a\n1 ins A2\n")
    c2 = _change_file(tmp_path, "c2.txt", "2 old b\n2 new B\n")
    out = tmp_path / "out.txt"
    ubl.main([str(src), str(c1), str(out), "--extra-changes", str(c2)])
    assert out.read_text(encoding="utf-8").splitlines() == ["a", "A2", "B"]
