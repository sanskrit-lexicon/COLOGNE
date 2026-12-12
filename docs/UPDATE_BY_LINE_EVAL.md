_Created: 12-12-2026 · Last updated: 12-12-2026_

# updateByLine field-standard evaluation (ACL-uplift, shape 2)

The correction engine `updateByLine` (`cologne_tools/changes.py`) applied to a
committed scenario corpus and scored with field-standard metrics plus a harm
metric. Gold is the change file's own intent, so no human annotation is
claimed: every `new` with a different text or `del` says "this record must
change", every `ins` says "one line must appear after this record".

Goal/stop condition: `python tools/eval_update_by_line.py --gate` exits 0 from a
clean tree; `python tools/eval_update_by_line.py --selftest` passes (the metric
layer refuses planted defects); record-level P = R = F0.5 = 1.0000 and FPR = 0
across every scenario; the five hard gates stay PASS; `pytest` green; `ruff`
clean.

Machine-readable rows: [before](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/eval/update_by_line_before.json)
(pre-fix engine) and [after](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/eval/update_by_line_after.json),
each carrying `multi_rows` and `multi_supported` (the before run has no
`update_combined` and skips the multi-file table). The eval itself is
[`tools/eval_update_by_line.py`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/tools/eval_update_by_line.py).

## Metric definitions

| Metric | Definition |
|---|---|
| P / R / F0.5 | precision, recall and F0.5 over records the change file targets (`new` with changed text, `del`); F0.5 weights precision 4x, as for detection tasks |
| FPR | fraction of records targeted by **no** transaction whose serialized bytes changed |
| text harm | untouched records whose text changed |
| ending harm | untouched records whose line terminator changed |
| byte harm | untouched records whose serialized bytes changed (text or terminator) |
| ref exact | records whose text equals an independent spec simulation of the documented `new`/`ins`/`del` semantics |

Hard gates (the shipping behaviour, never relaxed for the metrics): old-text
mismatch, odd transaction count, malformed pair, line number 0, out-of-range
line number - each must exit 1 and write no output.

## Scenario corpus

20 scenarios / 2,044 input records / 121 transactions / 77 gold positives /
1,926 untouched records: LF, CRLF, mixed endings, lone CR, BOM + CRLF, missing
final newline, insert after an unterminated last line, `ins`+`new` / `new`+`ins`
/ `ins`+`del` on one line, `new` / `ins` / `del` on one of three identical lines,
a seeded 2,000-record scale scenario, and the five hard-gate scenarios. Inputs
are written as exact bytes so terminators survive the harness itself.

## Results (same corpus, same script, only the engine's I/O differs)

| Run | P | R | F0.5 | TP/FP/FN | untouched | text harm | ending harm | byte harm | FPR |
|---|---|---|---|---|---|---|---|---|---|
| before (main `de69e19`) | 1.0000 | 1.0000 | 1.0000 | 77/0/0 | 1926 | 0 | 9 | 9 | 0.0047 |
| after (this change) | 1.0000 | 1.0000 | 1.0000 | 77/0/0 | 1926 | 0 | 0 | 0 | 0.0000 |

The aggregate FPR is diluted by the 1,900 untouched LF records of the scale
scenario. Per scenario, the damage before the fix is total wherever the input
is not already the platform's native ending:

| Scenario | untouched | ending harm | byte harm | FPR before | FPR after |
|---|---|---|---|---|---|
| crlf_roundtrip | 3 | 3 | 3 | 1.0000 | 0.0000 |
| crlf_new_ins_del | 1 | 1 | 1 | 1.0000 | 0.0000 |
| bom_crlf | 1 | 1 | 1 | 1.0000 | 0.0000 |
| mixed_endings | 4 | 3 | 3 | 0.7500 | 0.0000 |
| no_final_newline | 2 | 1 | 1 | 0.5000 | 0.0000 |

`ref exact` = 2,044/2,044 and extra lines = 0 in both runs: the engine's text
semantics were already correct; only the byte layer damaged untouched records.

## Findings

1. **Application quality was already perfect.** All 75 intended record changes
   are applied, with no false positives and no misses (P = R = F0.5 = 1.0),
   before and after. The uplift therefore changes no recall claim.
2. **Text metrics alone would have missed the harm.** `text harm` is 0 before
   the fix, yet every untouched record of a CRLF input changes bytes: the
   harm is entirely in the line terminators (ending harm == byte harm).
