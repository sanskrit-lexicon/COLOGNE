# ROADMAP — COLOGNE (2026-12 window)

_Created: 14-12-2026 · Last updated: 16-12-2026_

_Dr. Mārcis Gasūns_

Programme view for the December 2026 `/ask-batch` tranche 2. Index:
[PLAN_COLOGNE_UPDATEBYLINE_DECISION_PACKET_2026-12.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/docs/PLAN_COLOGNE_UPDATEBYLINE_DECISION_PACKET_2026-12.md).
Landing route: PR only to `sanskrit-lexicon/COLOGNE` — a human merges.

| Wave | Content | Gate / trigger | State |
|---|---|---|---|
| W1a | `updateByLine` decision packet for #520 + #497 host-asks triage + bounded #455 meta-docs pass (C-F1, C-F2) | The packet records options, not host decisions; #520 and #497 remain open | ✅ Packet merged 16-12-2026, [#540](https://github.com/sanskrit-lexicon/COLOGNE/pull/540) |
| W1b | `@@RUN_RECORD@@` `duration_sec` fix + timing test (C-F3) | Timing fix merged; no repeat implementation needed | ✅ [#539](https://github.com/sanskrit-lexicon/COLOGNE/pull/539) merged 14-12-2026 UTC |
| W2 | Implement the ruled `updateByLine` semantics | packet ruled by MG or the Cologne hosts | ⏸ not minted |

Background facts the roadmap assumes (measured December 2026, see
[.ai_state.md](https://github.com/sanskrit-lexicon/COLOGNE/blob/main/.ai_state.md)):
`main` green, 122/122 tests, no WIP; December shipped the README data-flow
figure picks (#532–#534) and v0.1.1; pending host asks are tracked in #497
(duplicate tracker #477).
