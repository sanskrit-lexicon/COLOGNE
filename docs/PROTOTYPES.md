_Created: 02-12-2026 · Last updated: 02-12-2026_

# Prototypes Disposition (`#485` — Sunset)

This document records the disposition for all **19 `promote-or-sunset` files** in [`docs/cleanup/taxonomy_proposals.csv`](cleanup/taxonomy_proposals.csv) (cleanup slice 7, [#485](https://github.com/sanskrit-lexicon/COLOGNE/issues/485)).

**Decision:** All five prototypes are **sunsetted** as read-only historical/local experiments in `COLOGNE`; none is promoted into a production service or supported workflow here.

## Summary Matrix

| Area | Files | Disposition | Rationale & Canonical Alternative |
|---|---:|---|---|
| [`issues/issue441/`](../issues/issue441/) | 5 | **Sunset (archival experiment)** | XML/XSLT-to-HTML display experiment (`abs.xml`, `test.xml`, `transform.xsl`, `output.html`, `readme.md`) with no production caller. |
| [`issues/issue442/`](../issues/issue442/) | 5 | **Sunset (archival experiment)** | HTML-to-Babylon/StarDict export prototype (`transform_to_babylon.py`, `test.babylon`, `test.dict.dz`, `test.idx`, `test.ifo`). Superseded by Python 3 [`stardict/make_babylon.py`](../stardict/make_babylon.py) (ported in [#484](https://github.com/sanskrit-lexicon/COLOGNE/issues/484)). |
| [`issues/issue443/`](../issues/issue443/) | 2 | **Sunset (archival experiment)** | Browser-side search highlighting & transliteration prototype (`searchHighlight.js`, `test.html`). Builds `RegExp` directly from user input and writes via `innerHTML`; live web UI belongs in `csl-websanlexicon`. |
| [`issues/issue445/`](../issues/issue445/) | 5 | **Sunset (local-only prototype — do not deploy)** | Flask REST API + jQuery search frontend (`serve_api.py`, `frontend.html`, `abs.xml`, `transform.xsl`, `readme.md`). Flagged P1 in [`ARCHITECTURE_REVIEW.md`](../ARCHITECTURE_REVIEW.md#L95-L116) (`debug=True`, blanket CORS, full-table SQLite scans, unvalidated regexes, `.html()` injection); live APIs live in `csl-apidev`. |
| [`enhancements/autocomplete/listsanhw1.py`](../enhancements/autocomplete/listsanhw1.py) | 1 | **Sunset (legacy snapshot generator)** | Reads sibling `../../../CORRECTIONS/sanhw1/sanhw1.txt` to emit the archival `hw11.txt` headword list; retained only as provenance for the committed snapshot. |
| [`enhancements/issue10/hw1list.py`](../enhancements/issue10/hw1list.py) | 1 | **Retired (Python 2 helper)** | Imports Python 2 `string.maketrans`; its only caller ([`enhancements/issue10/suggest.py`](../enhancements/issue10/suggest.py)) was retired in [#484](https://github.com/sanskrit-lexicon/COLOGNE/issues/484). |
| **Total** | **19** | | |

## If Any Prototype Is Revived Later

Per Phase 5 of [`ARCHITECTURE_REVIEW.md`](../ARCHITECTURE_REVIEW.md#L316-L321), do **not** deploy `issues/issue445/` or `issues/issue443/` in place. Any future revival must move out of `issues/` into a dedicated application package or `csl-apidev` / `csl-websanlexicon` with:

- Indexed / FTS SQLite search and pagination instead of full-table Python scans.
- Validated literal vs. bounded regex search modes and proper HTTP error codes.
- Production-safe CORS and `debug=False`.
- Escaped/sanitized frontend rendering (no raw `innerHTML` / jQuery `.html()` injection) and automated API/UI tests.

_Dr. Mārcis Gasūns_
