_Created: 13-12-2026 · Last updated: 13-12-2026_

# Spec: `iter_entry_lines` per-line guard

**Status: NO-GO** — measured, not implemented.

## Candidate

Guard the two `startswith` checks in `cologne_tools.entries.iter_entry_lines` with `line[0] == "<"` so body lines skip both comparisons:

```python
if line[0] == "<":
    if line.startswith("<L>"):
        ...
    if line.startswith("<LEND>"):
        ...
```

## Measurements

PWG (594k lines; 353k of them already start with `<`), best-of-N, interleaved, same process, macOS M3 / Python 3.13.15.

Wall time, best of 9:

| Mode | Current | Guarded | Speedup |
|---|---|---|---|
| default | 0.133 s | 0.119 s | 1.12× |
| `include_metaline=True` | 0.119 s | 0.100 s | 1.19× |
| `metaline_only=True, skip_first_line=True, skip_page_lines=True` | 0.0967 s | 0.0986 s | 0.98× (slower) |

CPU time, best of 7:

| Mode | Current | Guarded | Speedup |
|---|---|---|---|
| default | 0.111 s | 0.110 s | 1.01× |
| `metaline_only=True` | 0.087 s | 0.089 s | 0.98× |

## Verdict

The wall-clock gains disappear under CPU time, so they are scheduling noise, not work saved. One real mode (the `easummary` metaline path) regresses slightly, the absolute saving is at most ~20 ms per full PWG pass, and 59 % of lines start with `<` anyway, so the guard can save little. Not worth the added branch; revisit only with a structural change (e.g. a single dispatch on the line prefix), not a guard.

_Dr. Mārcis Gasūns_
