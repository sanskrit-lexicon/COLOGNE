# VERIFICATION — COLOGNE updateByLine decision packet

_Created: 14-12-2026 · Last updated: 14-12-2026_

_Dr. Mārcis Gasūns_

Companion to
[PLAN_COLOGNE_UPDATEBYLINE_DECISION_PACKET_2026-12.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/PLAN_COLOGNE_UPDATEBYLINE_DECISION_PACKET_2026-12.md).

## Automated checks

- `python -m pytest` (repo suite per `CLAUDE.md`) — the 122/122 green baseline
  must hold after every wave PR; W1a is docs-only and must not move it.
- W1b: new timing test — a slow stub step's duration appears in
  `@@RUN_RECORD@@` `duration_sec` (within slack); record shape otherwise
  unchanged.
- Packet completeness check (manual, recorded in the PR body): all six #520
  questions present, each with ≥2 options, blast radius against the
  `csl-corrections` batches, and a recommendation; #497 asks ordered by
  packet-dependence; #455 checklist items each marked done or explicitly
  deferred with a reason.

## Acceptance

- W1a: packet merged as a dated doc; zero behaviour diff (`git diff` shows no
  executable change); suite still 122/122 green (or better only via W1b).
- W1b: timing test green; diff confined to run-record timing paths.
- PR-only landing throughout: a human merges to `sanskrit-lexicon/COLOGNE`.
- Any stop condition from the autonomy contract produces a report naming the
  blocking evidence, and the wave halts there.
