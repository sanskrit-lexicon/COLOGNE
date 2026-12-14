"""Line-verified transaction engine for CDSL change files (updateByLine)."""

import re
import sys

_OLD_RX = re.compile(r"^([0-9]+) old (.*)$")
_NEW_RX = re.compile(r"^([0-9]+) (new|ins|del) (.*)$")


class Change:
    """Single validated ``old`` / ``new|ins|del`` transaction pair."""

    def __init__(self, n, oldline, newline):
        self.n = n
        m_old = _OLD_RX.search(oldline)
        m_new = _NEW_RX.search(newline)
        if not m_old or not m_new:
            self._fail(n, "Change error(1)", oldline, newline)
        nold, oldtext = m_old.group(1), m_old.group(2)
        nnew, self.chgcode, newtext = m_new.group(1), m_new.group(2), m_new.group(3)
        if nold != nnew:
            print(f"Change error(2) @ line {n}:")
            print(f"nold({nold}) != nnew({nnew})")
            self._fail(n, None, oldline, newline)
        self.lnumstr = nold
        self.oldtext = oldtext
        self.newtext = newtext

    @staticmethod
    def _fail(n, heading, oldline, newline):
        if heading:
            print(f"{heading} @ line {n}:")
        print(f"oldline={oldline}")
        print(f"newline={newline}")
        sys.exit(1)


def init_changein(changein):
    """Parse ``changein`` into validated :class:`Change` records."""
    changes = []
    n = 0
    oldline = ""
    with open(changein, encoding="utf-8") as handle:
        for raw_line in handle:
            line = raw_line.rstrip("\r\n")
            if line.startswith(";"):
                continue
            n += 1
            if n % 2 == 1:
                oldline = line
            else:
                changes.append(Change(n - 1, oldline, line))
    if n % 2 != 0:
        print("ERROR init_changein: Expected EVEN number of lines in", changein)
        sys.exit(1)
    return changes


def _split_ending(line):
    """Split one physical line into ``(text, terminator)`` without normalising."""
    if line.endswith("\r\n"):
        return line[:-2], "\r\n"
    if line.endswith("\n"):
        return line[:-1], "\n"
    if line.endswith("\r"):
        return line[:-1], "\r"
    return line, ""


def _dominant_ending(endings):
    """Most common non-empty terminator (first seen wins ties; ``\\n`` if none)."""
    counts = {}
    order = []
    for rec_endings in endings:
        for ending in rec_endings:
            if not ending:
                continue
            if ending not in counts:
                order.append(ending)
            counts[ending] = counts.get(ending, 0) + 1
    if not counts:
        return "\n"
    return max(order, key=counts.__getitem__)


def _read_records(filein):
    """Read ``filein`` keeping every physical line's exact terminator."""
    recs = []
    endings = []
    with open(filein, encoding="utf-8", newline="") as handle:
        for line in handle:
            text, ending = _split_ending(line)
            recs.append([text])
            endings.append([ending])
    return recs, endings


def _write_records(fileout, recs, endings):
    """Write records with their stored terminators; return the line count."""
    with open(fileout, encoding="utf-8", mode="w", newline="") as handle:
        nlines = 0
        for rec, rec_endings in zip(recs, endings):
            for line, ending in zip(rec, rec_endings):
                handle.write(line + ending)
                nlines += 1
    return nlines


def update(filein, changein, fileout):
    """Apply validated ``changein`` transactions to ``filein`` and write ``fileout``."""
    from cologne_tools.run_record import emit, finish, from_argv

    # Run clock starts here, BEFORE the work, so duration_sec covers the run.
    record = from_argv("updateByLine", (filein, changein, fileout))
    changes = init_changein(changein)
    # newline="" keeps every record's exact terminator. CDSL sources are byte-
    # sensitive (CRLF and BOM must survive), and text-mode translation used to
    # rewrite every untouched line (LF -> CRLF on Windows, CRLF -> LF elsewhere).
    recs, endings = _read_records(filein)
    default_ending = _dominant_ending(endings)
    print(len(recs), "lines read from", filein)

    counter = {}
    for change in changes:
        lnum = int(change.lnumstr)
        # Line numbers start at 1; reject <= 0 before indexing so recs[-1] never wraps.
        if lnum < 1 or lnum > len(recs):
            print("lnum error: ", change.lnumstr, "(line numbers start at 1)")
            sys.exit(1)
        oldrec = recs[lnum - 1]
        oldend = endings[lnum - 1]
        if len(oldrec) == 0:
            print("update ERROR #1. record has been deleted for linenum=", lnum)
            sys.exit(1)
        oldtext = oldrec[0]
        if oldtext != change.oldtext:
            print(f"CHANGE ERROR #2: Old mismatch line {change.n} of {changein}")
            print(f"oldtext={oldtext}")
            print(f"chg old={change.oldtext}")
            sys.exit(1)

        # Several transactions may target the same input line (e.g. ins then
        # new). Mutate the original line in place so earlier insertions on that
        # line survive; the legacy engine popped the last record instead.
        if change.chgcode == "new":
            oldrec[0] = change.newtext
        elif change.chgcode == "ins":
            anchor_ending = oldend[-1]
            if not anchor_ending:
                # Anchor was the last line without a terminator: terminate it so
                # the inserted line can follow, and keep the no-final-newline
                # property on the inserted (now last) line.
                oldend[-1] = default_ending
            oldrec.append(change.newtext)
            oldend.append(anchor_ending)
        elif change.chgcode == "del":
            del oldrec[0]
            del oldend[0]

        counter[change.chgcode] = counter.get(change.chgcode, 0) + 1

    nlines = _write_records(fileout, recs, endings)

    print(nlines, "records written to", fileout)
    print(len(changes), "change transactions from", changein)
    for code, count in counter.items():
        print(count, "of type", code)

    record = finish(
        record,
        "ok",
        lines_in=len(recs),
        lines_out=nlines,
        transactions=len(changes),
        by_type=dict(counter),
    )
    emit(record)


