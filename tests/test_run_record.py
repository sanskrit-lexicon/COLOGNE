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
