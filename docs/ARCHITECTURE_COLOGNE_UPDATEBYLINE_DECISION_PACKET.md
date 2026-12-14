# ARCHITECTURE — COLOGNE updateByLine decision packet

_Created: 14-12-2026 · Last updated: 14-12-2026_

_Dr. Mārcis Gasūns_

Companion to
[PLAN_COLOGNE_UPDATEBYLINE_DECISION_PACKET_2026-12.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/PLAN_COLOGNE_UPDATEBYLINE_DECISION_PACKET_2026-12.md).

## Surfaces in scope

- `updateByLine` multi change-file mode (issue #520): the correction-workflow
  core that the monthly `csl-corrections` batches run on. Six open semantics
  questions; each one, guessed wrong, corrupts corrections downstream — which
  is why C-F1 orders a packet before any implementation.
- Pending host asks (issue #497, duplicate tracker #477): the single prioritized
  place the Cologne hosts comment. The W1a triage reads them into the packet's
  blast-radius sections; it does not answer hosts on the plan's behalf.
- Meta-docs (issue #455): the bounded docs-pass checklist, executed inside W1a
  only to the extent the checklist is concrete (C-F2).
- Run records (Dev Notes 12-12-2026): `@@RUN_RECORD@@` `duration_sec` is
  under-reported on long runs because `from_argv` is called after the work
  completes in the `changes.update` / `update_combined` paths (C-F3, W1b).

## Invariants

- The packet recommends; it never decides. Ruling #520 semantics is MG's or
  the hosts' act, recorded after the packet (W2 mints only then).
- No `updateByLine` behaviour change in wave 1: the 122/122 green baseline is
  the pin, and W1b's diff touches run-record timing only.
- Host-facing text (#497 comments, packet circulation) is drafted in-repo;
  posting it is a human step, not a wave-1 action.
