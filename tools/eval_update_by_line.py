#!/usr/bin/env python3
"""Field-standard evaluation of the CDSL correction engine (updateByLine).

Gold is the change file's own intent: every ``new`` (with a different text) or
``del`` transaction says "this input record must change", every ``ins`` says
"one line must appear after this record".  The engine's output is scored
against that gold at the record level, and every record the change file does
NOT target is checked for damage (the harm metric: an already-correct record
whose bytes, text or line terminator changed).

Reported metrics (per scenario and micro-averaged):

  P / R / F0.5   precision, recall and F0.5 over targeted records
  FPR            fraction of untouched records whose bytes changed
  text_harm      untouched records whose text changed
  ending_harm    untouched records whose line terminator changed
  byte_harm      untouched records whose serialized bytes changed
  ref_exact      records whose text equals an independent spec simulation
  extra/missing  output lines vs the simulated length of every record

Hard gates (the shipping behaviour, never relaxed by this script): malformed,
odd, out-of-range, zero-numbered and old-text-mismatched change files exit
non-zero and write no output.

A pre-``update_combined`` engine (the documented "before" commit) is detected
and the multi-file table is skipped, so the before run still reproduces.

Usage:
  python tools/eval_update_by_line.py
  python tools/eval_update_by_line.py --json docs/eval/update_by_line.json
  python tools/eval_update_by_line.py --gate
  python tools/eval_update_by_line.py --check docs/eval/update_by_line_after.json
  python tools/eval_update_by_line.py --selftest
"""

import argparse
import contextlib
import io
import json
import random
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cologne_tools import changes  # noqa: E402
from cologne_tools.changes import update  # noqa: E402

MULTI_EVAL_SUPPORTED = hasattr(changes, "update_combined")

# ---------------------------------------------------------------------------
# Scenario corpus: exact input bytes + change text.  Endings are written as
# bytes so CRLF / lone CR / missing final newline survive the round trip.
# ---------------------------------------------------------------------------


def _scenarios():
    lf = b"line-one\nline-two\nline-three\nline-four\n"
    mini_changes = (
        "; paired change records: new, ins, del\n"
        "1 old line-one\n1 new LINE-ONE\n"
        "2 old line-two\n2 ins inserted-after-two\n"
        "3 old line-three\n3 del ignored\n"
    )
    crlf_body = b"alpha\r\nbeta\r\ngamma\r\ndelta\r\n"
    mixed = b"one\ntwo\r\nthree\rfour\nlast-no-newline"
    rng = random.Random(20261212)
    scale_lines = [f"record-{i:05d}" for i in range(1, 2001)]
    scale_txs = []
    for lnum in sorted(rng.sample(range(1, 2001), 100)):
        op = rng.choice(["new", "ins", "del"])
        if op == "new":
            scale_txs.append(f"{lnum} old {scale_lines[lnum - 1]}\n{lnum} new CHANGED-{lnum}\n")
        elif op == "ins":
            scale_txs.append(f"{lnum} old {scale_lines[lnum - 1]}\n{lnum} ins INSERTED-{lnum}\n")
        else:
            scale_txs.append(f"{lnum} old {scale_lines[lnum - 1]}\n{lnum} del \n")
    return [
        # name, input bytes, change text, expected hard-gate exit
        ("fixtures_new_ins_del", lf, mini_changes, False),
        ("lf_roundtrip", lf, "2 old line-two\n2 new LINE-TWO\n", False),
        ("crlf_roundtrip", crlf_body, "2 old beta\n2 new BETA\n", False),
        (
            "crlf_new_ins_del",
            crlf_body,
            "1 old alpha\n1 new ALPHA\n2 old beta\n2 ins inserted\n3 old gamma\n3 del \n",
            False,
        ),
        ("mixed_endings", mixed, "1 old one\n1 new ONE\n", False),
        ("no_final_newline", b"a\nb\nc", "1 old a\n1 new A\n", False),
        ("insert_after_last_without_newline", b"a\nb\nc", "3 old c\n3 ins AFTER-C\n", False),
        ("bom_crlf", b"\xef\xbb\xbfalpha\r\nbeta\r\n", "2 old beta\n2 new BETA\n", False),
        ("duplicate_lines_new", b"same\nsame\nsame\n", "2 old same\n2 new SECOND\n", False),
        ("duplicate_lines_ins", b"same\nsame\nsame\n", "2 old same\n2 ins INSERTED\n", False),
        ("duplicate_lines_del", b"same\nsame\nsame\n", "2 old same\n2 del \n", False),
        ("ins_then_new_same_line", b"alpha\nbeta\n", "1 old alpha\n1 ins inserted\n1 old alpha\n1 new replaced\n", False),
        ("new_then_ins_same_line", b"alpha\nbeta\n", "1 old alpha\n1 new replaced\n1 old replaced\n1 ins after\n", False),
        ("ins_then_del_same_line", b"alpha\nbeta\n", "1 old alpha\n1 ins inserted\n1 old alpha\n1 del \n", False),
        ("scale_seeded_2000", ("\n".join(scale_lines) + "\n").encode(), "".join(scale_txs), False),
        ("gate_old_mismatch", lf, "1 old WRONG\n1 new x\n", True),
        ("gate_odd_transactions", lf, "1 old line-one\n", True),
        ("gate_malformed_pair", lf, "1 new x\n1 new y\n", True),
        ("gate_zero_line", lf, "0 old line-four\n0 new SILENT-WRONG\n", True),
        ("gate_out_of_range", lf, "99 old nope\n99 new x\n", True),
    ]


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------


