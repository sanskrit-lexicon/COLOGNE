# IMPLEMENTATION — COLOGNE updateByLine decision packet

_Created: 14-12-2026 · Last updated: 14-12-2026_

_Dr. Mārcis Gasūns_

Companion to
[PLAN_COLOGNE_UPDATEBYLINE_DECISION_PACKET_2026-12.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/PLAN_COLOGNE_UPDATEBYLINE_DECISION_PACKET_2026-12.md).

## W1a — decision packet + triage + meta-docs (GLM, medium (glm-5.4) — re-tiered back 14-12-2026)

1. Read #520's six semantics questions against the current `updateByLine`
   code paths (including the multi change-file mode) and the `csl-corrections`
   monthly-batch consumer. Write the packet (`docs/`, dated): per question —
   the fork in one paragraph, at least two options, blast radius on the
   batches, and a recommendation with its confidence.
2. Triage #497: order the pending host asks by what the packet's answers
   depend on; note the duplicate tracker #477 for a pointer-close (posting
   the close is a human step if host etiquette requires it — draft only).
3. #455 meta-docs pass, bounded to the issue's checklist: add the listed
   documentation files; if the checklist proves unbounded, stop and report
   rather than expanding scope.
4. No code behaviour change in W1a (docs and packet only).

## W1b — run-record duration fix (DeepSeek, medium)

1. In the `changes.update` / `update_combined` paths, capture the start time
   before the work runs so `@@RUN_RECORD@@` `duration_sec` covers the run
   instead of the post-work `from_argv` tail (Dev Notes 12-12-2026, C-F3).
2. Add a timing test with a deliberately slow stub step asserting the record
   covers the stub's duration (with slack), plus the existing record-shape
   assertions unchanged.
3. Diff fence: run-record timing only — no `updateByLine` semantics, no output
   format change.

## Out of scope for wave 1

Implementing any #520 semantics; answering hosts in #497; the #461/#452/#451
backlog beyond what the triage reads; release versioning beyond the next
maintainer cut.
