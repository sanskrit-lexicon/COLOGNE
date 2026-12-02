_Created: 18-07-2026 · Last updated: 30-11-2026_

# Changelog

All notable changes to the COLOGNE build-meta repository are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). This repo has no
version tags to date; entries accumulate under Unreleased until the maintainers
choose to cut a first release.

## [Unreleased]

### Fixed

- **Bug-hunt MEDIUM & LOW follow-ups** (02-12-2026, [report](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/BUGHUNT-FINDINGS-COLOGNE-02.12.2026.md)):
  - `makemd/make_md.py`: sanitized `/` and `\\` in headword stems (and ensured `MD/<dictcode>/` exists) so accented headwords such as `aर/` do not abort mid-export.
  - `enhancements/code/scanparse.py`: yielded the trailing item group instead of dropping it with `return items`.
  - `stardict/make_babylon.py` & `stardict/redo.sh`: created `output/` before writing `.babylon` files, converted `stardict/redo.sh` to POSIX `#!/bin/sh` + `set -eu` without bash arrays, and added it to shellcheck/syntax CI tests.
  - `iast/slp1_iast.py` & `iast/transcoder.py`: removed the hardcoded `0 possible problems found -- see CHK` line, returned the real inversion count from `check1_invert`, fixed the `deva_slp1` multi-char vowel-sign look-ahead check, and dropped dead locals.
  - `cologne_tools/unicode_audit.py` & `cologne_tools/changes.py`: stopped skipping line 0 when it is a `<L>` metaline, and printed plain UTF-8 strings instead of `b'...'` reprs on change errors.
  - `xmltag/catall.sh` & `ruff.toml`: added the 8 missing dictionary codes (`ap`, `pd`, `pwkvn`, `lrv`, `abch`, `acph`, `acsj`, `fri`) so `catall.sh` matches `redo_all.sh` (44 codes), and narrowed `ruff.toml` exclusions to retired Python 2 artifacts only.
- **`updateByLine.py` line-number guard** (nightly bug hunt, 02-12-2026, [report](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/BUGHUNT-FINDINGS-COLOGNE-02.12.2026.md)): a change record addressed to line `0` computed `irec = -1`, so `recs[-1]` handed back the **last** record and the transaction silently rewrote the final line of the input with exit 0 — Python's negative indexing walked straight past the out-of-range guard that already rejects line `99`. `lnum < 1` is now refused before any indexing, pinned by a regression test in `tests/test_update_by_line.py`. The same hunt reports one MEDIUM-class crash left unfixed by rule (a headword containing `/` aborts `makemd/make_md.py` mid-export) and five more MEDIUM / seven LOW findings, none auto-fixed.