def _split_ending(line):
    if line.endswith("\r\n"):
        return line[:-2], "\r\n"
    if line.endswith("\n"):
        return line[:-1], "\n"
    if line.endswith("\r"):
        return line[:-1], "\r"
    return line, ""


def _split_lines(text):
    """Split on \\r\\n / \\n / \\r only (str.splitlines also eats \\f, \\x85, ...)."""
    lines = []
    start = 0
    i = 0
    while i < len(text):
        if text[i] == "\n":
            lines.append(text[start : i + 1])
            i += 1
            start = i
        elif text[i] == "\r":
            end = i + 2 if i + 1 < len(text) and text[i + 1] == "\n" else i + 1
            lines.append(text[start:end])
            i = end
            start = i
        else:
            i += 1
    if start < len(text):
        lines.append(text[start:])
    return lines


def _parse_change(text):
    txs = []
    lines = [ln for ln in text.splitlines() if ln and not ln.startswith(";")]
    for old, new in zip(lines[0::2], lines[1::2]):
        lnum_old, _, rest = old.partition(" ")
        oldtext = rest.partition(" ")[2]
        lnum_new, _, rest_new = new.partition(" ")
        code, _, newtext = rest_new.partition(" ")
        if lnum_old != lnum_new:
            raise ValueError(f"unpaired change record: {old!r} / {new!r}")
        txs.append({"lnum": int(lnum_old), "code": code, "old": oldtext, "new": newtext})
    return txs


def _f05(p, r):
    if p == 0 and r == 0:
        return 0.0
    return 1.25 * p * r / (0.25 * p + r)


GATE = {"precision": 1.0, "recall": 1.0, "f05": 1.0, "fpr": 0.0}