3. **Root cause:** `open(..., encoding="utf-8")` without `newline=""` on both
   the read and the write. Reading translates `\r\n`/`\r` to `\n`; writing
   translates `\n` to the platform ending. On Windows the same code produced
   the measured **+273,723 bytes over 273,715 ap90 lines** documented in the
   [csl-corrections 2026-08 batch readme](https://github.com/sanskrit-lexicon/csl-corrections/blob/main/batch_20260804/readme.txt),
   which is why that batch bypassed the engine entirely.
4. **Fix:** read with `newline=""`, keep each record's exact terminator, give
   inserted lines the anchor's terminator, and write with `newline=""`. An
   unterminated last line stays unterminated after an insertion. After the
   fix every harm metric is 0 in all 17 scenarios.
5. **Hard gates unchanged:** 5/5 PASS before and after (exit 1, no output).

## Reproduce

```bash
# after (this tree)
python tools/eval_update_by_line.py --json docs/eval/update_by_line_after.json

# before (the pre-fix engine at main de69e19)
git checkout de69e19 -- cologne_tools/changes.py
python tools/eval_update_by_line.py --json docs/eval/update_by_line_before.json
git checkout HEAD -- cologne_tools/changes.py
```

The pre-fix engine predates `update_combined`; the harness detects that and
skips the multi-file table, so this block still runs end-to-end. `--gate` is
intentionally not used for the before run: it must fail on the nine damaged
records.

## Gate and drift check

`--gate` turns the report into a regression gate: it exits 1 on a failed hard
gate, P/R/F0.5 below 1.0, FPR above 0, any text/ending/byte harm, any extra
output line, or a record that differs from the independent spec simulation.
`--check` compares a fresh run with a committed JSON artifact and exits 1 on
drift; both are wired into CI on Ubuntu and Windows.

`--selftest` proves the metric layer is not a fake-pass: one clean control plus
five planted defects (corrupted terminator, corrupted text, a no-op change, a
wrong replacement that still changes the record, and an extra line). It asserts
the expected metric movement and requires `--gate` to refuse each defect; it
exits 0 only when all five are refused.

```bash
python tools/eval_update_by_line.py --selftest
python tools/eval_update_by_line.py --gate
python tools/eval_update_by_line.py --check docs/eval/update_by_line_after.json
```

The Windows leg is the one that guards the line-terminator class this
evaluation was built for; `--check` parses the JSON payload, so a file's own
line endings do not affect the comparison.

## Multi change-file mode (12-12-2026, GTD `ZCV`)

`updateByLine --extra-changes` applies N change files, each addressed to the
pristine input, in one pass (same gold/harm definitions, union of every file's
intents). The last column runs the workflow it replaces - each file applied
sequentially - and shows where it breaks: an insertion shifts a later anchor,
or a second file's old text was already rewritten by the first.
`multi_duplicate_lines` is the control where it survives (`same`).

| multi-file scenario | recs | files | tx | gold+ | P | R | F0.5 | untouched | byte harm | FPR | sequential (old workflow) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| multi_insert_shift | 20 | 2 | 2 | 1 | 1.0000 | 1.0000 | 1.0000 | 18 | 0 | 0.0000 | failed (old mismatch) |
| multi_crlf | 4 | 2 | 2 | 1 | 1.0000 | 1.0000 | 1.0000 | 2 | 0 | 0.0000 | failed (old mismatch) |
| multi_unterminated | 3 | 2 | 2 | 0 | 1.0000 | 1.0000 | 1.0000 | 1 | 0 | 0.0000 | failed (old mismatch) |
| multi_duplicate_lines | 3 | 2 | 2 | 2 | 1.0000 | 1.0000 | 1.0000 | 1 | 0 | 0.0000 | same |
| multi_same_replacement_ok | 3 | 2 | 2 | 1 | 1.0000 | 1.0000 | 1.0000 | 2 | 0 | 0.0000 | failed (old mismatch) |

Four conflict scenarios are hard gates, not metric rows: two different
replacements on one line (`multi_conflict_replace`), replacement + deletion
(`multi_conflict_new_del`), deletion + insertion (`multi_conflict_del_ins`),
and insertion + deletion (`multi_conflict_ins_del`). Each must exit 1 and write
nothing; `--gate` requires `PASS` for every one. The same-replacement pair is
intentionally *not* a conflict and is scored as a normal row, so the negative
class cannot over-refuse.

Reproduce: `python tools/eval_update_by_line.py` (prints the single-file and
multi-file tables).

## Caveats

- Deterministic, no model in the loop; no tier/version stamp applies.
- Gold is the change file's intent, not a human annotation; a no-op `new`
  (new text == old text) is excluded from the gold positives and counted
  separately (0 in this corpus).
- The scenario corpus is committed in the script, so the numbers are
  recomputable but bounded to that corpus - this is an instrument check, not
  a claim about arbitrary CDSL dictionaries.
- Lone CR is treated as a terminator; if a source ever uses CR inside a line,
  the engine's record model (one record per physical line) already assumes
  otherwise.
- Duplicate-line rows are addressed by line number; a text-searching engine
  would edit the first match and fail `ref_exact` / `text_harm`.
- The gate is threshold-locked to this committed corpus; widening the corpus
  starts a new baseline (frozen-gold discipline), not a silent threshold move.

_Dr. Mārcis Gasūns_