- **Operational setup & download hardening** (cleanup slice 8, [#486](https://github.com/sanskrit-lexicon/COLOGNE/issues/486)): hardened `enhancements/code/dictionary_init.sh`, `localinstall/mac/download*.sh`, `localinstall/mac1/download*.sh`, `iast/install_local.sh`, and the `eascii/` & `xmltag/` `redo_*.sh`/`catall.sh` wrappers with `#!/bin/sh` + `set -eu`, input/path validation, HTTPS + `curl -fSL` + `unzip -tq` verification, `download2.sh` existing-directory check fix (`-d "$dictlo"`), and `CSL_ORIG`/`OUT_DIR`/`COLOGNE_ROOT` path overrides; added `tests/test_ops_scripts.py`.
- **Python 3 exporter** (cleanup slice 6, [#484](https://github.com/sanskrit-lexicon/COLOGNE/issues/484)): `stardict/make_babylon.py` ported to Python 3 (`print()`, `range`, bytes→text decoding, raw regex replacements), with an early check for required FSM tables and a clear error before any partial output is written; `stardict/redo.sh` now calls `python3`. The three unneeded legacy scripts (`issue10/suggest.py`, `issue10/levenshtein.py`, `updateByLine_python2.py`) are explicitly marked RETIRED as archival snapshots. Three new tests (18 total).
- **Transliteration consolidation** (cleanup slice 5, [#483](https://github.com/sanskrit-lexicon/COLOGNE/issues/483)): `iast/transcoder.py` is now the single maintained implementation; its FSM XML tables resolve beside the module (no CWD dependence) and a missing table raises `IOError` instead of silently passing input through. `stardict/transcoder.py` is now a thin shim over it, preserving the `import transcoder` contract for `make_babylon.py`. `iast/slp1_iast.py` no longer overrides the table directory and its consistency checks resolve XML module-relatively. Five new tests cover canonical lookup, elements, loud failure and the shim.

### Added

- **Shared `cologne_tools` package & script inventory** ([`ARCHITECTURE_REVIEW.md`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/ARCHITECTURE_REVIEW.md) Phase 1/3): extracted reusable entry iteration (`cologne_tools.entries`), line-change application (`cologne_tools.changes`), extended-ASCII auditing/TSV summaries (`cologne_tools.unicode_audit`), XML tag scanning (`cologne_tools.xml_tags`), and transliteration facade (`cologne_tools.transliteration`) packaged via [`pyproject.toml`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/pyproject.toml); reduced `updateByLine.py`, `eascii/ea.py`, `eascii/easummary.py`, `eascii/easummary_meta.py`, `xmltag/xmltag.py`, and `xmltag/chgtag.py` to thin wrappers. Added [`docs/script_inventory.md`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/script_inventory.md) covering all 46 non-archival `.py`/`.sh` files plus unit and parity tests in [`tests/test_cologne_tools.py`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/tests/test_cologne_tools.py) and [`tests/test_script_inventory.py`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/tests/test_script_inventory.py).
- **Prototype sunset disposition** (cleanup slice 7, [#485](https://github.com/sanskrit-lexicon/COLOGNE/issues/485)): added [`docs/PROTOTYPES.md`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/PROTOTYPES.md) sunsetting all 19 `promote-or-sunset` files (`issues/issue441`–`issue443`, `issue445` local-only Flask prototype, `enhancements/autocomplete/listsanhw1.py`, and retiring Python 2 `enhancements/issue10/hw1list.py`) and added explicit `SUNSET` / `RETIRED` / `DO NOT DEPLOY` notices plus parity tests in [`tests/test_prototypes.py`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/tests/test_prototypes.py).
- **Reference & governance ownership** (cleanup slice 9, [#487](https://github.com/sanskrit-lexicon/COLOGNE/issues/487)): added [`docs/REFERENCE_OWNERSHIP.md`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/REFERENCE_OWNERSHIP.md) assigning status (`canonical`, `historical`, `external-inventory`) and update owners across all 33 reference, AWS inventory, and governance files; added in-place status/safety headers on [`xsswork/readme.txt`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/xsswork/readme.txt), [`api/readme.md`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/api/readme.md), and [`readme_new_dict_addition.md`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/readme_new_dict_addition.md), plus parity tests in [`tests/test_reference_ownership.py`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/tests/test_reference_ownership.py).
- **Archival inventory supplement** (follows up [#481](https://github.com/sanskrit-lexicon/COLOGNE/issues/481) / [#504](https://github.com/sanskrit-lexicon/COLOGNE/pull/504)): added [`docs/ARCHIVAL_WORKSPACES.md`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/ARCHIVAL_WORKSPACES.md) covering all 270 `archival-issue` files (including the 22 non-`issues/` files in `eascii/eachanges-degree/` and `enhancements/` snapshots) plus duplicated script families, and [`tests/test_archival_workspaces.py`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/tests/test_archival_workspaces.py) pinning full 270-row parity.
- **Archival issue-workspace policy & provenance guard** (cleanup slice 3, [#481](https://github.com/sanskrit-lexicon/COLOGNE/issues/481)): added [`issues/README.md`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/issues/README.md) (and updated [`issues/readme.txt`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/issues/readme.txt)) codifying the `archive-no-refactor` policy for all 12 historical issue directories (248 files) while flagging the 4 prototype directories (`issue441`–`issue443`, `issue445`, 17 files) tracked under `#485`; added [`tests/test_archival_issues.py`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/tests/test_archival_issues.py) to guard against accidental deletion or refactoring.
- **Generated-report markings & regeneration docs** (cleanup slice 2, [#480](https://github.com/sanskrit-lexicon/COLOGNE/issues/480)): [`.gitattributes`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/.gitattributes) marks all 90 `mark-generated` files (`xmltag/`, `eascii/`, `iast/slp1_iast.txt`) with `linguist-generated=true`, [`docs/GENERATED_REPORTS.md`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/GENERATED_REPORTS.md) documents their regeneration commands and retained-baseline storage policy, and [`tests/test_generated_reports.py`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/tests/test_generated_reports.py) pins exact parity with `taxonomy_proposals.csv`.
- **Active-core regression suite** (cleanup slice 4, [#482](https://github.com/sanskrit-lexicon/COLOGNE/issues/482)): 10 golden/CLI tests in [`tests/`](https://github.com/sanskrit-lexicon/COLOGNE/tree/main/tests) pin `updateByLine.py` (`new`/`ins`/`del`, stop-on-mismatch, odd transactions, out-of-range lines), `xmltag.gather` and `eascii.check_ea`. No production script was moved or edited.
- **Dependency manifest** [`pyproject.toml`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/pyproject.toml) with workflow extras (`api`, `markdown`, `xmlvalidate`, `test`) and pytest configuration; CI now runs the suite on Python 3.11 and 3.13.

## [0.1.0] - 2026-08-30
### Fixed

- **CodeQL workflow triggers** (H1522 / H1245 find): [`.github/workflows/codeql.yml`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/.github/workflows/codeql.yml) push/PR branches were `master` while the default branch is `main`, so PR-time CodeQL never fired (only the weekly cron). Triggers now target `main`.

### Changed

- `docs/TOOLING_MANUAL.md` estate refresh (H1245, 18-07-2026): fact-check recounts
  against the live tree (`issues/` 265 files not 270; `xmltag/catall.sh` 36 codes
  not 34, the 8 missing codes named; `stardict/redo.sh` 36 not 37; eascii output
  format), an executed `updateByLine.py` worked example (apply + stop-on-mismatch),
  an engine-verification pattern for checkouts without the `cologne/` umbrella
  layout, and a `DeprecationWarning` symptom row. Companion
  `docs/TOOLING_MANUAL.meta.md` gains a `LAST_VERIFIED` verification block
  (6 commands spot-run), a reconciled backlog, and a consolidation verdict.

_Dr. Mārcis Gasūns_
