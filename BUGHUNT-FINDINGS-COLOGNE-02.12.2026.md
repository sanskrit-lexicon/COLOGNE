_Created: 02-12-2026 · Last updated: 02-12-2026_

# Nightly bug hunt — COLOGNE — 02.12.2026

By Гасунс · repo [`sanskrit-lexicon/COLOGNE`](https://github.com/sanskrit-lexicon/COLOGNE) · base commit `b220861`
(`docs(#487): assign reference, inventory, and governance ownership`, PR #506).

**Elapsed: ~55 min wall** (hunt 38 min read-only, land 17 min: worktree → report → fix → gates → PR → merge).
Zero retries, zero failed steps.

Scope: the repo's own code (`scripts/`, `tools/`, `iast/`, `stardict/`, `makemd/`, `xmltag/`, `eascii/`,
`enhancements/`, `.github/`). Vendored copies, `issues/` archival workspaces, lockfiles, `__pycache__`,
`build/`, and the data giants (`aws/`, `eascii/eadata/`) were **not** hunted beyond a ruff sweep —
the `archive-no-refactor` policy in [`issues/README.md`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/issues/README.md)
is respected. No `stenogrammy/` path was read or touched (fence).

Method: ruff sweep with a bug-oriented rule set (`F`, `F821`, `E7`, `B`, `S102/105/106/301/307/310`) over
non-vendored dirs; manual read of every active-core script; then **live probes** — each finding below was
executed, not inferred. Existing suite re-run before and after the fix.

Result: **1 HIGH (fixed in this run), 5 MEDIUM, 7 LOW.** No committed credentials, keys, or money rows
were found (`grep` for key/secret/password/token patterns over `*.py|*.sh|*.json|*.yml` returns only
`secrets.GITHUB_TOKEN` references, which are correct).

---

## Ranked findings

### 🔴 HIGH-1 — `updateByLine.py`: line number `0` silently edits the **last** line (FIXED in this run)

[`enhancements/code/updateByLine.py#L99-L105`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/enhancements/code/updateByLine.py#L99-L105)

```python
lnum = int(change.lnumstr)
irec = lnum - 1          # lnum==0  ->  irec == -1
try:
    oldrec = recs[irec]  # negative index: no IndexError, wraps to the LAST record
except:
    print("lnum error: ", change.lnumstr)
    exit(1)
```

The `try/except` guard was written for out-of-range **high** line numbers (`99` on a 4-line file is caught,
and is pinned by a test). Python's negative indexing makes `lnum=0` invisible to it: `recs[-1]` returns the
final record, the `oldtext` comparison then passes whenever the change file says `0 old <last line>`, and the
edit lands on the wrong line **with exit 0**. The line-number contract in the module docstring is
"starting at 1", so `0` is invalid input that must be refused, not re-mapped.

Live evidence (probe in `/tmp/bh1`, 4-line input, canonical script):

```
$ printf 'line-one\nline-two\nline-three\nline-four\n' > in.txt
$ printf '0 old line-four\n0 new SILENT-WRONG-LINE\n' > chg.txt
$ python3 enhancements/code/updateByLine.py in.txt chg.txt out.txt
4 lines read from in.txt
4 records written to out.txt
1 change transactions from chg.txt
1 of type new            <- exit 0, no warning
$ cat out.txt
line-one
line-two
line-three
SILENT-WRONG-LINE        <- line 4 rewritten by a change addressed to "line 0"
```

Why HIGH: `updateByLine.py` is *the* corpus line-editing tool — every dictionary correction in the CDSL
pipeline is a change file applied through it. A silent wrong-line edit is corpus corruption that no
downstream check would attribute to this script; recovery depends on noticing a diff. It is reachable
by a single mistyped digit in a hand-written change file.

**Fix applied** (minimal, verification-free of behaviour change elsewhere): reject `lnum < 1` before any
indexing, with the same loud exit the out-of-range path uses. Regression test added to
[`tests/test_update_by_line.py`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/tests/test_update_by_line.py).

---

### 🟠 MEDIUM-1 — `make_md.py`: a headword containing `/` aborts the Markdown export mid-run

[`makemd/make_md.py#L95`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/makemd/make_md.py#L95)

`mdfile = os.path.join('MD', dictcode, key1deva + '.md')` treats the Devanagari headword as a path
component. Slp1 accents survive transliteration intact (`sanscript.transliterate('a/', 'slp1', 'devanagari')`
→ `'अ/'`), so a headword carrying an accent slash becomes a *directory* in the path and the write fails.

Live evidence (probe in `/tmp/bh3`, real `create_md`):

```
$ python3 -c "... m.create_md({'aर/': [('a/','a/','1','2','text')]}, 'md')"
aर/
CRASH: FileNotFoundError [Errno 2] No such file or directory: 'MD/md/aर/.md'
[]                       <- no file written; earlier entries' files already on disk = partial export
```

Not ranked HIGH only because reachability against real data is unproven: the accented `<key1>` XML corpus
(`<id>xml/xml/<id>.xml`) is not present on this box, and the local `csl-orig/v02` mirror is the single-line
`<L>…<k1>` format, not the `<H1><h><key1>` format this script parses. Report-only per the MEDIUM rule.

---

### 🟠 MEDIUM-2 — `scanparse.generate_items`: the **last** group is silently dropped

[`enhancements/code/scanparse.py#L40-L45`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/enhancements/code/scanparse.py#L40-L45)

The function is a generator (`yield items` inside the loop), so the trailing `return items` does not emit the
final group — the comment block after the last numbered line vanishes from both output files.

Live evidence:

```
$ python3 -c "... lines=['1-2:a:b:c','scan found here','3-4:d:e:f','other note','5-6:g:h:i','scan note for LAST item'] ..."
groups yielded: [['1-2:a:b:c', 'scan found here'], ['3-4:d:e:f', 'other note']]
LAST numbered line '5-6:g:h:i' is in a yielded group: False
```

Silent record loss in a line-classification report — no error, no count mismatch. Report-only.

---

### 🟠 MEDIUM-3 — `make_babylon.py`: writes into `output/` without creating it

[`stardict/make_babylon.py#L68`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/stardict/make_babylon.py#L68)

`codecs.open('output/'+dictId+'.babylon','w','utf-8')` runs after the XML is fully parsed; the repo ships no
`output/` directory (it is gitignored), so a first run crashes only *after* the expensive parse:

```
$ python3 make_babylon.py /tmp/bh2/dicts md
FileNotFoundError: [Errno 2] No such file or directory: 'output/md.babylon'   (exit 1)
```

Mitigating, and why this is not HIGH: the trap is already documented twice in
[`docs/TOOLING_MANUAL.md`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/TOOLING_MANUAL.md)
("trap 1: output/ does not exist", and the symptom table row), and the script fails closed before writing
anything. A one-line `os.makedirs('output', exist_ok=True)` would remove the documented trap. Report-only.

Related, same file: `require_tables()` demands `as_slp1.xml` / `as_roman.xml` for `acc, ap90, ben, bhs, bur`,
and `slp1_deva.xml` for everything — none of the three ship in `iast/` (only `slp1_roman.xml` and
`roman_slp1.xml` do), so the exporter cannot run from a checkout at all without a manual table copy. Loud and
documented, but the "active-core exporter" is in practice non-runnable in-repo.

---

### 🟠 MEDIUM-4 — `stardict/redo.sh`: no shebang, bash-only arrays, and the manual says `sh redo.sh`

[`stardict/redo.sh#L1-L6`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/stardict/redo.sh#L1-L6)

```
dictList=(acc ae ap ... yat)      # bash array literal
for Val in "${dictList[@]}"
```

The file has no `#!` line and
[`docs/TOOLING_MANUAL.md#L446`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/TOOLING_MANUAL.md#L446)
documents the command as `sh redo.sh`. On macOS `/bin/sh` is bash, so it works there; on any dash-based
POSIX shell (Debian/Ubuntu, Alpine, CI images) `sh redo.sh` dies with `Syntax error: "(" unexpected` and
processes **zero** dictionaries. Under bash it has no `set -e`, so a failed dictionary is skipped silently
and the export continues with a hole in it. Every other `redo_*`/`catall` wrapper in the repo got
`#!/bin/sh` + `set -eu` in cleanup slice 8; this one was missed. Report-only.

---

### 🟠 MEDIUM-5 — `slp1_iast.py`: the "problems found" counter is hardcoded `0`

[`iast/slp1_iast.py#L62`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/iast/slp1_iast.py#L62)

`write_recs()` prints `print(nprob, 'possible problems found -- see CHK in', fileout)` where `nprob = 0` is
assigned and never incremented, and there is no `CHK` output anywhere in the file. A tool whose stated job is
reporting transliteration problems always reports zero of them. The real inversion check
(`check1_invert`) runs afterwards and does count, so the information exists — the summary line is simply
wrong, which is the kind of line an operator reads and stops at. Report-only.

---

### 🟡 LOW findings

| # | Where | What |
|---|-------|------|
| L-1 | [`xmltag/xmltag.py#L58`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/xmltag/xmltag.py#L58) | Unreachable `print` after `return d` referencing an undefined `n` (ruff `F821`). Dead code, but it is the only `F821` in the repo and it hides a "N lines written" summary that was never wired. |
| L-2 | [`enhancements/code/updateByLine.py#L37`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/enhancements/code/updateByLine.py#L37) | Error paths `print(out.encode('utf-8'))` — Python 3 prints `b'...'` byte reprs; the `Change error(2)` block at L55–61 is a dead duplicate of L47–54. |
| L-3 | [`eascii/ea.py#L20`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/eascii/ea.py#L20) | `if iline == 0: continue` assumes every `<id>.txt` opens with a `%` header. Measured: `csl-orig/v02/acc/acc.txt` opens with `<L>1<pc>1-001,1<k1>…`, so that first metaline is skipped — 272 907 vs 272 906 counted characters (one `¦` lost) on `acc`. Same pattern in `easummary.py`, `easummary_meta.py`. |
| L-4 | [`xmltag/catall.sh#L6-L10`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/xmltag/catall.sh#L6-L10) | The concatenation list omits 8 codes that `xmltag/redo_all.sh` generates (`ap`, `pd`, `pwkvn`, `lrv`, `abch`, `acph`, `acsj`, `fri`) — the combined report silently misses them, and `docs/TOOLING_MANUAL.md` warns about exactly this trap instead of fixing it. |
| L-5 | [`tests/test_ops_scripts.py#L38-L45`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/tests/test_ops_scripts.py#L38-L45) | `test_hardened_scripts_pass_shellcheck_when_installed` returns early when `shellcheck` is absent — it is absent on the CI runners, so the only shellcheck gate over the 13 hardened scripts is green-by-not-running. (`sh -n` does run, under dash, so syntax is covered; semantics are not.) |
| L-6 | [`iast/transcoder.py#L57`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/iast/transcoder.py#L57) | Dead locals `regexpairs`, `best`; `if (not 'regex' in fsmentry)`; the `deva_slp1` look-ahead nests its `if found:` inside the character loop (harmless today because every vowel sign is one code point, but it is a trap for the next two-character entry). |
| L-7 | [`.github/workflows/dependabot-auto-merge.yml#L34-L35`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/.github/workflows/dependabot-auto-merge.yml#L34-L35) | Approves and merges **every** Dependabot PR, major bumps included (the gating condition exists only as a comment), with `|| gh pr merge --squash` as a fallback that bypasses required checks. Currently scoped to `github-actions` only, 5 PRs/week, so blast radius is the workflow supply chain itself. |

---

## Verified green

- `python3 -m pytest tests/ -q` → **33 passed** before the change, **34 passed** after (the new regression test).
- `ruff check` with the repo's own `ruff.toml` scope (`E9,F63,F7`, excludes `enhancements/ iast/ stardict/`) → clean.
- `python3 scripts/changelog_duplicate_bullets.py` → `CHANGELOG.md: no duplicated entries` (exit 0).
- `python3 scripts/changelog_released_headings.py` → `CHANGELOG.md: unchanged vs HEAD — no released heading removed` (exit 0).
- `sh -n` over all 13 hardened wrappers → clean; `scripts/*.py`, `tools/*.py` compile (`py_compile`).
- Live GitHub: the three workflows on `main@b220861` are green (CI 24 s, Changelog lint 25 s, CodeQL 1 m 18 s);
  `Dependabot auto-merge` correctly skipped on the last PR.
- Transliteration round-trip spot check (slp1→roman→slp1): `rAma, saMskftam, kfzRa, agni, ziva, ityAhuH, a, A, i, f`
  → all byte-identical on return; missing table raises `OSError` instead of passing input through (slice #483 holds).
- No committed secrets: pattern sweep over `*.py|*.sh|*.json|*.yml` returns only `secrets.GITHUB_TOKEN` uses.

## Notes for the next session

- `enhancements/code/scanparse.py`, `cp1252_utf8.py`, `utf8_cp1252.py` all sit in `enhancements/`, which
  `ruff.toml` excludes wholesale — that is why MEDIUM-2 survived review. The exclusion is right for the
  Python-2 archives; it also covers three Python-3 utilities. Narrowing the exclude to the actual Python-2
  files (`updateByLine_python2.py`, `issue10/suggest.py`, `issue10/levenshtein.py`) would put them under lint.
- `stardict/` is excluded from ruff too, and its `make_babylon.py` is the only remaining Python-3 exporter
  surface with no test at all.
- Nothing in this report was auto-fixed except HIGH-1 (MG ruling 26-09-2026: HIGH code only).

---

## Pass 2 — Interactive day hunt (post-PR #509 @ `857dce2`)

Scope: newly extracted [`cologne_tools/`](https://github.com/sanskrit-lexicon/COLOGNE/tree/main/cologne_tools)
(`__init__.py`, `changes.py`, `entries.py`, `transliteration.py`, `unicode_audit.py`, `xml_tags.py`),
`scripts/`, `enhancements/code/xmlvalidate.py`, and class-sibling sweep of `HIGH-1` across the repo
(respecting `archive-no-refactor` for `issues/` and `eascii/eachanges-degree/`).

Result: **0 new HIGH, 2 new MEDIUM, 2 new LOW** (+ 1 archival `HIGH-1` class sibling noted; `L-3` still live
via `skip_first_line=True` in `cologne_tools/unicode_audit.py#L33`).

### 🟠 MEDIUM-6 — `cologne_tools/unicode_audit.py`: `unicodedata.name()` crashes on unnamed codepoints

[`cologne_tools/unicode_audit.py#L51`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/cologne_tools/unicode_audit.py#L51)
(also [`#L77`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/cologne_tools/unicode_audit.py#L77) and
[`#L92`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/cologne_tools/unicode_audit.py#L92))

`write_extended_ascii_report`, `filter_by_unicode_prefix`, and `format_summary_tsv_lines` call
`unicodedata.name(ch)` without a default fallback. Any C1 control character (`U+0080`–`U+009F`),
Private Use Area codepoint (`U+E000`–`U+F8FF`), or unassigned character in a digitization stream
raises `ValueError: no such name` and aborts the audit mid-report (unlike
[`enhancements/code/unicode_dump.py#L38-L44`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/enhancements/code/unicode_dump.py#L38-L44),
which handles `ValueError`).

Live evidence (probe on `origin/main@857dce2`):

```text
lines = ["% header", "<L>1", "bad char \x80 and pua \ue000", "<LEND>"]
counts = {'\x80': 1, '\ue000': 1}
write_extended_ascii_report -> ValueError: no such name
filter_by_unicode_prefix    -> ValueError: no such name
format_summary_tsv_lines    -> ValueError: no such name
```

### 🟠 MEDIUM-7 — `enhancements/code/xmlvalidate.py`: exits `0` when DTD validation fails

[`enhancements/code/xmlvalidate.py#L14-L20`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/enhancements/code/xmlvalidate.py#L14-L20)

When `dtd.validate(root)` returns `False`, `validate()` prints `"Problem validating"` and the first
error, then returns normally so the process exits `0`. Any shell caller (`&&`, `set -e`, CI step)
treats invalid XML as a pass.

Live evidence (probe on `origin/main@857dce2`):

```text
$ python3 enhancements/code/xmlvalidate.py bad.xml t.dtd
Problem validating
.../bad.xml:1:0:ERROR:VALID:DTD_CONTENT_MODEL: Element root content does not follow the DTD, expecting (a), got (wrong)
(returncode: 0)
```

### 🟡 LOW findings (Pass 2)

| # | Where | What |
|---|---|---|
| L-8 | [`cologne_tools/changes.py#L84-L90`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/cologne_tools/changes.py#L84-L90) | `new` / `del` assign `[change.newtext]` / `[]` directly instead of `oldrec.pop()` as in the legacy script, so an `ins` followed by `new` on the same input line silently drops the inserted line (`['replaced', 'beta']` instead of preserving `'inserted'`). |
| L-9 | [`cologne_tools/xml_tags.py#L18`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/cologne_tools/xml_tags.py#L18) | `re.sub(r" .*$", "", match.group(1))` leaves a trailing `/` on attribute-less self-closing tags (`<pb/>` → `'pb/'`, while `<div n="1"/>` → `'div'`). |
| — | [`eascii/eachanges-degree/updateByLine.py#L99-L105`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/eascii/eachanges-degree/updateByLine.py#L99-L105) | Archival class sibling of `HIGH-1` (`irec = lnum - 1` wraps `lnum=0` to `recs[-1]`). Frozen under `archive-no-refactor` ([`docs/ARCHIVAL_WORKSPACES.md`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/ARCHIVAL_WORKSPACES.md)); report-only. |

### Verified green (Pass 2 @ `857dce2`)

- `python3 -m pytest tests/ -q` → **41 passed**.
- `python3 scripts/changelog_duplicate_bullets.py` & `python3 scripts/changelog_released_headings.py` → clean (exit 0).