def gate_failures(total, multi_rows, multi_supported=True):
    """Return the threshold violations that must fail ``--gate``.

    Zero-denominator rows are vacuous (no gold positive), so their P/R/F0.5 is
    not asserted; their harm, extra-line and ref-exact checks still are.
    """
    failures = []
    if not multi_supported:
        failures.append("multi change-file mode unavailable (update_combined missing)")
    if total.get("failed"):
        failures.append("hard gates failed: " + ", ".join(total["failed"]))
    for key in ("precision", "recall", "f05"):
        value = total.get(key)
        if value is None or value < GATE[key]:
            failures.append(f"{key}={value} < {GATE[key]}")
    if total.get("fpr") != GATE["fpr"]:
        failures.append(f"fpr={total.get('fpr')} > {GATE['fpr']}")
    for key in ("text_harm", "ending_harm", "byte_harm", "extra_lines"):
        value = total.get(key, 0)
        if value != 0:
            failures.append(f"{key}={value} > 0")
    if total.get("ref_exact") != total.get("records"):
        failures.append(f"ref_exact={total.get('ref_exact')}/{total.get('records')}")
    for row in multi_rows:
        name = row.get("scenario", "?")
        if "records" not in row:  # multi-file hard-gate scenario
            if not str(row.get("gate", "")).startswith("PASS"):
                failures.append(f"{name}: hard gate {row.get('gate')}")
            continue
        if row.get("gold_positives", 0) > 0:
            for key in ("precision", "recall", "f05"):
                if row.get(key) != 1.0:
                    failures.append(f"{name}: {key}={row.get(key)} < 1.0")
        if row.get("byte_harm", 0) != 0:
            failures.append(f"{name}: byte_harm={row['byte_harm']} > 0")
        if row.get("extra_lines", 0) != 0:
            failures.append(f"{name}: extra_lines={row['extra_lines']} > 0")
        if row.get("ref_exact") != row.get("records"):
            failures.append(
                f"{name}: ref_exact={row.get('ref_exact')}/{row.get('records')}"
            )
    return failures


def _payload(rows, total, multi_rows, multi_supported):
    """One deterministic object for --json and --check (no timestamps)."""
    return {
        "rows": rows,
        "aggregate": total,
        "multi_rows": multi_rows,
        "multi_supported": multi_supported,
    }


def _run_scenario(name, input_bytes, change_text, expect_gate, tmpdir, engine=None):
    src = tmpdir / f"{name}.in"
    chg = tmpdir / f"{name}.chg"
    out = tmpdir / f"{name}.out"
    src.write_bytes(input_bytes)
    chg.write_text(change_text, encoding="utf-8")
    gate_ok = False
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            (engine or update)(str(src), str(chg), str(out))
        except SystemExit as exc:
            gate_ok = expect_gate and exc.code == 1 and not out.exists()
    if expect_gate:
        return {"scenario": name, "gate": "PASS" if gate_ok else "FAIL"}
    if not out.exists():
        return {"scenario": name, "gate": "FAIL: no output"}

    in_text = src.read_bytes().decode("utf-8")
    in_lines = _split_lines(in_text)
    out_lines = _split_lines(out.read_bytes().decode("utf-8"))

    in_records = [_split_ending(ln) for ln in in_lines]
    txs = _parse_change(change_text)

    # Simulate the documented semantics independently of the engine.
    sim = [[text] for text, _ in in_records]
    for tx in txs:
        rec = sim[tx["lnum"] - 1]
        if tx["code"] == "new":
            rec[0] = tx["new"]
        elif tx["code"] == "ins":
            rec.append(tx["new"])
        elif tx["code"] == "del":
            rec.pop(0)
    expected_lengths = [len(rec) for rec in sim]

    out_texts, out_ends = [], []
    for ln in out_lines:
        text, end = _split_ending(ln)
        out_texts.append(text)
        out_ends.append(end)

    # Slice the flat output back into input records using the simulated lengths.
    observed = []
    pos = 0
    for length in expected_lengths:
        observed.append((out_texts[pos : pos + length], out_ends[pos : pos + length]))
        pos += length
    extra_lines = len(out_texts) - pos

    gold = {tx["lnum"] for tx in txs if tx["code"] == "del" or (tx["code"] == "new" and tx["new"] != tx["old"])}
    targeted = {tx["lnum"] for tx in txs}
    noop_new = sum(1 for tx in txs if tx["code"] == "new" and tx["new"] == tx["old"])

    tp = fp = fn = 0
    text_harm = ending_harm = byte_harm = ref_exact = 0
    untouched = 0
    for i, (in_text_, in_end) in enumerate(in_records):
        obs_texts, obs_ends = observed[i]
        changed = obs_texts[:1] != [in_text_]
        if i + 1 in gold:
            if changed:
                tp += 1
            else:
                fn += 1
        elif changed:
            fp += 1
        if i + 1 not in targeted:
            untouched += 1
            if obs_texts != [in_text_]:
                text_harm += 1
            if obs_ends[:1] != [in_end]:
                ending_harm += 1
            if "".join(t + e for t, e in zip(obs_texts, obs_ends)) != in_text_ + in_end:
                byte_harm += 1
        if obs_texts == sim[i]:
            ref_exact += 1

    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fn) if tp + fn else 1.0
    return {
        "scenario": name,
        "gate": "PASS",
        "records": len(in_records),
        "transactions": len(txs),
        "gold_positives": len(gold),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f05": round(_f05(precision, recall), 4),
        "untouched": untouched,
        "text_harm": text_harm,
        "ending_harm": ending_harm,
        "byte_harm": byte_harm,
        "fpr": round(byte_harm / untouched, 4) if untouched else 0.0,
        "ref_exact": ref_exact,
        "extra_lines": extra_lines,
        "noop_new": noop_new,
    }


