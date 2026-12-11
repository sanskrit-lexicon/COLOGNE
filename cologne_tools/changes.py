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


def update(filein, changein, fileout):
    """Apply validated ``changein`` transactions to ``filein`` and write ``fileout``."""
    changes = init_changein(changein)
    with open(filein, encoding="utf-8") as handle:
        recs = [[line.rstrip("\n\r")] for line in handle]
    print(len(recs), "lines read from", filein)

    counter = {}
    for change in changes:
        lnum = int(change.lnumstr)
        # Line numbers start at 1; reject <= 0 before indexing so recs[-1] never wraps.
        if lnum < 1 or lnum > len(recs):
            print("lnum error: ", change.lnumstr, "(line numbers start at 1)")
            sys.exit(1)
        oldrec = recs[lnum - 1]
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
            oldrec.append(change.newtext)
        elif change.chgcode == "del":
            del oldrec[0]

        counter[change.chgcode] = counter.get(change.chgcode, 0) + 1

    with open(fileout, encoding="utf-8", mode="w") as handle:
        nlines = 0
        for rec in recs:
            for line in rec:
                handle.write(f"{line}\n")
                nlines += 1

    print(nlines, "records written to", fileout)
    print(len(changes), "change transactions from", changein)
    for code, count in counter.items():
        print(count, "of type", code)

    from cologne_tools.run_record import emit, finish, from_argv

    record = from_argv("updateByLine", (filein, changein, fileout), lines_in=len(recs))
    record = finish(
        record,
        "ok",
        lines_out=nlines,
        transactions=len(changes),
        by_type=dict(counter),
    )
    emit(record)
