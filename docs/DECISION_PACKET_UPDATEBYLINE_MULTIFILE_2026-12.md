# DECISION PACKET — updateByLine multi change-file semantics (#520)

_Created: 16-12-2026 · Last updated: 16-12-2026_

_Dr. Mārcis Gasūns_

**Status: RECOMMENDS, NEVER DECIDES.** Each question below is a fork for MG or
the Cologne hosts to rule; the packet only lays out options, blast radius, and
a recommendation. Ruling any row here starts the later implementation wave
(PLAN_COLOGNE_UPDATEBYLINE_DECISION_PACKET_2026-12.md, "Later waves") — nothing
in this packet changes behaviour, and the repo suite pin (122/122 baseline at
plan time, now 155 tests) is untouched by this docs-only PR.

Executed under Uprava handoff
[H9006](https://github.com/gasyoun/Uprava/blob/main/handoffs/H9006-GLM_COLOGNE_cologne-updatebyline-decision-packet_14.12.26.md)
(C-F1/C-F2 of the December ask-batch, tranche 2). Companion reads:
[PLAN](PLAN_COLOGNE_UPDATEBYLINE_DECISION_PACKET_2026-12.md) ·
[ARCHITECTURE](ARCHITECTURE_COLOGNE_UPDATEBYLINE_DECISION_PACKET.md) ·
[IMPLEMENTATION](IMPLEMENTATION_COLOGNE_UPDATEBYLINE_DECISION_PACKET.md) ·
[VERIFICATION](VERIFICATION_COLOGNE_UPDATEBYLINE_DECISION_PACKET.md).

## 0. Where things stand (ground truth for every row)

- The engine is `cologne_tools/changes.py` (`update`, sequential;
  `update_combined`, one-pass multi-file). Multi-file mode landed in PR
  [#519](https://github.com/sanskrit-lexicon/COLOGNE/pull/519) (commit
  `441817a`); run-record timing fixed in
  [#539](https://github.com/sanskrit-lexicon/COLOGNE/pull/539) (W1b).
- What `_combine` refuses today (fail-closed, `COMBINE ERROR`, exit 1):
  two **different** `new` on one line · `new`+`del` · `del`+`ins`.
  What it accepts: identical duplicate `new` (once); `ins`+`ins` after one
  anchor (file/CLI order); **`new`+`ins` on the same line is also accepted**
  (replacement applied, insertion follows) — worth an explicit ruling even
  though #520's table does not list it (see Q7).
- Every transaction's `old` text is verified against the pristine line
  (`CHANGE ERROR #2`, exit 1). Real catch: the mw files held out of the
  2026-08 batch failed this check against `csl-orig` main — 20,618 of 21,817
  records mismatched after five upstream July commits shifted line 59923 by
  one (batch_20260804/readme.txt, "mw … HELD"). The old-text gate is the
  safety net that catches stale-base queues.
- Byte-for-byte terminator preservation (CRLF/LF/mixed, final-newline state)
  is pinned by tests `test_crlf_line_endings_are_preserved`,
  `test_mixed_endings_are_preserved_per_line`,
  `test_combined_preserves_crlf_endings`,
  `test_insert_after_last_line_without_newline_keeps_file_unterminated`
  (tests/test_update_by_line.py).
- Measured engine quality: `tools/eval_update_by_line.py`, 3 multi-file
  scenarios — combined mode P = R = F0.5 = 1.0000, 0 byte harm; sequential
  fails on old-text mismatch in all three
  ([UPDATE_BY_LINE_EVAL.md](UPDATE_BY_LINE_EVAL.md)).
- **Adoption gap (the real blast-radius driver):** the monthly
  `csl-corrections` batches still do NOT run the engine. The 2026-08 batch
  bypassed it with a bespoke one-pass applier because the then-current
  standalone `updateByLine.py` doubled CR on the Windows setup (+1 byte/line,
  +273,723 bytes measured over ap90), and the 2026-12 batch
  (csl-orig PR [#2927](https://github.com/sanskrit-lexicon/csl-orig/pull/2927))
  again applied its pristine-keyed file with the session scratchpad
  `verify_apply.py` ("updateByLine.py is byte-unsafe on CRLF input" — the
  readme's parenthetical refers to the legacy script lineage; the vendored
  `cologne_tools/changes.py` is the one the tests pin). Multi-file queues are
  recurring, not rare: 2025-04-18 shipped 2 change files for mw and 2 for
  lrv; 2026-08-04 shipped 3 for mw72 and 2 for mw.
- **Queue-collision census (run for this packet):** all 36 queued change
  files across `batch_20240616` → `batch_20261213` + `batch_pending` parse
  in the paired-record format (0 unparseable). Cross-file same-line overlaps
  found: exactly **six** `new`+`new` **different-text** collisions (mw,
  batch_20260804, change_mw_1 × change_mw_2, lines 66396, 320546, 523148,
  560295, 737095, 764585 — Q1's real case) and **one** legal `ins`+`ins`
  overlap (mw72:157919 — Q4's real case). Zero `new`+`del`, zero
  `del`+`ins`, zero identical-text duplicates ever co-existed in one queue.

## 1. The six questions (#520) plus one observed extra

### Q1 — two files `new` the same line to DIFFERENT texts (today: refuse)

**Fork.** Two queued files disagree about what a line should become. The
engine refuses the whole run (exit 1, nothing written). The alternative —
apply one and queue the other — turns a correction pipeline into a
priority-resolution pipeline nobody specified.

- **A. Refuse (status quo).** A same-line textual disagreement is a data bug
  upstream (two correction campaigns touching one entry); a human must
  reconcile the queue.
- **B. Accept with a precedence rule** (last file wins / first file wins).
  Quietly picks a winner; the loser's correction silently disappears.
- **C. Refuse, but emit a machine-readable conflict report** (line, both
  texts, source files) so the queue reconciler (/cologne-correction-queue)
  can resolve without manual archaeology.

**Blast radius (csl-corrections batches).** REAL CASE, shipped: the six mw
lines above in the 2026-08 batch. The two files disagreed because one is a
RULE ("wrap bare `&c.` as `<ab>&c.</ab>`", regenerated against its base) and
the other a hand-list of phw cross-reference fixes — their texts differ in
markup convention, not editorial content. The operator resolved it by
**ordered composition**: apply the phw fixes first, then run the regenerated
`&c.` rule over the whole file ("dissolves the collision with no special
case" — batch_20260804/readme.txt addendum). Under A the engine's refusal
would have forced exactly that reconciliation at queue time instead of
letting a silently-winning markup convention ship; under B the
`<ab>&c.</ab>` wrap would have been dropped on those six lines by whichever
file lost. Under C the conflict report would have named the six lines and
both sources — the reconciliation the addendum documents by hand.

**Recommendation: A + C (refuse, add the conflict report).** Confidence:
high. The one real occurrence proves refusal is survivable (the batch
resolved it) and necessary (the alternative was an untracked markup
convention fight); C turns the refusal into the queue reconciler's input.

### Q2 — one file `new`s, another `del`s the same line (today: refuse)

**Fork.** One campaign corrects the line, another deletes it. Both intents
are exclusive by definition.

- **A. Refuse (status quo).**
- **B. `del` wins** (deletion is the later/larger intent) — would silently
  discard the replacement text.
- **C. `new` wins** (preservation bias) — would resurrect a line another
  campaign decided should not exist.

**Blast radius.** No real occurrence — the 36-file census (§0) found zero
`new`+`del` and zero `del`+`ins` overlaps across every shipped batch and the
pending queue. Under B/C the monthly batch would need an upstream
reconciliation step in /cologne-correction-queue before shipping; today the
queue has no such step, so a silent winner rule would ship an unresolved
editorial disagreement straight into csl-orig.

**Recommendation: A (refuse).** Confidence: high. Unlike Q1 there is no
cheap report variant that resolves the editorial question — a human must
rule which campaign is right; the refusal is the escalation.

### Q3 — one file `del`etes a line, another `ins`erts after it (today: refuse)

**Fork.** File A removes line N, file B wants content appended after line N.
If accepted, what does "after N" mean once N is gone — after the deleted
line's position (B's text floats next to whatever remains), or dropped?

- **A. Refuse (status quo).** The anchor's disappearance invalidates B's
  address.
- **B. Accept, insertion follows the deleted line's position** (B's text
  lands where N used to be, i.e. after N-1's output).
- **C. Accept, insertion is dropped with a warning.**

**Blast radius.** No real occurrence in any shipped batch. A real case would
almost certainly be a scope disagreement (one campaign edits the entry, the
other deletes it) — i.e. the Q2 conflict wearing a different address. Under
B, mw72-style insertion batches would occasionally emit lines anchored to a
deleted entry, which the XML gate (generate_dict.sh) may or may not reject —
untested territory.

**Recommendation: A (refuse).** Confidence: high. The combination is either a
masked Q2 or a stale address; both deserve a human.

### Q4 — several files `ins`ert after the same anchor (today: keep file order)

**Fork.** N files append content after the same pristine line. The engine
keeps them in **file order = CLI argument order**. This is the row with the
clearest real occurrence, and the order is semantically loaded: for
dual-headword registrations the register order inside the entry is editorial.

- **A. Keep file/CLI order (status quo).** Deterministic, but the order is an
  accident of how the batch operator listed arguments.
- **B. Keep file order and document it as the ruling**, adding a
  `--insert-order` escape hatch (e.g. `by-lnum` or explicit sequence file)
  for batches that need a different editorial order.
- **C. Interleave by a deterministic key** (e.g. inserted text sort) —
  reproducible but ignores editorial intent entirely.

**Blast radius.** REAL CASE, shipped: mw72 in the 2026-08 batch —
change_mw72_2.txt and change_mw72_3.txt both insert after pristine line
**157919** (L=21818, the dattika/dattila/dattiya dual-headword family: file 2
carries 3 `ins` at that line, file 3 adds 3 more). The batch applied them in
one pass with file order preserved, and the queue readme itself had already
mandated "apply change_1 and change_2 both against *original* mw72 line
numbers … Prefer applying both in one updateByLine run by concatenating
change files". Any semantics change here retroactively defines what that
shipped PR (csl-orig [#2884/#2885](https://github.com/sanskrit-lexicon/csl-orig/pull/2884))
did — and whether the six inserted lines at L=21818 sit in the intended
editorial order (they shipped dattika/dattila before dattiya by file-order
luck).

**Recommendation: B (ratify file order as the rule; add the escape hatch
only if a real batch ever needs it).** Confidence: medium-high. File order is
already the de-facto shipped semantics and matches "each file is written
against the pristine dictionary" intuition; a Y2K-style escape hatch is cheap
to add later and should not be built speculatively.

### Q5 — two files `new` the same line to the SAME text (today: accept once)

**Fork.** Duplicate delivery of an identical correction through two channels.
Accept-once is idempotent; refusing would punish the queue for redundancy.

- **A. Accept once, count it as one transaction (status quo).**
- **B. Refuse** — duplicates indicate queue-hygiene failure; force cleanup.
- **C. Accept once, but WARN loudly** (file names recorded in the run record)
  so the duplicate is visible without stopping the run.

**Blast radius.** REAL CASE, shipped-as-drop: the 2026-08 batch's
change_ap90_1.txt was byte-identical to an edit already shipping in csl-orig
PR [#2879](https://github.com/sanskrit-lexicon/csl-orig/pull/2879) (sarpis,
L=29859) and was **dropped manually** to avoid a merge collision. The
duplicate arrived through a different channel (an open csl-orig PR), not as
a second queued file — the 36-file census found zero identical-text
`new`+`new` pairs inside any queue — so A's accept-once rule has not yet had
a real in-queue occurrence. But the class it covers is real and recurring
(the same correction promoted twice via two routes), and adopting A formally
plus engine adoption (§0) removes the manual pre-shipment dedup pass in
/cologne-correction-queue that caught the ap90 case.

**Recommendation: A, ideally with C's warning line.** Confidence: high.
Idempotence is the correct semantics for correction queues; C is a one-line
`print` + run-record field.

### Q6 — `ins` after the last line when it has no final newline (today: anchor gains a newline; inserted lines follow; last inserted line stays unterminated)

**Fork.** The pristine file ends mid-line (no terminator). Inserting after
that line forces a terminator somewhere. The engine terminates the anchor
with the file's dominant ending, appends the inserted lines, and leaves the
**last inserted line** unterminated — i.e. the output preserves "file does
not end with a newline" as a property, moving it from the anchor to the last
insert.

- **A. Status quo (anchor terminated, last insert unterminated).**
- **B. Terminate the anchor and terminate all inserts** (output ends with a
  newline) — changes the file-shape property of every dictionary that ends
  unterminated.
- **C. Refuse insertions after an unterminated last line** — forces queue
  hygiene but breaks the legitimate "append entry at EOF" use case, which is
  exactly what the mw72 dual-headword batches do.

**Blast radius.** Cologne dictionary files conventionally end with a final
newline, but the engine must not assume it — mw72-style EOF appends are a
recurring batch pattern (2026-08: 54 `ins` for mw72 across 3 files, appended
at parent-LEND anchors near file regions, not necessarily EOF — but the EOF
case is the degenerate form). B would grow every unterminated-EOF dictionary
by one byte and shift the XML-generation golden checks; C would stop real
batches. The behaviour is pinned by
`test_insert_after_last_line_without_newline_keeps_file_unterminated` and
`test_inserted_line_inherits_anchor_ending`.

**Recommendation: A (status quo).** Confidence: high. It is the only option
that preserves the "no final newline" property byte-for-byte, and it is
already test-pinned; nothing downstream reads "last physical line is the
anchor" in a way A breaks.

### Q7 (packet-extra, not in #520) — `new` + `ins` on the same line (today: ACCEPTED, no ruling requested)

**Fork.** One file replaces line N, another inserts after N. The engine
applies both (replacement, then the insertion). #520's table does not list
this combination, so it is currently ruled by code, not by a human.

- **A. Ratify acceptance (replacement + insertion, in that order).** The
  combination is composable and matches intuition: one campaign fixes the
  line, another appends a child line (e.g. an `<Lbody>` registration after a
  corrected `<LEND>`).
- **B. Refuse**, for symmetry with Q2/Q3 — would break legitimate composite
  queues that fix a line and register content under it in the same batch.
- **C. Accept but require the insertion's `old` to name the POST-replacement
  text** — stricter verification, but breaks the pristine-addressed
  invariant every file is written under.

**Blast radius.** No real occurrence measured in shipped batches (the mw72
trio is ins-only), but composite queues are the natural next batch shape once
the engine is adopted (§0); ruling this now avoids a mid-adoption surprise.

**Recommendation: A (ratify as-is).** Confidence: medium. The pristine
addressing invariant makes the current behaviour the only coherent reading;
ratifying costs one sentence in the docs and one test pin.

## 2. #497 host-asks triage (ordered by packet-dependence)

Fact-check first: the plan doc expected a "duplicate tracker #477" to
pointer-close. **#477 is not a duplicate** — it is a CLOSED H3484
execution-window tracker for the 2026-08 tooling cleanup, with no content
overlap with #497. A search for open duplicates of #497 ("Pending
Cologne-host asks") found none; its cross-reference timeline shows only
merged PRs (#499, #536). Nothing to pointer-close; this packet is the note
the plan asked for.

All seven pending asks in #497 are **packet-independent**: none of the six
semantics rulings above depends on a host action, and none of the host asks
touches `updateByLine`. Ordered by what the packet's answers depend on —
which is nothing — the ordering falls back to the ask's own priority:

| # | Ask (from #497) | Packet-dependence | Note |
|---|---|---|---|
| 0 | **Assignment clarification owed** — funderburkjim commented on #497: "Why do you assign to me? Did you mean @drdhaval2785?" | none | Draft answer below; posting is a human step |
| 1 | csl-homepage#35 — publish new landing page | none | Unchanged priority 1 |
| 2 | csl-apidev#178 — og: link-preview cards (one more pull) | none | |
| 3 | csl-apidev#167 — apidev hardening pull (same pull as #2) | none | |
| 4 | csl-apidev#169 — review + merge 3 audit-residual PRs | none | |
| 5 | DEPLOY_REQUEST_JIM.md — sitemap/robots/canonical host steps | none | |
| 6 | COLOGNE#436 Matomo (ours first, then host deploy) | none | |
| 7 | csl-apidev#47 — simple-search v1.2 master list | none | Ongoing |

**One real packet-adjacent rider:** the #520 six-row sanity check itself is
addressed to the hosts (@funderburkjim @drdhaval2785) — when the packet is
ruled, the ruling should be posted where the hosts already comment (#497 /
#520 thread), and #520's 👍/👀 vote request superseded by the ruling.

Draft (for a human to post, not posted by this PR):

> @funderburkjim — apology for the misassignment; the asks on this list are
> yours only where they touch the serving checkout (items 2/3/5). The
> assignment was a bulk-assign artefact; @drdhaval2785 is the right assignee
> for the dictionary-content items, and we'll fix the assignees on the
> content rows.

## 3. #455 meta-docs pass (bounded to the issue's checklist)

The checklist was executed on the `docs-pass` branch and is **awaiting host
review there** — re-adding the files on `main` would collide with that
branch at merge time. Bounded disposition, item by item:

| #455 item | State | Disposition |
|---|---|---|
| CROSSREF_INDEX.md (created) | on `docs-pass` (+85 lines vs main: absent on main) | **deferred-with-reason**: delivered on branch; merging twice would fork the file |
| LICENSE (MIT) | branch REPLACES main's ~700-line LICENSE with short MIT | **deferred-with-reason**: a license swap is a rights decision for the hosts/MG on the branch review, not a docs-pass side effect — flagged as the one item needing a real look before merge |
| README.md (contents table, org resources, contact) | branch reworks main's README (−867/+162 across the three files) | **deferred-with-reason**: same branch-collision logic |
| Issue templates | deliberately not added (9-label taxonomy already in CLAUDE.md) | **done as documented** — nothing to do |
| "Branch merged to master" | host/MG act on the branch review | out of scope for this packet wave |

Stop-condition check: the checklist proved bounded (five concrete rows, all
dispositioned above); no scope expansion was needed.

## 4. Completeness (VERIFICATION §packet review)

| Requirement | Status |
|---|---|
| All six #520 questions present | 6/6 (+ packet-extra Q7) |
| Each question: fork paragraph | 7/7 |
| Each question: ≥2 options | 7/7 (Q1:3, Q2:3, Q3:3, Q4:3, Q5:3, Q6:3, Q7:3) |
| Each question: blast radius on csl-corrections batches | 7/7 |
| Each question: recommendation + confidence | 7/7 |
| Real queued evidence cited | mw 2026-08 six `new`+`new` markup-convention collisions, resolved by rule-regeneration composition (Q1); mw72:157919 ins+ins (Q4); ap90 sarpis cross-channel duplicate (Q5); mw stale-base refusal (§0); 36-file queue-collision census 2024-06→2026-12 (§0) |
| #497 triage ordered by packet-dependence | §2 (all packet-independent; assignment-clarification rider + draft) |
| #455 checklist dispositioned done/deferred-with-reason | §3 (5/5 rows) |
| Stop conditions hit | none |
| Behaviour change in this packet wave | none (docs-only diff) |

## 5. What this packet does NOT do

- It does not implement any ruled semantics — the implementation wave mints
  only after MG or the hosts rule rows Q1–Q7.
- It does not answer hosts anywhere; §2's draft text is for a human to post.
- It does not adopt the engine into csl-corrections — that adoption (engine
  vs scratchpad `verify_apply.py`) is itself a decision the §0 adoption-gap
  facts feed, and it belongs to the /cologne-correction-queue workflow owner.

_Dr. Mārcis Gasūns_