def _multi_scenarios():
    """Name, exact input bytes, N pristine-addressed change files, expected gate.

    ``expected gate`` is True for a conflict that must exit 1 and write nothing;
    the row is then a hard-gate row, not a metrics row.
    """
    lines = "\n".join(f"line-{i:03d}" for i in range(1, 21)) + "\n"
    conflict = b"a\nb\nc\n"
    return [
        (
            "multi_insert_shift",
            lines.encode(),
            ["3 old line-003\n3 ins AFTER-003\n", "5 old line-005\n5 new LINE-005\n"],
            False,
        ),
        (
            "multi_crlf",
            b"alpha\r\nbeta\r\ngamma\r\ndelta\r\n",
            ["1 old alpha\n1 ins A2\n", "4 old delta\n4 new DELTA\n"],
            False,
        ),
        (
            "multi_unterminated",
            b"a\nb\nc",
            ["1 old a\n1 ins A2\n", "3 old c\n3 ins AFTER-C\n"],
            False,
        ),
        (
            # Duplicate text across files: line numbers, not text search, must
            # decide which record changes.
            "multi_duplicate_lines",
            b"same\nsame\nsame\n",
            ["1 old same\n1 new FIRST\n", "3 old same\n3 new THIRD\n"],
            False,
        ),
        (
            # Two files asking for the SAME replacement is idempotent, not a
            # conflict: the negative class must not over-refuse.
            "multi_same_replacement_ok",
            conflict,
            ["2 old b\n2 new X\n", "2 old b\n2 new X\n"],
            False,
        ),
        (
            "multi_conflict_replace",
            conflict,
            ["2 old b\n2 new X\n", "2 old b\n2 new Y\n"],
            True,
        ),
        (
            "multi_conflict_new_del",
            conflict,
            ["2 old b\n2 new X\n", "2 old b\n2 del \n"],
            True,
        ),
        (
            "multi_conflict_del_ins",
            conflict,
            ["2 old b\n2 del \n", "2 old b\n2 ins X\n"],
            True,
        ),
        (
            "multi_conflict_ins_del",
            conflict,
            ["2 old b\n2 ins X\n", "2 old b\n2 del \n"],
            True,
        ),
    ]


