_Created: 30-11-2026 · Last updated: 01-12-2026_

# Archival Issue Workspaces (`archive-no-refactor`)

This document complements [`issues/README.md`](../issues/README.md) by recording the complete inventory of all **270 `archival-issue` files** classified as `archive-no-refactor` in [`docs/cleanup/taxonomy_proposals.csv`](cleanup/taxonomy_proposals.csv) (cleanup slice 3, [#481](https://github.com/sanskrit-lexicon/COLOGNE/issues/481)) — including the **22 non-`issues/` archival files** under `eascii/eachanges-degree/` and `enhancements/` plus the duplicated script families.

## Preservation Policy

1. **Preserve provenance byte-for-byte:** Historical issue workspaces record the exact scripts, input extracts, change files, and logs used to resolve past dictionary or tooling issues. Do not refactor, reformat, modernize, or deduplicate files inside these directories.
2. **Fix bugs in canonical code, never in historical copies:** Many scripts under `issues/issue422`–`issues/issue432` and `eascii/eachanges-degree/` are verbatim or near-verbatim copies of shared utilities (see [Duplicated Script Families](#duplicated-script-families)). Bugs fixed in one copy are **not** propagated to historical snapshots; active maintenance belongs in `enhancements/code/` or the planned `cologne_tools` package (Phase 3 of [`ARCHITECTURE_REVIEW.md`](../ARCHITECTURE_REVIEW.md)).
3. **Keep new issue work thin:** Future issue-specific work should invoke maintained scripts or shared utilities rather than copying `updateByLine.py` or entry-parsing helpers into new issue directories.
4. **Scope boundary with open slices:**
   - **Excluded `issues/` prototypes (17 files → [#485](https://github.com/sanskrit-lexicon/COLOGNE/issues/485)):** `issues/issue441/`, `issues/issue442/`, `issues/issue443/`, and `issues/issue445/` are classified `prototype` / `promote-or-sunset` and are intentionally **not** frozen as `archival-issue`.
   - **Other `archive-no-refactor` reference material (18 files → [#487](https://github.com/sanskrit-lexicon/COLOGNE/issues/487)):** `aws/` (9 `external-inventory`), `misc/` (6 `reference-doc`), and 3 root scholarly files (`Cologne Digital Sanskrit Dictionaries Harvard Bibliography.pdf`, `Sandhi-Table-27.04.15-Likhushina-ed.doc`, `Sandhi-Table-27.04.15-Likhushina-ed.pdf`) are outside `archival-issue` and are tracked under reference/ownership cleanup.

---

## Inventory of the 270 `archival-issue` Files

### 1. `issues/` archival workspaces (248 files)

Indexed by directory in [`issues/README.md`](../issues/README.md) and [`issues/readme.txt`](../issues/readme.txt):

| Path | Files | Scope / Historical Purpose |
|---|---:|---|
| [`issues/readme.txt`](../issues/readme.txt) | 1 | Legacy plain-text index of `issues/` workspaces |
| `issues/407/` | 52 | Accent-marking audit preceding vowels (`count*.py`, `details*.py`, `changes/`) |
| `issues/issue422/` | 13 | `hwextra`–`Lbody` conversion for `ACC` |
| `issues/issue423/` | 13 | `hwextra`–`Lbody` conversion for `AP90` |
| `issues/issue424/` | 13 | `hwextra`–`Lbody` conversion for `BUR` |
| `issues/issue425/` | 13 | `hwextra`–`Lbody` conversion for `CAE` |
| `issues/issue426/` | 23 | `hwextra`–`Lbody` conversion for `LRV` |
| `issues/issue427/` | 21 | `hwextra`–`Lbody` conversion for `PW` |
| `issues/issue428/` | 21 | `hwextra`–`Lbody` conversion for `PWKVN` |
| `issues/issue429/` | 15 | `hwextra`–`Lbody` conversion for `SHS` |
| `issues/issue431/` | 18 | `hwextra`–`Lbody` conversion for `SKD` |
| `issues/issue432/` | 18 | `hwextra`–`Lbody` conversion for `VCP` |
| `issues/issue438/` | 27 | Literary-source `<ls>` tag expansion trial for `PWG` (`expand_ls*.py`) |
| **Subtotal (`issues/` archival)** | **248** | |

### 2. Non-`issues/` archival workspaces and snapshots (22 files)

| Path | Files | Scope / Historical Purpose |
|---|---:|---|
| `eascii/eachanges-degree/` | 19 | Historical correction batch changing masculine ordinal `º` to degree sign `°` (`changes/*.txt`, `make_change.py`, `redo_changes.sh`, `copy_orig.sh`, `updateByLine.py`) |
| `enhancements/autocomplete/` (`hw1.txt`, `hw11.txt`) | 2 | Historical headword list snapshots (generator `listsanhw1.py` remains `active-core`) |
| `enhancements/issue10/hw11.txt` | 1 | Historical headword list snapshot accompanying the retired Python 2 suggestion prototype (`suggest.py` and `levenshtein.py` were retired in [#484](https://github.com/sanskrit-lexicon/COLOGNE/issues/484)) |
| **Subtotal (non-`issues/`)** | **22** | |
| **Total `archival-issue`** | **270** | |

---

## Excluded `issues/` Prototypes (17 files — tracked in [#485](https://github.com/sanskrit-lexicon/COLOGNE/issues/485))

These four directories live under `issues/` for historical reasons, but carry `lifecycle=prototype` and `human_decision=promote-or-sunset` rather than `archival-issue`:

| Path | Files | Prototype |
|---|---:|---|
| `issues/issue441/` | 5 | XSLT XML-to-HTML entry transform (`abs.xml`, `test.xml`, `transform.xsl`, `output.html`, `readme.md`) |
| `issues/issue442/` | 5 | HTML-to-Babylon/StarDict export prototype (`transform_to_babylon.py`, `test.*`) |
| `issues/issue443/` | 2 | Browser-side search highlight/transliteration prototype (`searchHighlight.js`, `test.html`) |
| `issues/issue445/` | 5 | Flask search API + jQuery frontend prototype (`serve_api.py`, `frontend.html`, `abs.xml`, `transform.xsl`, `readme.md`) |

---

## Duplicated Script Families

`taxonomy_proposals.csv` records the recurring copied scripts across archival directories so future consolidation (Phase 3 `cologne_tools`) works from canonical sources rather than editing copies:

- **Canonical line-change applicator:** [`enhancements/code/updateByLine.py`](../enhancements/code/updateByLine.py) — duplicated in `eascii/eachanges-degree/updateByLine.py` (`dup-015`) and `issues/407/changes/`, `issue426/`, `issue427/`, `issue428/` (`dup-009`).
- **`hwextra`–`Lbody` helper family (`issue422`–`issue432`):** `digentry.py`, `frontback.py`, `info_end.py`, `infotag.py`, `middle.py` (`dup-002`–`dup-006`, 10 copies each), plus dictionary-group variants `k2_paren.py` (`dup-007`), `check_k1_k2.py` (`dup-008`), `convert_hwextra_lbody.py` (`dup-010`, `dup-012`, `dup-017`), `hwextra_adj.py` (`dup-013`), `k1k2_change.py` (`dup-014`), and `convert_metaline_pw.py` (`dup-019`).
- **Headword list snapshot:** `enhancements/autocomplete/hw11.txt` and `enhancements/issue10/hw11.txt` (`dup-016`).

_Dr. Mārcis Gasūns_
