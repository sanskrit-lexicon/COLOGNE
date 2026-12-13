# COLOGNE

_Created: 14-01-2014 · Last updated: 13-12-2026_

[![CI](https://github.com/sanskrit-lexicon/COLOGNE/actions/workflows/ci.yml/badge.svg)](https://github.com/sanskrit-lexicon/COLOGNE/actions/workflows/ci.yml)
[![GitHub issues](https://img.shields.io/github/issues/sanskrit-lexicon/COLOGNE)](https://github.com/sanskrit-lexicon/COLOGNE/issues)
[![License: GPL-3.0](https://img.shields.io/github/license/sanskrit-lexicon/COLOGNE)](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/LICENSE)

**Build-meta repository of the Cologne Digital Sanskrit Dictionaries (CDSL)** - the
cross-cutting tooling, architecture review and non-destructive cleanup taxonomy of a
project that has accumulated scripts, generated reports and issue-tracked proposals
since 2014. The taxonomy classifies every file - active tooling vs. generated report
vs. archival issue-work vs. prototype vs. legacy - into a CSV with `human_decision`
left blank, so a maintainer approves, overrides, defers or ignores each row before
anything is moved or deleted. Nothing is auto-deleted by this workflow.

| Fact | Value |
|---|---|
| License | [GPL-3.0](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/LICENSE) |
| Python | 3.11 / 3.13 (CI matrix) |
| Tests | `python -m pytest` |
| Operator manual | [docs/TOOLING_MANUAL.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/TOOLING_MANUAL.md) |
| Changelog | [CHANGELOG.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/CHANGELOG.md) |

## Table of contents

<!-- toc -->
- [Overview](#overview)
- [Quick start](#quick-start)
- [Repository layout](#repository-layout)
- [Repository activity](#repository-activity)
- [Documentation map](#documentation-map)
- [Issues and tracker](#issues-and-tracker)
- [Correcting dictionary source text](#correcting-dictionary-source-text)
- [License, citation, contributing](#license-citation-contributing)
<!-- /toc -->

## Overview

Three documents describe this repo, with different jobs - not three parallel truths:
this README (what the repo is and where to enter it), the
[architecture review](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/ARCHITECTURE_REVIEW.md)
(code-quality findings and the modernization roadmap) and the
[operator manual](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/TOOLING_MANUAL.md)
(how to actually run each tool).

The cleanup programme is the repo's central workflow: a classifier scans the tree and
proposes a lifecycle for every file, a human fills in the `human_decision` column of the
per-file CSV, and only then does a cleanup PR happen. The classification schema, the
summary and the proposed issue backlog live in
[docs/cleanup/](https://github.com/sanskrit-lexicon/COLOGNE/tree/main/docs/cleanup).

## Quick start

```bash
python -m pip install ".[test]"
python -m pytest
```

CI runs the suite on Python 3.11 and 3.13. The tested scripts need only the standard
library; runtime dependencies are grouped by workflow (extras: `api`, `markdown`,
`xmlvalidate`, `test`) in
[pyproject.toml](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/pyproject.toml).

Regenerating the taxonomy proposal is a single command, executed for real against this
repo's tree on 13-12-2026 while writing this README
([tools/propose_cleanup_taxonomy.py](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/tools/propose_cleanup_taxonomy.py)):

```bash
python tools/propose_cleanup_taxonomy.py
```

Actual output (absolute paths shortened to `<repo>/`):

```
Wrote 533 proposals to <repo>/docs/cleanup
- <repo>/docs/cleanup/taxonomy_schema.md
- <repo>/docs/cleanup/taxonomy_summary.md
- <repo>/docs/cleanup/taxonomy_proposals.csv
- <repo>/docs/cleanup/cleanup_issue_backlog.md
```

The generated CSV holds one classified row per scanned file (533 when regenerated
against the current tree on 13-12-2026; the committed CSV holds the last ratified
464-row pass) and leaves `human_decision` and `human_notes` blank. The verification
run's output was discarded (`git restore`) afterwards, so writing this README did not
silently alter the repo's tracked cleanup state.

## Repository layout

| Directory | What it does | Status |
|---|---|---|
| [tools/](https://github.com/sanskrit-lexicon/COLOGNE/tree/main/tools) | cleanup classification and evaluation tooling (`propose_cleanup_taxonomy.py`, `eval_update_by_line.py`) | 🟢 active, headline |
| [cologne_tools/](https://github.com/sanskrit-lexicon/COLOGNE/tree/main/cologne_tools) | shared engine package (change-file parsing, XML tag census, run records) behind the CLI scripts | 🟢 active core |
| [enhancements/code/](https://github.com/sanskrit-lexicon/COLOGNE/tree/main/enhancements/code) | apply change-files to digitizations, XML-validate, encoding helpers (`updateByLine.py`) | 🟢 active core |
| [eascii/](https://github.com/sanskrit-lexicon/COLOGNE/tree/main/eascii) · [xmltag/](https://github.com/sanskrit-lexicon/COLOGNE/tree/main/xmltag) | census of non-ASCII characters · census of XML tags per dictionary | 🟢 active audits |
| [iast/](https://github.com/sanskrit-lexicon/COLOGNE/tree/main/iast) | SLP1⇄IAST transcode tables - source of truth for the live site | 🟢 canonical asset |
| [localinstall/](https://github.com/sanskrit-lexicon/COLOGNE/tree/main/localinstall) | run the whole CDSL site locally (Mac/Windows runbooks) | 🟢 active runbooks |
| [makemd/](https://github.com/sanskrit-lexicon/COLOGNE/tree/main/makemd) · [stardict/](https://github.com/sanskrit-lexicon/COLOGNE/tree/main/stardict) | XML → per-headword Markdown export · StarDict/Babylon export | 🟡 runnable, needs sibling trees |
| [api/](https://github.com/sanskrit-lexicon/COLOGNE/tree/main/api) · [aws/](https://github.com/sanskrit-lexicon/COLOGNE/tree/main/aws) · [misc/](https://github.com/sanskrit-lexicon/COLOGNE/tree/main/misc) · [xsswork/](https://github.com/sanskrit-lexicon/COLOGNE/tree/main/xsswork) | REST-API design spec · S3 manifests · reference artifacts · XSS-hardening notes | 🟡 reference / archival |
| [issues/](https://github.com/sanskrit-lexicon/COLOGNE/tree/main/issues) | per-issue archival workspaces | ⚪ archival |

The full per-directory walkthrough - cheat-sheet, data flow, exact commands, status
verdicts - is in the [operator manual](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/TOOLING_MANUAL.md).

### Data flow

Where the data comes from and goes - a mermaid port of the operator manual's ASCII
flow (inputs are sibling repos/trees, none of them inside COLOGNE):

```mermaid
flowchart TD
    subgraph SIB [sibling repos / trees - not in COLOGNE]
        ORIG["csl-orig/v02/xxx/xxx.txt<br/>dictionary digitizations"]
        PYW["dictcode/pywork/dictcode.xml<br/>pywork-built XML"]
        LOCAL["Cologne_localcopy/id/idxml/xml/<br/>local XML mirror"]
    end
    subgraph TOOLS [COLOGNE tools]
        EA["eascii/ea.py<br/>character census"]
        TAG["xmltag/xmltag.py<br/>tag census"]
        MD["makemd/make_md.py<br/>Markdown export"]
        STAR["stardict/make_babylon.py<br/>Babylon export - py2"]
        UBL["enhancements/code/updateByLine.py<br/>correction engine"]
        TRANS["iast/slp1_roman.xml<br/>transcode source of truth"]
        TX["tools/propose_cleanup_taxonomy.py<br/>cleanup classifier"]
    end
    subgraph OUT [outputs]
        EAD["eadata/ea_xxx.txt<br/>easummary*.tsv"]
        TAGO["xmltag_xxx.txt<br/>all_xmltags.txt"]
        MDO["MD/dict/*.md<br/>Hugo site feed"]
        STARO["output/id.babylon<br/>StarDict toolchain"]
        CLEAN["docs/cleanup/*<br/>human_decision loop"]
        SITE["sanskrit-lexicon.uni-koeln.de<br/>displays"]
    end
    ORIG --> EA
    ORIG --> TAG
    ORIG --> UBL
    PYW --> MD
    LOCAL --> STAR
    EA --> EAD
    TAG --> TAGO
    MD --> MDO
    STAR --> STARO
    UBL -->|"copy_orig.sh: the mutating step"| ORIG
    TRANS --> SITE
    TX --> CLEAN
    classDef input fill:#ddf4ff,stroke:#54aeff,color:#1f2328
    classDef tool fill:#dafbe1,stroke:#4ac26b,color:#1f2328
    classDef out fill:#fff8c5,stroke:#d4a72c,color:#1f2328
    class ORIG,PYW,LOCAL input
    class EA,TAG,MD,STAR,UBL,TRANS,TX tool
    class EAD,TAGO,MDO,STARO,CLEAN,SITE out
```

## Repository activity

![Commits per month by year, 2014-2026](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/figures/repo_activity_heatmap.svg?raw=true)

![Cumulative commits, 2014-2026](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/figures/repo_activity_trend.svg?raw=true)

_Figures: source is the git history of `main` (n = 311 commits at the last refresh, 2014-01-14 → 2026-12-13), rendered as committed SVG by [`tools/gen_repo_activity.py`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/tools/gen_repo_activity.py) from the data table [`docs/figures/repo_activity.csv`](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/figures/repo_activity.csv); heatmap bins 0 · 1-2 · 3-5 · 6-10 · 11+ commits per month. Refresh after merges with `python tools/gen_repo_activity.py`; CI (`readme-figures`) refuses an SVG that disagrees with the committed CSV._

## Documentation map

The [operator manual](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/TOOLING_MANUAL.md)
is the detailed walkthrough of every tooling directory (cheat-sheet, data flow,
per-directory sections, symptom → cause → cure table); its improvement backlog lives in
[TOOLING_MANUAL.meta.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/TOOLING_MANUAL.meta.md).

Everything else lives under [docs/](https://github.com/sanskrit-lexicon/COLOGNE/tree/main/docs)
and in two root-level hubs:

- [docs/cleanup/](https://github.com/sanskrit-lexicon/COLOGNE/tree/main/docs/cleanup) - the
  cleanup taxonomy: schema, summary, per-file approval CSV and proposed issue backlog
  (start at
  [taxonomy_schema.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/cleanup/taxonomy_schema.md)).
- [docs/GENERATED_REPORTS.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/GENERATED_REPORTS.md) -
  inventory, regeneration commands and storage policy for the 90 `mark-generated`
  reports (marked in [.gitattributes](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/.gitattributes)).
- [issues/README.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/issues/README.md) ·
  [docs/ARCHIVAL_WORKSPACES.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/ARCHIVAL_WORKSPACES.md) -
  archival policy and the archival inventories of `issues/` and the snapshot workspaces.
- [docs/REFERENCE_OWNERSHIP.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/REFERENCE_OWNERSHIP.md) ·
  [docs/PROTOTYPES.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/PROTOTYPES.md) ·
  [docs/script_inventory.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/script_inventory.md) -
  ownership verdicts, prototype sunset dispositions, per-script compatibility matrix.
- [ARCHITECTURE_REVIEW.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/ARCHITECTURE_REVIEW.md) -
  architecture review and roadmap.

## Issues and tracker

Every issue lives on the [tracker](https://github.com/sanskrit-lexicon/COLOGNE/issues);
the badge above is the only live count kept here on purpose - hardcoded counts drift
faster than a README can be maintained.

This build-meta repo follows the
[Cologne tooling-repo taxonomy](https://github.com/sanskrit-lexicon/csl-observatory/blob/main/runbook/cologne-tooling-runbook.md)
for new issues (type + severity + milestone labels). Some older issues still carry
legacy dictionary-style labels (`link-target`, `markup`, `scan-quality`,
`text-correction`, …) from before this repo was recategorized; those are migrated
opportunistically rather than in a bulk relabel. The org-level
[Tooling Roadmap](https://github.com/orgs/sanskrit-lexicon/projects/9) project tracks
tool work across all repositories. See
[CLAUDE.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/CLAUDE.md) for the full
label and milestone definitions.

## Correcting dictionary source text

COLOGNE holds build tooling, not the dictionary source files themselves. Corrections to
the actual dictionary text (in `csl-orig`) are never made by hand-editing source - they
go through the change-file workflow documented canonically in
[csl-corrections/docs/correction-workflow.md](https://github.com/sanskrit-lexicon/csl-corrections/blob/main/docs/correction-workflow.md).

## License, citation, contributing

- [LICENSE](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/LICENSE) - GPL-3.0.
- [CITATION.cff](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/CITATION.cff) -
  machine-readable citation metadata.
- [CONTRIBUTING.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/CONTRIBUTING.md) ·
  [CODE_OF_CONDUCT.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/CODE_OF_CONDUCT.md)
- [SECURITY.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/SECURITY.md) - how to
  report a vulnerability.

---

_Dr. Mārcis Gasūns_
