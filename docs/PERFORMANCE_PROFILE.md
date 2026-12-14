_Created: 12-12-2026 · Last updated: 15-12-2026_

# Performance profile of the batch tooling

Dated, reproducible wall-clock profile of the corpus-scanning tools over the real
dictionaries. Re-measure after any hot-path change; numbers below are the
baseline to beat.

**Environment:** macOS (Apple Silicon), Python 3.13.15, local
[`csl-orig`](https://github.com/sanskrit-lexicon/csl-orig) checkout (1.2 GB,
`v02/` text files): PWG 54.6 MB, MW 50.2 MB, VCP 25.1 MB; all 36
`DEFAULT_DICTLOS` dictionaries total 353 MB. Timings are best-of-5 in-process
unless marked as CLI wall time.

## End-to-end tool timings (post-#521)

| Tool | Input | Wall time |
|---|---|---|
| [`xmltag/xmltag.py`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/xmltag/xmltag.py) | PWG | 0.70 s |
| [`eascii/ea.py`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/eascii/ea.py) | PWG | 0.63 s |
| [`eascii/easummary.py`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/eascii/easummary.py) | 36 dictionaries / 353 MB | 5.2 s |
| [`tools/eval_update_by_line.py`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/tools/eval_update_by_line.py) | 17 scenarios | 0.15 s |
| `pytest` | 102 tests | 5.0 s |

## `easummary` breakdown (the only multi-second run)

Per-dictionary loop of `run_summary_cli` over all 36 dictionaries:

| Stage | Time | Share |
|---|---|---|
| Read + `rstrip` into a list | 1.63 s | 28 % |
| `count_extended_ascii` (353 MB scanned) | 4.14 s | 72 % |

`count_extended_ascii` is already C-bound: the `[^\x00-\x7f]` regex scan
dominates, and the per-line Python loop only visits non-ASCII matches (~12 MB
of 353 MB). Profiled alternatives on PWG were within noise:

| Variant | PWG time | Parity |
|---|---|---|
| current (per-line `findall`) | 0.52 s | — |
| `line.isascii()` pre-check | 0.49 s | exact |
| 1 MB chunked join + `findall` | 0.49 s | exact |
| 1 MB chunked join + `Counter` | 0.51 s | exact |

## `updateByLine`

Not a performance concern at current corpus sizes: parsing the largest real
change file ([`issues/issue427/change_lrv_5.txt`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/issues/issue427/change_lrv_5.txt),
35,322 lines / 17.6k transactions) takes 0.05 s, and the full 17-scenario eval
runs in 0.15 s. The engine is I/O-bound on the dictionary read/write, not
CPU-bound.

## Verdict

No hot spot above noise remains in single-process operation: the two scanners
optimised in [#521](https://github.com/sanskrit-lexicon/COLOGNE/pull/521) are at
the practical floor for pure-Python line scanning. The remaining levers are
architectural, not micro-optimisations:

> **Status 13-12-2026:** the first sentence is now stale. A third profiling pass
> found one more measurable win in `gather_open_tags`: the tag regex never
> matches closing tags (`[^ >/]` as the first name character) and the
> self-closing slash is stripped once per distinct name instead of once per
> occurrence. Re-measured CPU time over all 36 dictionaries: 4.17 s → 3.41 s
> (1.22×), PWG 1.47×, exact output parity. `iter_entry_lines` was measured too
> and rejected (≤1.01× CPU, within noise). Details and numbers:
> [`docs/specs/PERF_TAG_SCAN.md`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/specs/PERF_TAG_SCAN.md)
> and [`docs/specs/PERF_ENTRY_ITER.md`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/specs/PERF_ENTRY_ITER.md).

1. **Parallelise `easummary` across dictionaries** (36 independent scans):
   5.8 s serial → roughly 1.5–2 s on 4+ cores with `multiprocessing`. This is a
   design decision, not a drop-in change.
2. **Stream instead of pre-reading** in `run_summary_cli`: passing the file
   handle to `count_extended_ascii` removes the list materialisation and the
   double `rstrip` (~6–8 % of the run, ~54 MB peak per dictionary saved).
3. **`@@RUN_RECORD@@` duration under-reports** (finding, see below).

> **Status 12-12-2026:** all three levers have landed (see CHANGELOG) — the
> run-record duration is fixed, `easummary` streams each dictionary instead of
> pre-reading it, and it now scans dictionaries in parallel (`--jobs`, default
> one process per CPU). Best of 3 interleaved on the same 8-core box:
> 9.07 s → 3.09 s (2.9×), all four summary TSVs byte-identical.

## Finding: run-record `duration_sec` measured only the tail (fixed)

`from_argv` used to be called *after* the work completed in
[`cologne_tools/changes.py`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/cologne_tools/changes.py)
and [`cologne_tools/unicode_audit.py`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/cologne_tools/unicode_audit.py),
so `start` was the end time and `duration_sec` covered only the final writes:
`easummary` over 36 dictionaries recorded `duration_sec: 0.089` for a 5.2 s run.

Fixed on 12-12-2026: `from_argv` stamps the epoch at creation (kept in a
private `_t0` that `finish` pops, so the emitted record shape is unchanged),
and all three batch entry points (`update`, `update_combined`,
`run_summary_cli`) create the record at the start of the run. `easummary` now
records wall-seconds that match `/usr/bin/time` (11.744 s recorded vs 11.88 s
real), and two regression tests pin it
([`tests/test_run_record.py`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/tests/test_run_record.py)).

> **Correction 15-12-2026 ([#539](https://github.com/sanskrit-lexicon/COLOGNE/pull/539)):** the fix above covered
> `update` and `run_summary_cli`, but `update_combined` kept a *trailing* `from_argv`
> after its work, so the `--extra-changes` path still rebuilt its record at the end
> (`duration_sec` ≈ 0). Removed; a per-path timing test (slow first/last work step on
> `update` and `update_combined`) now pins both paths.

_Dr. Mārcis Gasūns_
