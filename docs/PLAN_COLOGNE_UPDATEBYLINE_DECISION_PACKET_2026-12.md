# PLAN — COLOGNE updateByLine decision packet (2026-12)

_Created: 14-12-2026 · Last updated: 14-12-2026_

_Dr. Mārcis Gasūns_

Staged by `/ask-batch` (December 2026 window, tranche 2) — see the staging manifest
[ASK_BATCH_STAGING_2026-12.md](https://github.com/gasyoun/Uprava/blob/main/ASK_BATCH_STAGING_2026-12.md)
in Uprava. **Nothing in this plan executes until a queued handoff is launched.**
Prior-art consumed, not rebuilt: `main` is green with no WIP (122/122 tests,
after the 9 cleanup slices and the 02-12-2026 bug-hunt follow-ups, recorded in
[.ai_state.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/.ai_state.md));
the December README data-flow figure work (#532–#534) and the v0.1.1 cut show
the docs surface is actively maintained. Landing is PR-only to
`sanskrit-lexicon/COLOGNE` — a human merges.

## Layer documents

- [ROADMAP_COLOGNE_2026-12.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/ROADMAP_COLOGNE_2026-12.md) — waves and gates
- [ARCHITECTURE_COLOGNE_UPDATEBYLINE_DECISION_PACKET.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/ARCHITECTURE_COLOGNE_UPDATEBYLINE_DECISION_PACKET.md) — correction-workflow surface, packet contents
- [IMPLEMENTATION_COLOGNE_UPDATEBYLINE_DECISION_PACKET.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/IMPLEMENTATION_COLOGNE_UPDATEBYLINE_DECISION_PACKET.md) — wave steps per handoff
- [VERIFICATION_COLOGNE_UPDATEBYLINE_DECISION_PACKET.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/VERIFICATION_COLOGNE_UPDATEBYLINE_DECISION_PACKET.md) — tests, packet review, acceptance

## Decisions taken

| # | Decision | Source |
|---|---|---|
| C-F1 | `updateByLine` multi change-file semantics (issue #520, six questions) are settled by a decision packet first — options, blast radius on the `csl-corrections` monthly batches, and a recommendation per question — with no guessed implementation; the #497 host-asks triage rides in the same wave | MG ruling, interactive tranche-2 R1, 14-12-2026 |
| C-F2 | Wave shape sequenced inside the packet wave: #497 triage plus the bounded #455 meta-docs pass; implementation of the ruled semantics is a later wave, minted after the ruling | `(default, not separately ruled)` |
| C-F3 | `@@RUN_RECORD@@` `duration_sec` under-report on long runs (Dev Notes 12-12-2026: `from_argv` called after the work completed) is a small mechanical fix with a timing test, bundled as wave 1b | `(default, not separately ruled)` |

## Wave 1 (queued handoffs)

| Handoff slug | Model tier | Deliverable |
|---|---|---|
| `cologne-updatebyline-decision-packet` | DeepSeek (medium, retiered from GLM at mint 14-12-2026 — GLM lane DEAD) | C-F1/C-F2 packet for #520 (six questions, options + consequences + recommendation each), #497 host-asks triage, bounded #455 meta-docs pass |
| `cologne-run-record-duration-fix` | DeepSeek (medium) | C-F3: start the run clock before the work in the `changes.update`/`update_combined` paths so `duration_sec` covers the run; timing test |

Later waves (not minted by this batch): implementing the ruled `updateByLine`
semantics once the packet is decided (by MG or the Cologne hosts); any #497
host ask that the triage promotes and the hosts accept.

## Autonomy contract

- Scope fence: wave 1 writes a packet, a triage, bounded meta-docs, and one
  timing fix. It implements no `updateByLine` semantics — guessing them is
  exactly what C-F1 forbids, because the monthly corrections batches inherit
  the guess.
- Stop policy: stop and report when a packet question cannot be framed without
  host input that #497 does not already contain, when the #455 checklist turns
  out unbounded, or when a focused test class goes red outside the diff.
- Ambiguity policy: each packet question gets at least two real options with
  blast radius stated against the `csl-corrections` consumer; the packet
  recommends, it never decides.
- Every wave lands by PR to `sanskrit-lexicon/COLOGNE` with the repo test suite
  green; a human merges (PR-only repo).

## Open @DECIDE

None.

_Dr. Mārcis Gasūns_
