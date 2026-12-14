"""Tests for cologne_tools.run_record — the machine-readable batch summary."""

import json
import subprocess
import sys
import time
from unittest import mock

import pytest

from conftest import FIXTURES, ROOT

from cologne_tools import run_record
from cologne_tools.changes import update

# A deliberately slow work step and the slack its measured duration gets.
_SLOW_STEP_SEC = 0.3
# time.time() ticks every ~15.6 ms on Windows and finish() rounds to
# milliseconds, so a sleep can measure slightly under or over; allow two ticks.
_CLOCK_SLACK = 0.05

# The emitted record's key set — identical on the update and update_combined
# paths, with no private stamp (_t0) leaking.
_RUN_RECORD_KEYS = {
    "args",
    "by_type",
    "duration_sec",
    "lines_in",
    "lines_out",
    "script",
    "start",
    "status",
    "transactions",
}


def _captured_run_record(capsys):
    """Return the JSON payload of the single ``@@RUN_RECORD@@`` line on stdout."""
    lines = capsys.readouterr().out.splitlines()
    marker_lines = [l for l in lines if l.startswith(run_record.MARKER + " ")]
    assert len(marker_lines) == 1
    return json.loads(marker_lines[0].split(" ", 1)[1])


def _engine_fixture(tmp_path):
    """Three-line input and two valid change files (one ``new``, one ``ins``)."""
    src = tmp_path / "in.txt"
    src.write_text("alpha\nbeta\ngamma\n", encoding="utf-8")
    chg = tmp_path / "chg.txt"
    chg.write_text("1 old alpha\n1 new ALPHA\n", encoding="utf-8")
    extra = tmp_path / "extra.txt"
    extra.write_text("3 old gamma\n3 ins GAMMA-2\n", encoding="utf-8")
    return src, chg, extra, tmp_path / "out.txt"


def _run_engine(combined, src, chg, extra, out):
    """Drive ``update`` (one change file) or ``update_combined`` (two)."""
    from cologne_tools.changes import update_combined

    if combined:
        update_combined(str(src), [str(chg), str(extra)], str(out))
    else:
        update(str(src), str(chg), str(out))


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


@pytest.mark.parametrize("combined", [False, True], ids=["update", "update_combined"])
@pytest.mark.parametrize(
    "slow_step", ["_read_records", "_write_records"], ids=["first-work-step", "last-work-step"]
)
def test_updateByLine_duration_covers_the_slow_step(
    tmp_path, capsys, monkeypatch, combined, slow_step
):
    """Regression: every engine path starts the run clock BEFORE its work.

    ``update_combined`` kept a trailing ``from_argv`` after its work when the
    12-12-2026 fix added the start-of-run record, so its record was still
    stamped at the end (``duration_sec`` ~0, ``start`` = end time). A
    deliberately slow FIRST and LAST work step must fall inside
    ``duration_sec`` (within clock slack) on BOTH paths.
    """
    from cologne_tools import changes

    src, chg, extra, out = _engine_fixture(tmp_path)
    real = getattr(changes, slow_step)
    entered = {}

    def slow(*args, **kwargs):
        entered["at"] = time.time()
        time.sleep(_SLOW_STEP_SEC)
        return real(*args, **kwargs)

    monkeypatch.setattr(changes, slow_step, slow)

    wall0 = time.perf_counter()
    _run_engine(combined, src, chg, extra, out)
    wall = time.perf_counter() - wall0

    assert entered, f"{slow_step} did not run"
    record = _captured_run_record(capsys)
    assert _SLOW_STEP_SEC - _CLOCK_SLACK <= record["duration_sec"] <= wall + _CLOCK_SLACK
    # ``start`` is the run's beginning: it precedes the slow step.
    assert record["start"] <= time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(entered["at"]))


@pytest.mark.parametrize("combined", [False, True], ids=["update", "update_combined"])
def test_updateByLine_run_record_shape_is_the_same_on_both_paths(tmp_path, capsys, combined):
    """Canary: one marker line, the same key set, no private stamp — both paths."""
    src, chg, extra, out = _engine_fixture(tmp_path)

    _run_engine(combined, src, chg, extra, out)

    record = _captured_run_record(capsys)
    assert set(record) == _RUN_RECORD_KEYS
    assert record["script"] == "updateByLine"
    assert record["status"] == "ok"
    assert record["lines_in"] == 3
    if combined:
        assert record["args"] == [str(src), str(chg), str(extra), str(out)]
        assert record["transactions"] == 2
        assert record["by_type"] == {"new": 1, "ins": 1}
        assert record["lines_out"] == 4
        assert out.read_text(encoding="utf-8") == "ALPHA\nbeta\ngamma\nGAMMA-2\n"
    else:
        assert record["args"] == [str(src), str(chg), str(out)]
        assert record["transactions"] == 1
        assert record["by_type"] == {"new": 1}
        assert record["lines_out"] == 3
        assert out.read_text(encoding="utf-8") == "ALPHA\nbeta\ngamma\n"


def test_run_record_survives_cli_subprocess_with_extra_changes(tmp_path):
    """The ``--extra-changes`` route (``update_combined``) emits the same record."""
    src, chg, extra, out = _engine_fixture(tmp_path)
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "enhancements/code/updateByLine.py"),
            str(src),
            str(chg),
            str(out),
            "--extra-changes",
            str(extra),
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
    assert set(record) == _RUN_RECORD_KEYS
    assert record["transactions"] == 2
    assert record["status"] == "ok"
