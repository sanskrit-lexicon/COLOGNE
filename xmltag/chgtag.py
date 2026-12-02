"""chgtag.py — thin wrapper over cologne_tools.xml_tags."""

from pathlib import Path
import sys

_ROOT = str(Path(__file__).resolve().parents[1])
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from cologne_tools.xml_tags import gather_chg_tags as gather  # noqa: E402

__all__ = ["gather"]

if __name__ == "__main__":
    filein = sys.argv[1]
    fileout = sys.argv[2]
    outarr = gather(filein)
    with open(fileout, "w", encoding="utf-8") as handle:
        for out in outarr:
            handle.write(out + "\n")
    print(len(outarr), "instances written to", fileout)
