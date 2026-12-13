_Created: 02-12-2026 · Last updated: 13-12-2026_

# Script Compatibility & Inventory Matrix

Compatibility matrix for every non-archival Python and shell script in `COLOGNE` (51 files total: 8 shared package modules in `cologne_tools/`, 43 executable/support scripts).

Historical scripts inside `issues/407/`, `issues/issue422/`–`issues/issue438/`, and `eascii/eachanges-degree/` are frozen under `archive-no-refactor` and indexed in [`docs/ARCHIVAL_WORKSPACES.md`](ARCHIVAL_WORKSPACES.md).

## Shared Package (`cologne_tools/`)

| Path | Runtime | Dependencies | Role / Exports | Status |
|---|---|---|---|---|
| [`cologne_tools/__init__.py`](../cologne_tools/__init__.py) | Python 3.9+ | stdlib | Public package exports | `active-core` |
| [`cologne_tools/changes.py`](../cologne_tools/changes.py) | Python 3.9+ | stdlib | `Change`, `init_changein`, `update` (`updateByLine` engine) | `active-core` |
| [`cologne_tools/cli.py`](../cologne_tools/cli.py) | Python 3.9+ | stdlib | `make_parser` (shared argparse conventions) | `active-core` |
| [`cologne_tools/run_record.py`](../cologne_tools/run_record.py) | Python 3.9+ | stdlib | `from_argv`/`finish`/`emit` (`@@RUN_RECORD@@` JSON summary) | `active-core` |
| [`cologne_tools/entries.py`](../cologne_tools/entries.py) | Python 3.9+ | stdlib | `iter_entry_lines` (`<L>..<LEND>` / metaline scanner) | `active-core` |
| [`cologne_tools/transliteration.py`](../cologne_tools/transliteration.py) | Python 3.9+ | stdlib | Facade over `iast/transcoder.py` | `active-core` |
| [`cologne_tools/unicode_audit.py`](../cologne_tools/unicode_audit.py) | Python 3.9+ | stdlib | Extended-ASCII counting and TSV summary helpers | `active-core` |
| [`cologne_tools/xml_tags.py`](../cologne_tools/xml_tags.py) | Python 3.9+ | stdlib | `gather_open_tags`, `gather_chg_tags`, `count_greek_lang` | `active-core` |

## Active Core & Export Scripts