def _run_multi(name, input_bytes, change_texts, tmpdir, expect_gate=False):
    update_combined = changes.update_combined

    src = tmpdir / f"{name}.in"
    src.write_bytes(input_bytes)
    change_paths = []
    for i, text in enumerate(change_texts):
        path = tmpdir / f"{name}.chg{i}"
        path.write_text(text, encoding="utf-8")
        change_paths.append(str(path))
    out = tmpdir / f"{name}.out"
    gate_ok = False
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            update_combined(str(src), change_paths, str(out))
        except SystemExit as exc:
            gate_ok = expect_gate and exc.code == 1 and not out.exists()
    if expect_gate:
        return {"scenario": name, "gate": "PASS" if gate_ok else "FAIL"}
    if not out.exists():
        return {"scenario": name, "gate": "FAIL: no output"}

    in_text = input_bytes.decode("utf-8")
    in_lines = _split_lines(in_text)
    in_records = [_split_ending(ln) for ln in in_lines]
    out_lines = _split_lines(out.read_bytes().decode("utf-8"))
    out_texts = [_split_ending(ln)[0] for ln in out_lines]
    out_ends = [_split_ending(ln)[1] for ln in out_lines]

    txs = []
    for text in change_texts:
        txs.extend(_parse_change(text))
    gold = {tx["lnum"] for tx in txs if tx["code"] == "del" or (tx["code"] == "new" and tx["new"] != tx["old"])}
    targeted = {tx["lnum"] for tx in txs}
    replacements = {tx["lnum"]: tx["new"] for tx in txs if tx["code"] == "new"}
    deletions = {tx["lnum"] for tx in txs if tx["code"] == "del"}
    insertions = {}
    for tx in txs:
        if tx["code"] == "ins":
            insertions.setdefault(tx["lnum"], []).append(tx["new"])

    expected = []
    lengths = []
    for i, (text, _) in enumerate(in_records, start=1):
        if i in deletions:
            expected.append([])
            lengths.append(0)
            continue
        rec = [replacements.get(i, text)] + insertions.get(i, [])
        expected.append(rec)
        lengths.append(len(rec))

    observed = []
    pos = 0
    for length in lengths:
        observed.append((out_texts[pos : pos + length], out_ends[pos : pos + length]))
        pos += length
    extra_lines = len(out_texts) - pos

    tp = fp = fn = harm = ref_exact = 0
    untouched = 0
    for i, (text, ending) in enumerate(in_records, start=1):
        obs_texts, obs_ends = observed[i - 1]
        changed = obs_texts[:1] != [text]
        if i in gold:
            tp += 1 if changed else 0
            fn += 0 if changed else 1
        elif changed:
            fp += 1
        if i not in targeted:
            untouched += 1
            seg = "".join(t + e for t, e in zip(obs_texts, obs_ends))
            if seg != text + ending:
                harm += 1
        if obs_texts == expected[i - 1]:
            ref_exact += 1

    # The workflow this mode replaces: each file applied in sequence.
    seq_src = src
    seq_status = "same"
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            for k, path in enumerate(change_paths):
                seq_out = tmpdir / f"{name}.seq{k}"
                update(str(seq_src), path, str(seq_out))
                seq_src = seq_out
        except SystemExit:
            seq_status = "failed (old mismatch)"
        else:
            if seq_src.read_bytes() != out.read_bytes():
                seq_status = "drift"

    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fn) if tp + fn else 1.0
    return {
        "scenario": name,
        "records": len(in_records),
        "files": len(change_texts),
        "transactions": len(txs),
        "gold_positives": len(gold),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f05": round(_f05(precision, recall), 4),
        "untouched": untouched,
        "byte_harm": harm,
        "fpr": round(harm / untouched, 4) if untouched else 0.0,
        "ref_exact": ref_exact,
        "extra_lines": extra_lines,
        "sequential": seq_status,
    }


