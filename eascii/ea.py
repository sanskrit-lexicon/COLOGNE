# -*- coding: utf-8 -*-
"""check_ea.py for ap57,ap90 — thin wrapper over cologne_tools.unicode_audit."""

from pathlib import Path
import sys

_ROOT = str(Path(__file__).resolve().parents[1])
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from cologne_tools.cli import make_parser  # noqa: E402
from cologne_tools.unicode_audit import (  # noqa: E402
    count_extended_ascii,
    write_extended_ascii_report,
)


def check_ea(lines):
    """Count non-ASCII characters inside entries (including metalines)."""
    return count_extended_ascii(lines, metaline_only=False)


def write_ea(fileout, eadict):
    """Write sorted extended-ASCII counts to ``fileout``."""
    write_extended_ascii_report(fileout, eadict)


def main(argv=None):
    parser = make_parser(__doc__)
    parser.add_argument("filein", help="input dictionary text file")
    parser.add_argument("fileout", help="output extended-ASCII report")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    with open(args.filein, encoding="utf-8") as handle:
        lines = [line.rstrip("\r\n") for line in handle]
    write_ea(args.fileout, check_ea(lines))


if __name__ == "__main__":
    main()