| Path | Runtime | Dependencies | Inputs | Outputs | Status |
|---|---|---|---|---|---|
| [`enhancements/code/updateByLine.py`](../enhancements/code/updateByLine.py) | Python 3.9+ | `cologne_tools` (stdlib) | `<filein> <changein> <fileout>` | Patched text file (thin wrapper) | `active-core` |
| [`enhancements/code/xmlvalidate.py`](../enhancements/code/xmlvalidate.py) | Python 3.9+ | `lxml` (`[xmlvalidate]`) | `<xmlfile> <dtdfile>` | Validation status to stdout | `active-core` |
| [`enhancements/code/cp1252_utf8.py`](../enhancements/code/cp1252_utf8.py) | Python 3.9+ | stdlib | `<cp1252_in> <utf8_out>` | UTF-8 converted text file | `active-core` |
| [`enhancements/code/utf8_cp1252.py`](../enhancements/code/utf8_cp1252.py) | Python 3.9+ | stdlib | `<utf8_in> <cp1252_out>` | CP1252 converted text file | `active-core` |
| [`enhancements/code/unicode_dump.py`](../enhancements/code/unicode_dump.py) | Python 3.9+ | stdlib | `<input.txt> <output.txt>` | Codepoint/name report | `active-core` |
| [`enhancements/code/scanparse.py`](../enhancements/code/scanparse.py) | Python 3.9+ | stdlib | `<in.txt> <scan_out> <other_out>` | Split scan vs. other records | `active-core` |
| [`eascii/ea.py`](../eascii/ea.py) | Python 3.9+ | `cologne_tools` (stdlib) | `<dict.txt> <ea_out.txt>` | Extended-ASCII counts (thin wrapper) | `active-core` |
| [`eascii/easummary.py`](../eascii/easummary.py) | Python 3.9+ | `cologne_tools` (stdlib) | `<csl_orig_dir> <out_prefix>` | `*_greek/arabic/cyrillic.tsv` + `.tsv` | `active-core` |
| [`eascii/easummary_meta.py`](../eascii/easummary_meta.py) | Python 3.9+ | `cologne_tools` (stdlib) | `<csl_orig_dir> <out_prefix>` | Metaline-only `.tsv` summary | `active-core` |
| [`xmltag/xmltag.py`](../xmltag/xmltag.py) | Python 3.9+ | `cologne_tools` (stdlib) | `<dict.txt> <xmltag_out.txt>` | Tag frequency list (thin wrapper) | `active-core` |
| [`xmltag/chgtag.py`](../xmltag/chgtag.py) | Python 3.9+ | `cologne_tools` (stdlib) | `<dict.txt> <chgtag_out.txt>` | Extracted `<chg>...</chg>` lines | `active-core` |
| [`iast/transcoder.py`](../iast/transcoder.py) | Python 3.9+ | stdlib + `iast/*.xml` | Library API (`slp1`/`roman`/…) | Transcoded text (`IOError` on missing XML) | `active-core` |
| [`iast/slp1_iast.py`](../iast/slp1_iast.py) | Python 3.9+ | stdlib + `iast/*.xml` | `<slp1_roman.xml> <out.txt>` | `slp1_iast.txt` + consistency check | `active-core` |
| [`makemd/make_md.py`](../makemd/make_md.py) | Python 3.9+ | `indic-transliteration` (`[markdown]`) | `<dictcode>` + local XML | `MD/<dictcode>/*.md` files | `active-core` |
| [`stardict/make_babylon.py`](../stardict/make_babylon.py) | Python 3.9+ | stdlib + `iast/` XML tables | `<dicts_dir> <dictId>` | `output/<dictId>.babylon` | `active-core` (ported #484) |
| [`stardict/transcoder.py`](../stardict/transcoder.py) | Python 3.9+ | `iast/transcoder.py` | Library shim | Delegates to `iast/transcoder.py` | `active-core` (shim #483) |

## Operational, Governance, and CI Scripts

| Path | Runtime | Dependencies | Inputs | Outputs | Status |
|---|---|---|---|---|---|
| [`eascii/redo_one.sh`](../eascii/redo_one.sh) | POSIX `sh` | `python3`, `CSL_ORIG` | `<dictcode>` | `eascii/eadata/ea_<dict>.txt` | `active-ops` |
| [`eascii/redo_all.sh`](../eascii/redo_all.sh) | POSIX `sh` | `redo_one.sh`, `CSL_ORIG` | None (36 codes) | `eascii/eadata/ea_*.txt` | `active-ops` |
| [`eascii/catall.sh`](../eascii/catall.sh) | POSIX `sh` | `eascii/eadata/*.txt` | None (36 codes) | Combined report to stdout | `active-ops` |
| [`xmltag/redo_one.sh`](../xmltag/redo_one.sh) | POSIX `sh` | `python3`, `CSL_ORIG` | `<dictcode>` | `xmltag/xmltag_<dict>.txt` | `active-ops` |
| [`xmltag/redo_all.sh`](../xmltag/redo_all.sh) | POSIX `sh` | `redo_one.sh`, `CSL_ORIG` | None (44 codes) | `xmltag/xmltag_*.txt` | `active-ops` |
| [`xmltag/catall.sh`](../xmltag/catall.sh) | POSIX `sh` | `xmltag/xmltag_*.txt` | None (44 codes) | Combined report to stdout | `active-ops` |
| [`enhancements/code/dictionary_init.sh`](../enhancements/code/dictionary_init.sh) | POSIX `sh` | `curl`, `unzip`, `OUT_DIR` | `<dictcode>` | Unzipped dictionary zip in `OUT_DIR` | `active-ops` |
| [`iast/install_local.sh`](../iast/install_local.sh) | POSIX `sh` | `cp`, `COLOGNE_ROOT` | None | Copies `iast/*.xml` to `csl-pywork` | `active-ops` |
| [`localinstall/mac/download1.sh`](../localinstall/mac/download1.sh) | POSIX `sh` | `curl`, `unzip` | `<url> <zipname>` | Downloaded + verified zip | `active-ops` |
| [`localinstall/mac/download2.sh`](../localinstall/mac/download2.sh) | POSIX `sh` | `curl`, `unzip` | `<dictcode>` | Verified dictionary files | `active-ops` |
| [`localinstall/mac/download2_all.sh`](../localinstall/mac/download2_all.sh) | POSIX `sh` | `download2.sh` | None | Batch download across dicts | `active-ops` |
| [`localinstall/mac1/download2.sh`](../localinstall/mac1/download2.sh) | POSIX `sh` | `curl`, `unzip` | `<dictcode>` | Verified dictionary files (alt mirror) | `active-ops` |
| [`localinstall/mac1/download2_all.sh`](../localinstall/mac1/download2_all.sh) | POSIX `sh` | `download2.sh` | None | Batch download (alt mirror) | `active-ops` |
| [`stardict/redo.sh`](../stardict/redo.sh) | POSIX `sh` | `python3`, `Cologne_localcopy` | Optional `[dicts_dir]` (36 codes) | `output/*.babylon` | `active-ops` |
| [`tools/propose_cleanup_taxonomy.py`](../tools/propose_cleanup_taxonomy.py) | Python 3.9+ | stdlib | Repo tree | `docs/cleanup/*` taxonomy proposals | `active-ops` |
| [`tools/eval_update_by_line.py`](../tools/eval_update_by_line.py) | Python 3.9+ | stdlib | None (built-in scenario corpus) | Metrics table + optional `--json`, `--gate`, `--check`, `--selftest` | `active-ops` |
| [`tools/gen_readme_toc.py`](../tools/gen_readme_toc.py) | Python 3.9+ | stdlib | `README.md` | Regenerated TOC block, `--check` exit code | `active-ops` |
| [`tools/gen_repo_activity.py`](../tools/gen_repo_activity.py) | Python 3.9+ | stdlib, `git` | Git history (or `docs/figures/repo_activity.csv` in `--check`) | Heatmap + trend SVG, CSV feed, `--check` exit code | `active-ops` |
| [`scripts/changelog_duplicate_bullets.py`](../scripts/changelog_duplicate_bullets.py) | Python 3.9+ | stdlib, `git` (`--staged`/`--ref`) | `CHANGELOG.md` | CI duplicate-bullet check | `repo-governance` |
| [`scripts/changelog_released_headings.py`](../scripts/changelog_released_headings.py) | Python 3.9+ | stdlib, `git` | `CHANGELOG.md` | CI append-only release-heading check | `repo-governance` |

## Sunset & Retired Scripts

| Path | Runtime | Dependencies | Inputs | Outputs | Status |
|---|---|---|---|---|---|
| [`issues/issue442/transform_to_babylon.py`](../issues/issue442/transform_to_babylon.py) | Python 3 | stdlib | `<html_file>` | `test.babylon` (prototype) | `sunset` (#485) |
| [`issues/issue445/serve_api.py`](../issues/issue445/serve_api.py) | Python 3 | `[api]` (`flask*`) | `temp_pwg_10.sqlite` | Local HTTP JSON API (**do not deploy**) | `sunset` (#485) |
| [`enhancements/autocomplete/listsanhw1.py`](../enhancements/autocomplete/listsanhw1.py) | Python 3 | stdlib | `../../../CORRECTIONS/sanhw1/sanhw1.txt` | `hw11.txt` snapshot | `sunset` (#485) |
| [`enhancements/issue10/hw1list.py`](../enhancements/issue10/hw1list.py) | Python 2 | `string.maketrans` | `../../../CORRECTIONS/sanhw1/sanhw1.txt` | Headword list (for `suggest.py`) | `retired` (#485) |
| [`enhancements/issue10/levenshtein.py`](../enhancements/issue10/levenshtein.py) | Python 2 | stdlib (`xrange`) | Library module | Edit-distance helper | `retired` (#484) |
| [`enhancements/issue10/suggest.py`](../enhancements/issue10/suggest.py) | Python 2 | `levenshtein`, `hw1list` | `<word>` | Spelling suggestions | `retired` (#484) |
| [`enhancements/code/updateByLine_python2.py`](../enhancements/code/updateByLine_python2.py) | Python 2 | stdlib | `<filein> <changein> <fileout>` | Patched text file (legacy twin) | `retired` (#484) |

_Dr. Mārcis Gasūns_
