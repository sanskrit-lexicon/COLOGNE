# -*- coding: utf-8 -*-
"""easummary.py — thin wrapper over cologne_tools.unicode_audit."""

from pathlib import Path
import sys

_ROOT = str(Path(__file__).resolve().parents[1])
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from cologne_tools.cli import make_parser  # noqa: E402
from cologne_tools.unicode_audit import (  # noqa: E402
    DEFAULT_DICTLOS as dictlos,
    EA,
    count_extended_ascii,
    filter_by_unicode_prefix,
    run_summary_cli,
    summarize_dictionaries as summary,
    write_summary_tsv as write_ea,
)


def check_ea(lines):
    """Count non-ASCII characters inside entries (including metalines)."""
    return count_extended_ascii(lines, metaline_only=False)


def filter_greek(eacodes):
    return filter_by_unicode_prefix(eacodes, ("GREEK",))


def filter_arabic(eacodes):
    return filter_by_unicode_prefix(eacodes, ("ARABIC",))


def filter_cyrillic(eacodes):
    return filter_by_unicode_prefix(eacodes, ("CYRILLIC",))


def filter_rest(eacodes):
    return filter_by_unicode_prefix(eacodes, ("GREEK", "ARABIC", "CYRILLIC"), invert=True)


__all__ = [
    "EA",
    "check_ea",
    "dictlos",
    "filter_arabic",
    "filter_cyrillic",
    "filter_greek",
    "filter_rest",
    "summary",
    "write_ea",
]


def main(argv=None):
    parser = make_parser(__doc__)
    parser.add_argument("csl_orig_dir", help="directory containing the csl-orig dictionaries")
    parser.add_argument("out_prefix", help="output prefix for the TSV summaries")
    parser.add_argument(
        "--jobs",
        type=int,
        default=None,
        metavar="N",
        help="worker processes for the per-dictionary scans (default: one per CPU; 1 = in-process)",
    )
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    print(len(dictlos), "dictionary codes")
    run_summary_cli(
        args.csl_orig_dir,
        args.out_prefix,
        metaline_only=False,
        split_scripts=True,
        workers=args.jobs,
    )


if __name__ == "__main__":
    main()
