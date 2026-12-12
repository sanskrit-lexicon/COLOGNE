"""updateByLine.py  Begun Apr 10, 2014
 This program is intended to be rather general.
 The 'changein' file consists of a sequence of line pairs:
 nn old old-text
 nn new new-text
 nn is the line number (starting at 1) in the input vcp file.
 'old' and 'new' are fixed.
 old-text should be identical to the text of line nn in input vcp file.
 new-text is the replacement for line nn, written to the output vcp file.
 'changein' file should be utf-8 encoded.
 Nov 16, 2014 comment line
 May 30, 2017.  Allow for 'ins' (insert) and 'del' (delete) in addition to 'new'
   1234 old xyz
   1234 ins uvw
   1234 old xyz
   1234 del
 NOTE: This introduces complications regarding line numbers.
  The interpretation is that
  (a) the line number (1234) represents the line number in the INPUT file
  (b) For 'ins', the inserted line ('uvw') is inserted AFTER this line
  (c) For 'del', the text part is ignored (should typically be blank,
      and there should be a space character after 'del': '1234 del '
 Nov 27, 2018. Changed print X to print(X), for python3 compatibility.
 Thin wrapper delegating to cologne_tools.changes.
"""

from pathlib import Path
import sys

_ROOT = str(Path(__file__).resolve().parents[2])
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from cologne_tools.changes import Change, init_changein, update, update_combined  # noqa: E402
from cologne_tools.cli import make_parser  # noqa: E402

__all__ = ["Change", "init_changein", "update", "update_combined"]


def main(argv=None):
    parser = make_parser(__doc__)
    parser.add_argument("filein", help="input text file")
    parser.add_argument("changein", help="change transactions file")
    parser.add_argument("fileout", help="output text file")
    parser.add_argument(
        "--extra-changes",
        nargs="+",
        metavar="CHANGEIN",
        help="more change files, each addressed to the PRISTINE input; "
        "combined with the primary changein file in ONE pass",
    )
    args = parser.parse_args(argv)
    if args.extra_changes:
        update_combined(args.filein, [args.changein, *args.extra_changes], args.fileout)
    else:
        update(args.filein, args.changein, args.fileout)


if __name__ == "__main__":
    main()

