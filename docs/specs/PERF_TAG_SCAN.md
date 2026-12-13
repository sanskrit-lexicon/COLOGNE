_Created: 13-12-2026 · Last updated: 13-12-2026_

# Spec: faster `gather_open_tags` (third profiling pass)

**Status: GO** — implemented in the same PR as this spec.

## Problem

[`docs/PERFORMANCE_PROFILE.md`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/PERFORMANCE_PROFILE.md) (12-12-2026) concluded that no hot spot above noise remained. Re-profiling on 13-12-2026 shows the per-match Python work in `cologne_tools.xml_tags.gather_open_tags` is still measurable: under `cProfile` on PWG, `rstrip` (0.43 s), `startswith` (0.40 s) and `dict.get` (0.16 s) together outweigh the regex pass (0.58 s) in per-call shares. The profiler inflates per-call overhead, so every candidate below is re-measured without it.

**Environment:** macOS (Apple M3), Python 3.13.15, local `csl-orig` `v02/` checkout. Timings are best-of-N, interleaved in one process.

## Measured variants

PWG wall time (best of 7):

| Variant | Time | Speedup |
|---|---|---|
| current (`dict` loop, old regex) | 0.665 s | — |
| `Counter.update` + old regex | 0.642 s | 1.04× |
| `Counter.update` + tightened regex | 0.460 s | 1.45× |
| `findall` floor (old regex, no counting) | 0.471 s | — |

CPU time decomposition, best of 5 (`old_re+loop` = current):

| Dictionary | old_re+loop | new_re+loop | old_re+counter | new_re+counter |
|---|---|---|---|---|
| pwg | 0.686 s | 0.515 s | 0.701 s | 0.518 s |
| vcp | 0.173 s | 0.171 s | 0.259 s | 0.258 s |
| skd | 0.198 s | 0.177 s | 0.282 s | 0.307 s |

**Conclusion:** `Counter.update` per line regresses dictionaries with few tags per line (vcp 0.67×, skd 0.70×) because of the fixed per-line call overhead. The win is the tightened regex alone (pwg 1.33×), which roughly halves the matches on PWG by never matching closing tags.

## Design

```python
_TAG_RX = re.compile(r"<([^ >/][^ >]*)[^>]*>")
```

- The first character cannot be a space or `/`, so `</b>`-style closing tags never match (on PWG about half of the matches of the old pattern were closing tags).
- The name capture still stops at the first space, so attributes never reach the name.
- Self-closing tags still capture a trailing `/` (`<pb/>` → `pb/`); the slash is stripped once per **distinct** key at the end instead of once per occurrence (~1.3M occurrences, a few dozen distinct names).
- The return value stays a plain `dict`; the public API is unchanged.

## Acceptance (all met)

- Exact output parity against the pre-change function on all 36 `DEFAULT_DICTLOS` dictionaries (353 MB).
- Total CPU across the 36: 4.17 s → 3.41 s (**1.22×**); PWG 1.47×, MW 1.40×, pw 1.29×. Final acceptance run against the `origin/main` implementation loaded from git: 5.80 s → 4.57 s (**1.27×**); run-to-run variance is machine load, the parity is exact every run.
- No dictionary worse than baseline beyond run-to-run noise (worst measured 0.92× on skd, which measured 1.12× in the decomposition run).
- `pytest` green and `ruff check` clean.

## Semantic note

`<>` (an empty tag) used to be counted under the empty tag name and is no longer counted. A census over all 36 dictionaries found 0 occurrences; the behaviour is pinned by `tests/test_cologne_tools.py`.

## Risks and rollback

Low risk: one function, parity-proven over the full corpus. Revert the commit to restore the previous scanner.

_Dr. Mārcis Gasūns_
