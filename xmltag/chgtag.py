"""chgtag.py — thin wrapper over cologne_tools.xml_tags."""

from pathlib import Path
import sys

_ROOT = str(Path(__file__).resolve().parents[1])
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from cologne_tools.cli import make_parser  # noqa: E402
from cologne_tools.xml_tags import gather_chg_tags as gather  # noqa: E402

__all__ = ["gather"]


def main(argv=None):
    parser = make_parser(__doc__)
    parser.add_argument("filein", help="input dictionary text file")
    parser.add_argument("fileout", help="output <chg> lines file")
    args = parser.parse_args(argv)
    outarr = gather(args.filein)
    with open(args.fileout, "w", encoding="utf-8") as handle:
        for out in outarr:
            handle.write(out + "\n")
    print(len(outarr), "instances written to", args.fileout)


if __name__ == "__main__":
    main()
