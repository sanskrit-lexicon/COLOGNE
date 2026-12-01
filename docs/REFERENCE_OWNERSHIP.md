_Created: 01-12-2026 · Last updated: 01-12-2026_

# Reference, External Inventory, and Governance Ownership

This document resolves cleanup slice 9 ([#487](https://github.com/sanskrit-lexicon/COLOGNE/issues/487)) by assigning status (`canonical`, `historical`, `external-inventory`) and update ownership across the **33 reference, external-inventory, and governance files** tracked in [`docs/cleanup/taxonomy_proposals.csv`](cleanup/taxonomy_proposals.csv) (`document-owner` 6 · `archive-no-refactor` non-issue 18 · `keep-maintained` 9, including `.claude/settings.local.json`).

## Ownership & Status Matrix

### 1. `document-owner` files (6 files)

| Path | Status | Owner | Policy & Update Cadence |
|---|---|---|---|
| [`readme_new_dict_addition.md`](../readme_new_dict_addition.md) | **Canonical** | CDSL maintainers (`csl-pywork` / `csl-websanlexicon` / `csl-apidev` / `hwnorm1`) | Load-bearing multi-repo runbook for adding a new dictionary (summarized in [`docs/TOOLING_MANUAL.md`](TOOLING_MANUAL.md#adding-a-new-dictionary-to-cdsl)). Update whenever the onboarding steps across those repos change (known gap: `csl-homepage` and `csl-doc` steps). |
| [`api/readme.md`](../api/readme.md), [`api/getword.md`](../api/getword.md), [`api/listhier.md`](../api/listhier.md), [`api/servepdf.md`](../api/servepdf.md) | **Historical** | `@drdhaval2785` / `csl-apidev` maintainers | Unfinalized 2020 clean-URL (`mod_rewrite`) design notes. Keep read-only for design context; live API changes belong in `csl-apidev`. |
| [`xsswork/readme.txt`](../xsswork/readme.txt) | **Historical** | `@funderburkjim` / PHP web maintainers | 2022 reflected-XSS reproduction memo and rejected `str_replace` blacklist sketch. Read-only pointer; never copy the blacklist filter — contextual output escaping lives in `csl-websanlexicon` / `csl-apidev`. |

### 2. Non-issue `archive-no-refactor` reference & inventory files (18 files)

These files carry `human_decision=archive-no-refactor` in [`docs/cleanup/taxonomy_proposals.csv`](cleanup/taxonomy_proposals.csv) and are preserved read-only:

| Area | Files | Status | Owner | Notes |
|---|---:|---|---|---|
| [`aws/awsintro.txt`](../aws/awsintro.txt) | 1 | **Historical** | `@funderburkjim` / CDSL ops | December 2014 RedHat/Python 2.6 `awscli` S3 upload log; archival only, do not imitate. |
| `aws/aws_*.txt` (8 manifests) | 8 | **External inventory** | `@funderburkjim` / CDSL ops | Read-only snapshots of `s3://sanskrit-lexicon/` objects (`aws_scans_list.txt`, `aws_scans_summary.txt`, `aws_blobs_*_list.txt`, `aws_pdfs_list.txt`, `aws_PWpdfs_list.txt`, `aws_web1_list.txt`, last refreshed 2023). Refresh only on bulk S3 inventory re-export. |
| `misc/` (6 files) | 6 | **Historical** | CDSL maintainers | Read-only scholarly/reference artifacts (`boroo.all`, 2017 broken-link HTML report, Harvard bibliography `.txt`, Kharagpur 2019 `.pptx`, `Devanagari-Scheme.pdf`, `gh_missing.txt`). |
| Root scholarly binaries (3 files) | 3 | **Historical** | CDSL maintainers | `Cologne Digital Sanskrit Dictionaries Harvard Bibliography.pdf`, `Sandhi-Table-27.04.15-Likhushina-ed.doc`, `Sandhi-Table-27.04.15-Likhushina-ed.pdf`. |

### 3. `keep-maintained` governance & roadmap files (9 files)

| Path | Status | Owner | Role |
|---|---|---|---|
| [`README.md`](../README.md) | **Canonical** | `@gasyoun` / CDSL maintainers | Repository entry point and cleanup index |
| [`CLAUDE.md`](../CLAUDE.md), [`CONTRIBUTING.md`](../CONTRIBUTING.md), [`CODE_OF_CONDUCT.md`](../CODE_OF_CONDUCT.md), [`CITATION.cff`](../CITATION.cff) | **Canonical** | `@gasyoun` / CDSL maintainers | Org-baseline governance, issue taxonomy, citation metadata |
| [`.ai_state.md`](../.ai_state.md), [`ARCHITECTURE_REVIEW.md`](../ARCHITECTURE_REVIEW.md) | **Canonical** | `@gasyoun` / CDSL maintainers | Active work queue and modernization roadmap |
| `.gitignore`, `.claude/settings.local.json` | **Canonical** | `@gasyoun` / CDSL maintainers | Repo ignore rules and Claude Code baseline config |

_Dr. Mārcis Gasūns_
