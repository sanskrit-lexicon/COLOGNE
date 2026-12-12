"""Tests for the updateByLine evaluation harness: gate logic + drift check.

The gate must fail on a metric/harm regression (negative control), not only on
the engine's hard gates; the check mode must fail when a committed artifact no
longer matches a fresh run.
"""

import json
import subprocess
import sys
from pathlib import Path

from conftest import ROOT, load_script

EVAL = load_script("tools/eval_update_by_line.py", "eval_update_by_line")

CLEAN_TOTAL = {
    "precision": 1.0,
    "recall": 1.0,
    "f05": 1.0,
    "fpr": 0.0,
    "text_harm": 0,
    "ending_harm": 0,
    "byte_harm": 0,
    "extra_lines": 0,
    "ref_exact": 10,
    "records": 10,
    "failed": [],
}


def _multi(**overrides):
    row = {
        "scenario": "m",
        "gold_positives": 1,
        "precision": 1.0,
        "recall": 1.0,
        "f05": 1.0,
        "byte_harm": 0,
        "extra_lines": 0,
        "ref_exact": 3,
        "records": 3,
    }
    row.update(overrides)
    return row


def test_gate_passes_on_clean_run():
    assert EVAL.gate_failures(dict(CLEAN_TOTAL), [_multi()], True) == []


def test_gate_fails_on_hard_gate():
    total = dict(CLEAN_TOTAL, failed=["gate_x"])
    assert any("gate_x" in failure for failure in EVAL.gate_failures(total, [], True))


def test_gate_fails_on_harm():
    total = dict(CLEAN_TOTAL, byte_harm=1)
    assert any("byte_harm" in failure for failure in EVAL.gate_failures(total, [], True))


def test_gate_fails_on_extra_lines():
    total = dict(CLEAN_TOTAL, extra_lines=1)
    assert any("extra_lines" in failure for failure in EVAL.gate_failures(total, [], True))


def test_gate_fails_when_multi_is_unavailable():
    failures = EVAL.gate_failures(dict(CLEAN_TOTAL), [], False)
    assert any("update_combined" in failure for failure in failures)


def test_vacuous_multi_row_does_not_fake_a_metric_failure():
    row = _multi(gold_positives=0, precision=1.0, recall=1.0, f05=1.0)
    assert EVAL.gate_failures(dict(CLEAN_TOTAL), [row], True) == []


def test_gate_fails_when_a_multi_hard_gate_fails():
    failures = EVAL.gate_failures(
        dict(CLEAN_TOTAL), [{"scenario": "m", "gate": "FAIL"}], True
    )
    assert any("m: hard gate FAIL" in failure for failure in failures)


def test_duplicate_line_scenario_pins_the_addressed_line(tmp_path):
    row = EVAL._run_scenario(
        "duplicate",
        b"same\nsame\nsame\n",
        "2 old same\n2 new SECOND\n",
        False,
        tmp_path,
    )
    assert row["ref_exact"] == 3
    assert row["text_harm"] == 0
    assert row["tp"] == 1


def test_duplicate_line_scenario_rejects_a_first_match_edit(tmp_path):
    """A text-searching engine would edit line 1; the line-addressed one edits 2."""

    def first_match(src, chg, out):
        Path(out).write_bytes(b"SECOND\nsame\nsame\n")

    row = EVAL._run_scenario(
        "duplicate",
        b"same\nsame\nsame\n",
        "2 old same\n2 new SECOND\n",
        False,
        tmp_path,
        engine=first_match,
    )
    assert row["ref_exact"] == 1
    assert row["text_harm"] == 1
    assert row["fn"] == 1


def test_multi_conflict_scenario_refuses(tmp_path):
    row = EVAL._run_multi(
        "conflict",
        b"a\nb\nc\n",
        ["2 old b\n2 new X\n", "2 old b\n2 new Y\n"],
        tmp_path,
        expect_gate=True,
    )
    assert row == {"scenario": "conflict", "gate": "PASS"}


def test_multi_same_replacement_is_not_a_conflict(tmp_path):
    row = EVAL._run_multi(
        "same",
        b"a\nb\nc\n",
        ["2 old b\n2 new X\n", "2 old b\n2 new X\n"],
        tmp_path,
    )
    assert row["records"] == 3
    assert row["tp"] == 1
    assert row["precision"] == 1.0


def test_gate_rejects_a_corrupted_engine(monkeypatch, capsys):
    """End-to-end negative control: a broken update() must make --gate exit 1."""
    monkeypatch.setattr(
        EVAL,
        "_scenarios",
        lambda: [("tiny", b"a\nb\n", "1 old a\n1 new A\n", False)],
    )
    monkeypatch.setattr(EVAL, "_multi_scenarios", lambda: [])
    monkeypatch.setattr(EVAL, "MULTI_EVAL_SUPPORTED", True)

    def corrupt_update(src, chg, out):
        Path(out).write_bytes(b"A\nBROKEN\n")

    monkeypatch.setattr(EVAL, "update", corrupt_update)
    assert EVAL.main(["--gate"]) == 1
    assert "GATE: FAIL" in capsys.readouterr().out


def test_selftest_passes():
    assert EVAL.main(["--selftest"]) == 0


def test_selftest_fails_when_the_gate_goes_blind(monkeypatch):
    """The selftest itself must fail if the gate stops refusing defects."""
    monkeypatch.setattr(EVAL, "gate_failures", lambda *args, **kwargs: [])
    assert EVAL._selftest() == 1


def test_cli_check_detects_drift(tmp_path):
    artifact = tmp_path / "after.json"
    command = [sys.executable, str(ROOT / "tools" / "eval_update_by_line.py")]

    run = subprocess.run(
        command + ["--json", str(artifact), "--gate"],
        capture_output=True,
        text=True,
    )
    assert run.returncode == 0, run.stdout + run.stderr

    check = subprocess.run(
        command + ["--check", str(artifact)],
        capture_output=True,
        text=True,
    )
    assert check.returncode == 0, check.stdout + check.stderr

    data = json.loads(artifact.read_text(encoding="utf-8"))
    data["aggregate"]["byte_harm"] = 1
    artifact.write_text(json.dumps(data), encoding="utf-8")

    drift = subprocess.run(
        command + ["--check", str(artifact)],
        capture_output=True,
        text=True,
    )
    assert drift.returncode == 1
    assert "CHECK: FAIL" in drift.stdout
