"""xmltag.py — thin wrapper over cologne_tools.xml_tags.

Find occurrence of all instances of xml-type tags inside <L>..<LEND> entries:
 - without attributes:  <tag>
 - exclude closing tag: </tag>
 - with attribute(s):   <tag n="x" m="y"> (record only the tag name)
 - empty tags:          <div n="P"/>
 - pseudo-tags:         <>
 - exclude metaline <L>... and <LEND>
"""

from pathlib import Path
import sys

_ROOT = str(Path(__file__).resolve().parents[1])
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from cologne_tools.cli import make_parser  # noqa: E402
from cologne_tools.xml_tags import (  # noqa: E402
    count_greek_lang as chkgreek,
    gather_open_tags as gather,
)

__all__ = ["chkgreek", "gather"]


def main(argv=None):
    parser = make_parser(__doc__)
    parser.add_argument("filein", help="input dictionary text file")
    parser.add_argument("fileout", help="output tag-frequency file")
    args = parser.parse_args(argv)
    tagsd = gather(args.filein)
    tags = sorted(tagsd.keys())
    with open(args.fileout, "w", encoding="utf-8") as handle:
        for tag in tags:
            handle.write(f"<{tag}> {tagsd[tag]}\n")
    print(len(tags), "distinct tags written to", args.fileout)


if __name__ == "__main__":
    main()