def _multi_markdown(rows):
    lines = [
        "| multi-file scenario | recs | files | tx | gold+ | TP | FP | FN | P | R | F0.5 | untouched | byte harm | FPR | sequential (the old workflow) |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        if "records" not in row:
            lines.append(f"| {row['scenario']} | hard gate: {row['gate']} |" + " |" * 13)
            continue
        lines.append(
            "| {scenario} | {records} | {files} | {transactions} | {gold_positives} | {tp} | {fp} | {fn} | {precision:.4f} | {recall:.4f} | {f05:.4f} | {untouched} | {byte_harm} | {fpr:.4f} | {sequential} |".format(**row)
        )
    return "\n".join(lines)


def _aggregate(rows):
    keys = ("records", "transactions", "gold_positives", "tp", "fp", "fn", "untouched", "text_harm", "ending_harm", "byte_harm", "extra_lines", "ref_exact")
    total = {key: sum(r.get(key, 0) for r in rows if r.get("gate") == "PASS") for key in keys}
    p = total["tp"] / (total["tp"] + total["fp"]) if total["tp"] + total["fp"] else 1.0
    r = total["tp"] / (total["tp"] + total["fn"]) if total["tp"] + total["fn"] else 1.0
    total.update(
        precision=round(p, 4),
        recall=round(r, 4),
        f05=round(_f05(p, r), 4),
        fpr=round(total["byte_harm"] / total["untouched"], 4) if total["untouched"] else 0.0,
    )
    failed = [row["scenario"] for row in rows if not str(row["gate"]).startswith("PASS")]
    total["scenarios"] = len(rows)
    total["failed"] = failed
    return total


SELFTEST_INPUT = b"alpha\nbeta\ngamma\n"
SELFTEST_CHANGE = "2 old beta\n2 new BETA\n"


def _rewrite_output(engine, mutate):
    """Wrap an engine: run it, then plant a defect in the output bytes."""

    def wrapped(src, chg, out):
        engine(src, chg, out)
        path = Path(out)
        path.write_bytes(mutate(path.read_bytes()))

    return wrapped


def _selftest():
    """Prove the metric layer is sensitive: one clean control + five defects.

    The hard gates have their own negative scenarios; this is the metric-layer
    analogue (U75: a harness without negatives fake-passes).  A clean run must
    pass the gate; each planted defect must move its metric and be refused.
    """

    def mutate_ending(data):
        return data.replace(b"alpha\n", b"alpha\r\n", 1)

    def mutate_text(data):
        return data.replace(b"gamma", b"GAMMA", 1)

    def mutate_wrong_replacement(data):
        return data.replace(b"BETA", b"DELTA", 1)

    def mutate_extra_line(data):
        return data + b"extra\n"

    def mutate_noop(src, chg, out):
        update(src, chg, out)
        Path(out).write_bytes(Path(src).read_bytes())

    cases = [
        # name, engine, expected row fields, gate must refuse?
        (
            "clean",
            update,
            {
                "precision": 1.0,
                "recall": 1.0,
                "f05": 1.0,
                "text_harm": 0,
                "ending_harm": 0,
                "byte_harm": 0,
                "extra_lines": 0,
                "ref_exact": 3,
            },
            False,
        ),
        (
            "corrupt-ending",
            _rewrite_output(update, mutate_ending),
            {"text_harm": 0, "ending_harm": 1, "byte_harm": 1},
            True,
        ),
        (
            "corrupt-text",
            _rewrite_output(update, mutate_text),
            {"text_harm": 1, "ending_harm": 0, "byte_harm": 1},
            True,
        ),
        ("noop-change", mutate_noop, {"recall": 0.0, "tp": 0, "fn": 1}, True),
        (
            "wrong-replacement",
            _rewrite_output(update, mutate_wrong_replacement),
            {"precision": 1.0, "recall": 1.0, "ref_exact": 2},
            True,
        ),
        (
            "extra-line",
            _rewrite_output(update, mutate_extra_line),
            {"extra_lines": 1},
            True,
        ),
    ]
    failures = []
    print("SELFTEST controls (one clean run + planted metric defects):")
    with tempfile.TemporaryDirectory() as tmp:
        tmpdir = Path(tmp)
        for name, engine, expected, must_refuse in cases:
            row = _run_scenario(
                name, SELFTEST_INPUT, SELFTEST_CHANGE, False, tmpdir, engine=engine
            )
            total = _aggregate([row])
            refused = bool(gate_failures(total, [], True))
            mismatched = {
                key: (row.get(key), want)
                for key, want in expected.items()
                if row.get(key) != want
            }
            ok = not mismatched and refused == must_refuse
            print(
                f"  {name:<18} P/R/F={row.get('precision')}/{row.get('recall')}/{row.get('f05')} "
                f"harm={row.get('text_harm')}/{row.get('ending_harm')}/{row.get('byte_harm')} "
                f"extra={row.get('extra_lines')} ref={row.get('ref_exact')}/{row.get('records')} "
                f"gate={'REFUSED' if refused else 'PASSED'} {'OK' if ok else 'FAIL'}"
            )
            if mismatched:
                failures.append(f"{name}: {mismatched}")
            if refused != must_refuse:
                failures.append(
                    f"{name}: gate refused={refused}, expected {must_refuse}"
                )
    if failures:
        print("SELFTEST: FAIL")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print(f"SELFTEST: PASS ({len(cases) - 1} planted defects refused, clean control passed)")
    return 0


def _markdown(rows, total):
    header = "| scenario | recs | tx | gold+ | TP | FP | FN | P | R | F0.5 | untouched | text harm | ending harm | byte harm | FPR |"
    sep = "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"
    lines = [header, sep]
    for row in rows:
        if "records" not in row:
            lines.append(f"| {row['scenario']} | hard gate: {row['gate']} |" + " |" * 12)
            continue
        lines.append(
            "| {scenario} | {records} | {transactions} | {gold_positives} | {tp} | {fp} | {fn} | {precision:.4f} | {recall:.4f} | {f05:.4f} | {untouched} | {text_harm} | {ending_harm} | {byte_harm} | {fpr:.4f} |".format(**row)
        )
    lines.append(
        "| **TOTAL** | {records} | {transactions} | {gold_positives} | {tp} | {fp} | {fn} | {precision:.4f} | {recall:.4f} | {f05:.4f} | {untouched} | {text_harm} | {ending_harm} | {byte_harm} | {fpr:.4f} |".format(**total)
    )
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--json", help="write the per-scenario rows + aggregate to this JSON file")
    parser.add_argument("--gate", action="store_true", help="exit 1 if any metric, harm or hard-gate threshold is missed")
    parser.add_argument("--check", metavar="JSON", help="compare a fresh run with a committed JSON artifact; exit 1 on drift")
    parser.add_argument("--selftest", action="store_true", help="run the metric-layer mutation controls and exit")
    args = parser.parse_args(argv)

    if args.selftest:
        return _selftest()

    with tempfile.TemporaryDirectory() as tmp:
        tmpdir = Path(tmp)
        rows = [_run_scenario(name, data, changes, gate, tmpdir) for name, data, changes, gate in _scenarios()]
        multi_rows = (
            [
                _run_multi(name, data, change_files, tmpdir, expect_gate)
                for name, data, change_files, expect_gate in _multi_scenarios()
            ]
            if MULTI_EVAL_SUPPORTED
            else []
        )
    total = _aggregate(rows)
    print(_markdown(rows, total))
    print()
    print("Multi change-file mode (`updateByLine --extra-changes`, one pass over the pristine input):")
    print()
    if MULTI_EVAL_SUPPORTED:
        print(_multi_markdown(multi_rows))
    else:
        print("skipped: this engine predates `update_combined` (the documented before run still reproduces the single-file table)")
    print()
    print(f"scenarios: {total['scenarios']} · failed: {total['failed'] or 'none'}")

    payload = _payload(rows, total, multi_rows, MULTI_EVAL_SUPPORTED)
    status = 0
    if args.json:
        Path(args.json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json).write_text(
            json.dumps(payload, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"JSON written to {args.json}")
    if args.check:
        check_path = Path(args.check)
        if not check_path.exists():
            print(f"CHECK: FAIL (missing {check_path})")
            status = 1
        else:
            try:
                expected = json.loads(check_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                print(f"CHECK: FAIL (cannot read {check_path}: {exc})")
                status = 1
            else:
                if expected == payload:
                    print(f"CHECK: PASS ({check_path} matches a fresh run)")
                else:
                    print(f"CHECK: FAIL ({check_path} differs from a fresh run)")
                    for key in sorted(set(expected) | set(payload)):
                        if expected.get(key) != payload.get(key):
                            print(f"  differs: {key}")
                    status = 1
    if args.gate:
        failures = gate_failures(total, multi_rows, MULTI_EVAL_SUPPORTED)
        if failures:
            print("GATE: FAIL")
            for failure in failures:
                print(f"  - {failure}")
            status = 1
        else:
            print("GATE: PASS")
    return status


if __name__ == "__main__":
    sys.exit(main())