def _conflict(changein, change):
    print(f"COMBINE ERROR: conflicting change intents for line {change.lnumstr} in {changein}")
    sys.exit(1)


def _combine(changeins, recs):
    """Merge N pristine-addressed change files into one one-pass plan.

    Every change file is addressed to the *pristine* input, so the plan is
    keyed to original line numbers: one replacement per line, insertions
    collected per anchor in file order. Conflicting intents on one line (two
    different replacements, replacement + deletion, deletion + insertion)
    fail closed. Returns ``(replacements, deletions, insertions, counter,
    total)``.
    """
    replacements = {}
    deletions = set()
    insertions = {}
    counter = {}
    total = 0
    for changein in changeins:
        for change in init_changein(changein):
            total += 1
            counter[change.chgcode] = counter.get(change.chgcode, 0) + 1
            lnum = int(change.lnumstr)
            if lnum < 1 or lnum > len(recs):
                print("lnum error: ", change.lnumstr, "(line numbers start at 1)")
                sys.exit(1)
            oldtext = recs[lnum - 1][0]
            if oldtext != change.oldtext:
                print(f"CHANGE ERROR #2: Old mismatch line {change.n} of {changein}")
                print(f"oldtext={oldtext}")
                print(f"chg old={change.oldtext}")
                sys.exit(1)
            if change.chgcode == "new":
                if lnum in deletions or (
                    lnum in replacements and replacements[lnum] != change.newtext
                ):
                    _conflict(changein, change)
                replacements[lnum] = change.newtext
            elif change.chgcode == "del":
                if lnum in insertions or lnum in replacements:
                    _conflict(changein, change)
                deletions.add(lnum)
            elif change.chgcode == "ins":
                if lnum in deletions:
                    _conflict(changein, change)
                insertions.setdefault(lnum, []).append(change.newtext)
    return replacements, deletions, insertions, counter, total


def update_combined(filein, changeins, fileout):
    """Apply N pristine-addressed change files in ONE pass and write ``fileout``.

    Unlike :func:`update` (sequential transactions mutating a growing record
    list), this is plan-based: every input line is read once, so line numbers
    in every file stay valid even when another file inserts lines before them.
    """
    from cologne_tools.run_record import emit, finish, from_argv

    # Run clock starts here, BEFORE the work, so duration_sec covers the run.
    record = from_argv("updateByLine", (filein, *changeins, fileout))
    recs, endings = _read_records(filein)
    default_ending = _dominant_ending(endings)
    print(len(recs), "lines read from", filein)
    replacements, deletions, insertions, counter, total = _combine(changeins, recs)

    out_recs = []
    out_endings = []
    for lnum, (rec, rec_endings) in enumerate(zip(recs, endings), start=1):
        if lnum in deletions:
            continue
        text = replacements.get(lnum, rec[0])
        ending = rec_endings[0]
        ins_lines = insertions.get(lnum, ())
        if ins_lines and not ending:
            # Unterminated last line: terminate the anchor so the inserted
            # lines can follow; the last inserted line stays unterminated.
            ending = default_ending
        out_recs.append([text])
        out_endings.append([ending])
        for k, ins_text in enumerate(ins_lines):
            out_recs.append([ins_text])
            out_endings.append(["" if not rec_endings[0] and k == len(ins_lines) - 1 else ending])

    nlines = _write_records(fileout, out_recs, out_endings)
    print(nlines, "records written to", fileout)
    print(total, "change transactions from", ", ".join(changeins))
    for code in ("new", "ins", "del"):
        if counter.get(code):
            print(counter[code], "of type", code)

    # Finish the record stamped before the work: finish() measures duration_sec
    # from its _t0, so rebuilding the record here would restart the clock after
    # the run and under-report it (tests/test_run_record.py pins both paths).
    record = finish(
        record,
        "ok",
        lines_in=len(recs),
        lines_out=nlines,
        transactions=total,
        by_type=dict(counter),
    )
    emit(record)
