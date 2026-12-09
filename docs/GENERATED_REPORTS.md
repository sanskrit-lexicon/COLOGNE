_Created: 30-11-2026 · Last updated: 30-11-2026_

# Generated Reports and Regeneration Commands

This document tracks the **90 generated report files** classified as `generated-report` / `mark-generated` in [`docs/cleanup/taxonomy_proposals.csv`](cleanup/taxonomy_proposals.csv) (cleanup slice 2, [#480](https://github.com/sanskrit-lexicon/COLOGNE/issues/480)).

All 90 files are marked `linguist-generated=true` in [`.gitattributes`](../.gitattributes) so GitHub collapses their diffs in pull requests and excludes them from repository language statistics.

> Note on counts: Issue `#480` summarized the core `xmltag` + `eascii/eadata` + `easummary*.tsv` slice as 86 files; the filled [`taxonomy_proposals.csv`](cleanup/taxonomy_proposals.csv) has **90** `mark-generated` rows once `eascii/all_ea.txt`, `xmltag/chgtag_gra.txt`, `xmltag/chgtag_mw.txt`, and `iast/slp1_iast.txt` are included.

## Inventory & Storage Policy

| Area / Pattern | Count | Generator | Current storage policy |
|---|---:|---|---|
| `xmltag/xmltag_*.txt` | 44 | `xmltag/xmltag.py` via `xmltag/redo_one.sh` / `xmltag/redo_all.sh` | Committed baseline; regenerate on demand, do not hand-edit |
| `xmltag/all_xmltags.txt` | 1 | `xmltag/catall.sh > all_xmltags.txt` | Committed baseline; regenerate on demand, do not hand-edit |
| `xmltag/chgtag_gra.txt`, `xmltag/chgtag_mw.txt` | 2 | `xmltag/chgtag.py` | Committed baseline; regenerate on demand, do not hand-edit |
| `eascii/eadata/ea_*.txt` | 36 | `eascii/ea.py` via `eascii/redo_one.sh` / `eascii/redo_all.sh` | Committed baseline; regenerate on demand, do not hand-edit |
| `eascii/all_ea.txt` | 1 | `eascii/catall.sh > all_ea.txt` | Committed baseline; regenerate on demand, do not hand-edit |
| `eascii/easummary.tsv`, `easummary_arabic.tsv`, `easummary_cyrillic.tsv`, `easummary_greek.tsv` | 4 | `eascii/easummary.py` | Committed baseline; regenerate on demand, do not hand-edit |
| `eascii/easummary_meta.tsv` | 1 | `eascii/easummary_meta.py` | Committed baseline; regenerate on demand, do not hand-edit |
| `iast/slp1_iast.txt` | 1 | `iast/slp1_iast.py` | Committed baseline; regenerate after XML table edits |
| **Total** | **90** | | |

**Storage policy (current):** Keep all 90 generated reports committed as historical audit baselines until a separate storage-policy change introduces `csl-orig`-backed CI or artifact publishing. Do not hand-edit any of these files.

---

## Regeneration Commands

### 1. `xmltag/` reports (47 files)

Prerequisite: sibling `csl-orig` checkout at `../../../cologne/csl-orig/v02/<dict>/<dict>.txt` relative to `xmltag/` (used by the shell wrappers), or pass an explicit input path to `xmltag/xmltag.py` / `xmltag/chgtag.py`.

Run from `xmltag/`:

```bash
# Single dictionary -> xmltag_<dict>.txt
sh redo_one.sh mw

# All 44 dictionary codes -> xmltag_*.txt
sh redo_all.sh

# Aggregate report -> all_xmltags.txt (covers all 44 codes)
sh catall.sh > all_xmltags.txt

# <chg>...</chg> tag extraction examples
python chgtag.py ../../../cologne/csl-orig/v02/gra/gra.txt chgtag_gra.txt
python chgtag.py ../../../cologne/csl-orig/v02/mw/mw.txt chgtag_mw.txt
```

Standalone single-file invocation from the repo root (for any local `csl-orig` path):

```bash
python xmltag/xmltag.py path/to/mw.txt xmltag/xmltag_mw.txt
```

Note: `xmltag/catall.sh` and `xmltag/redo_all.sh` both cover the same 44 dictionary codes (`ap`, `pd`, `pwkvn`, `lrv`, `abch`, `acph`, `acsj`, and `fri` were added to `catall.sh` on 02-12-2026).

---

### 2. `eascii/` reports (42 files)

Prerequisite: sibling `csl-orig` checkout at `../../../cologne/csl-orig` relative to `eascii/` (used by `redo_one.sh`, `redo_all.sh`, `easummary.py`, and `easummary_meta.py`).

Run from `eascii/`:

```bash
# Single dictionary -> eadata/ea_<dict>.txt
sh redo_one.sh mw

# All 36 dictionaries -> eadata/ea_*.txt
sh redo_all.sh

# Aggregate report -> all_ea.txt
sh catall.sh > all_ea.txt

# Cross-dictionary TSVs -> easummary.tsv, easummary_greek.tsv, easummary_arabic.tsv, easummary_cyrillic.tsv
python easummary.py ../../../cologne/csl-orig easummary

# Metaline-only TSV -> easummary_meta.tsv
python easummary_meta.py ../../../cologne/csl-orig easummary_meta
```

Standalone single-file invocation from the repo root:

```bash
python eascii/ea.py path/to/mw.txt eascii/eadata/ea_mw.txt
```

---

### 3. `iast/slp1_iast.txt` (1 file)

Run from `iast/` whenever `iast/slp1_roman.xml` or `iast/roman_slp1.xml` changes:

```bash
cd iast && python slp1_iast.py slp1_roman.xml slp1_iast.txt
```

This regenerates `iast/slp1_iast.txt` and runs the SLP1 ↔ IAST round-trip and key-parity checks.

_Dr. Mārcis Gasūns_
