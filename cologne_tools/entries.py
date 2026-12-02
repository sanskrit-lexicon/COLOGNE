"""Shared entry and metaline iteration helpers for CDSL digitization files."""

from collections.abc import Iterable, Iterator


def iter_entry_lines(
    lines: Iterable[str],
    *,
    include_metaline: bool = False,
    metaline_only: bool = False,
    skip_first_line: bool = False,
    skip_page_lines: bool = False,
) -> Iterator[str]:
    """Yield lines inside ``<L>...<LEND>`` entries from a digitization stream."""
    in_entry = False
    for iline, raw_line in enumerate(lines):
        if skip_first_line and iline == 0:
            continue
        line = raw_line.rstrip("\r\n")
        if line == "":
            continue
        if line.startswith("<L>"):
            in_entry = True
            if include_metaline or metaline_only:
                yield line
            continue
        if line.startswith("<LEND>"):
            in_entry = False
            continue
        if skip_page_lines and line.startswith("[Page"):
            continue
        if not in_entry or metaline_only:
            continue
        yield line
