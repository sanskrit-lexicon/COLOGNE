"""Tests for cologne_tools.run_record — the machine-readable batch summary."""

import json
import subprocess
import sys
import time
from unittest import mock

from conftest import FIXTURES, ROOT

from cologne_tools import run_record
from cologne_tools.changes import update


def test_from_argv_records_script_args_and_stats():
    record = run_record.from_argv("updateByLine", ("a.txt", "b.txt"), lines_in=4)
    assert record["script"] == "updateByLine"
    assert record["args"] == ["a.txt", "b.txt"]
    assert record["lines_in"] == 4
    time.strptime(record["start"], "%Y-%m-%dT%H:%M:%S")


def test_finish_stamps_status_duration_and_stats():
    record = run_record.from_argv("s", (), )
    time.sleep(0.01)
    done = run_record.finish(record, "ok", transactions=3)
    assert done["status"] == "ok"
    assert done["transactions"] == 3
    assert done["duration_sec"] >= 0.009


def test_finish_measures_from_creation_and_drops_private_stamp():
    """duration_sec covers the whole run: finish measures from from_argv time."""
    record = run_record.from_argv("s", ())
    assert "_t0" in record
    record["_t0"] -= 2.0  # pretend the record was created 2 s ago
    done = run_record.finish(record, "ok")
    assert "_t0" not in done
    assert done["duration_sec"] >= 1.9


def test_easummary_record_duration_covers_the_scan(tmp_path, capsys, monkeypatch):
    """Regression: the run record used to be stamped AFTER the scan (~0 s)."""
    from cologne_tools import unicode_audit

    dictdir = tmp_path / "v02" / "xx"
    dictdir.mkdir(parents=True)
    (dictdir / "xx.txt").write_text("<L>1 α\n text β\n<LEND>\n", encoding="utf-8")

    monkeypatch.setattr(unicode_audit, "DEFAULT_DICTLOS", ["xx"])
    real = unicode_audit.count_extended_ascii

    def slow_scan(lines, **kwargs):
        time.sleep(0.2)
        return real(lines, **kwargs)

    monkeypatch.setattr(unicode_audit, "count_extended_ascii", slow_scan)

    unicode_audit.run_summary_cli(str(tmp_path), str(tmp_path / "out"))
    out = capsys.readouterr().out
    marker_line = next(
        l for l in out.splitlines() if l.startswith(run_record.MARKER + " ")
    )
    record = json.loads(marker_line.split(" ", 1)[1])
    assert record["duration_sec"] >= 0.19


def test_easummary_streams_the_handle_instead_of_a_line_list(tmp_path, monkeypatch):
    """Lever 2: run_summary_cli hands the open handle straight to the scanner."""
    from cologne_tools import unicode_audit

    dictdir = tmp_path / "v02" / "xx"
    dictdir.mkdir(parents=True)
    (dictdir / "xx.txt").write_text("<L>1 α\n text β\n<LEND>\n", encoding="utf-8")

    monkeypatch.setattr(unicode_audit, "DEFAULT_DICTLOS", ["xx"])
    observed = {}
    real = unicode_audit.count_extended_ascii

    def spy(lines, **kwargs):
        # Probe while the handle is still open (run_summary_cli closes it).
        observed["is_list"] = isinstance(lines, list)
        observed["iter_is_self"] = iter(lines) is lines
        return real(lines, **kwargs)

    monkeypatch.setattr(unicode_audit, "count_extended_ascii", spy)
    unicode_audit.run_summary_cli(str(tmp_path), str(tmp_path / "out"))

    # A file handle iterates lazily and is its own iterator; a pre-read list
    # would fail both checks.
    assert observed == {"is_list": False, "iter_is_self": True}


def test_easummary_parallel_scan_preserves_dictionary_order(tmp_path, monkeypatch, capsys):
    """Lever 1: the process pool keeps DEFAULT_DICTLOS order in the output."""
    from cologne_tools import unicode_audit

    for code, body in (("bb", "<L>1 β\n<LEND>\n"), ("aa", "<L>1 α\n<LEND>\n")):
        dictdir = tmp_path / "v02" / code
        dictdir.mkdir(parents=True)
        (dictdir / f"{code}.txt").write_text(body, encoding="utf-8")

    # Deliberately unsorted: the pool must return results in this exact order.
    monkeypatch.setattr(unicode_audit, "DEFAULT_DICTLOS", ["bb", "aa"])
    unicode_audit.run_summary_cli(str(tmp_path), str(tmp_path / "out"), workers=2)

    out = capsys.readouterr().out
    scan_lines = [l for l in out.splitlines() if "extended ascii characters for" in l]
    assert [l.rsplit(" ", 1)[-1] for l in scan_lines] == ["bb", "aa"]
    assert (tmp_path / "out.tsv").exists()


def test_emit_writes_marker_and_single_json_line(capsys):
    record = run_record.finish(
        run_record.from_argv("s", ("x",), ), "ok", n=1
    )
    line = run_record.emit(record)
    out = capsys.readouterr().out
    assert out.startswith(run_record.MARKER + " ")
    assert json.loads(out.strip().split(" ", 1)[1]) == json.loads(line)


def test_updateByLine_run_record_line(tmp_path, capsys):
    """The updateByLine engine emits one @@RUN_RECORD@@ JSON line on success."""
    src = tmp_path / "in.txt"
    src.write_text("alpha\nbeta\n", encoding="utf-8")
    chg = tmp_path / "chg.txt"
    chg.write_text("1 old alpha\n1 new ALPHA\n", encoding="utf-8")
    out = tmp_path / "out.txt"

    update(str(src), str(chg), str(out))
    lines = capsys.readouterr().out.strip().splitlines()
    marker_lines = [l for l in lines if l.startswith(run_record.MARKER + " ")]
    assert len(marker_lines) == 1
    record = json.loads(marker_lines[0].split(" ", 1)[1])
    assert record["script"] == "updateByLine"
    assert record["status"] == "ok"
    assert record["transactions"] == 1
    assert record["by_type"] == {"new": 1}
    assert record["lines_out"] == 2


def test_run_record_survives_cli_subprocess(tmp_path):
    out = tmp_path / "out.txt"
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "enhancements/code/updateByLine.py"),
            str(FIXTURES / "mini_input.txt"),
            str(FIXTURES / "mini_changes.txt"),
            str(out),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    marker_line = [
        l for l in result.stdout.splitlines() if l.startswith(run_record.MARKER + " ")
    ]
    assert len(marker_line) == 1
    record = json.loads(marker_line[0].split(" ", 1)[1])
    assert record["transactions"] == 3
    assert record["status"] == "ok"
