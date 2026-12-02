_Created: 30-11-2026 · Last updated: 30-11-2026_

# Issue Workspaces (`issues/`) — Archival by Default

Per cleanup slice 3 ([#481](https://github.com/sanskrit-lexicon/COLOGNE/issues/481), ratified 19-07-2026 and filled in [`docs/cleanup/taxonomy_proposals.csv`](../docs/cleanup/taxonomy_proposals.csv) on 25-08-2026), historical issue directories under `issues/` carry the **`archive-no-refactor`** disposition (**248 files**).

## Policy

1. **Preserve provenance as-is.** Do not delete, move, deduplicate, or refactor scripts or fixtures inside archival issue workspaces. Many directories contain copied helpers (such as `updateByLine.py`, `frontback.py`, `digentry.py`, and `convert_hwextra_lbody.py`) captured at the time of each historical campaign.
2. **Use canonical tools for new work.** Maintained code lives outside `issues/`:
   - Line-change & enhancement tools: [`enhancements/code/`](../enhancements/code/)
   - Canonical transliteration: [`iast/`](../iast/)
   - Tag & extended-ASCII audits: [`xmltag/`](../xmltag/), [`eascii/`](../eascii/)
3. **New issue work** should stay thin and import/invoke maintained tooling rather than duplicating scripts into `issues/`.

## Directory Index

### Archival Issue Workspaces (`archive-no-refactor` — 248 files across 12 dirs + `readme.txt`)

- [`407/`](407/) — Accent marking preceding a vowel (issue #407)
- [`issue422/`](issue422/) — `hwextra-Lbody` conversion for `ACC`
- [`issue423/`](issue423/) — `hwextra-Lbody` conversion for `AP90`
- [`issue424/`](issue424/) — `hwextra-Lbody` conversion for `BUR`
- [`issue425/`](issue425/) — `hwextra-Lbody` conversion for `CAE`
- [`issue426/`](issue426/) — `hwextra-Lbody` conversion for `LRV`
- [`issue427/`](issue427/) — `hwextra-Lbody` conversion for `PW`
- [`issue428/`](issue428/) — `hwextra-Lbody` conversion for `PWKVN`
- [`issue429/`](issue429/) — `hwextra-Lbody` conversion for `SHS`
- [`issue431/`](issue431/) — `hwextra-Lbody` conversion for `SKD`
- [`issue432/`](issue432/) — `hwextra-Lbody` conversion for `VCP`
- [`issue438/`](issue438/) — Trial to expand `<ls>` tags from `pwg.xml`

### Prototype Exceptions (sunsetted — 17 files across 4 dirs, [#485](https://github.com/sanskrit-lexicon/COLOGNE/issues/485); see [`docs/PROTOTYPES.md`](../docs/PROTOTYPES.md))

- [`issue441/`](issue441/) — XML/XSL display transform prototype
- [`issue442/`](issue442/) — Babylon export prototype
- [`issue443/`](issue443/) — Search highlight JS/HTML prototype
- [`issue445/`](issue445/) — Local Flask API + HTML search prototype (`serve_api.py`, flagged P1 in `ARCHITECTURE_REVIEW.md`)

_Dr. Mārcis Gasūns_
