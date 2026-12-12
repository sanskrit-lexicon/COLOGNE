"""Shared XML-like tag scanning helpers for CDSL digitization files."""

import re

from cologne_tools.entries import iter_entry_lines

# Capture the tag name directly: the name ends at the first space (attributes)
# or `>`, and `[^>]*>` consumes the rest of the tag. One regex pass replaces a
# per-match group() + attribute sub over the ~2.5M tags in PWG.
_TAG_RX = re.compile(r"<([^ >]*)[^>]*>")
_CHG_RX = re.compile(r"<chg.*?</chg>")
_GREEK_RX = re.compile(r'<lang n="greek">.*?</lang>')


def gather_open_tags(filein):
    """Count opening/self-closing XML-like tag names inside ``<L>..<LEND>`` entries."""
    counts = {}
    tag_rx_findall = _TAG_RX.findall
    dict_get = counts.get
    with open(filein, encoding="utf-8") as handle:
        for line in iter_entry_lines(handle):
            for tag in tag_rx_findall(line):
                # Strip the self-closing slash: <pb/> -> pb. Attributes never
                # reach the name: the regex capture stops at the first space.
                tag = tag.rstrip("/")
                if tag.startswith("/"):
                    continue
                counts[tag] = dict_get(tag, 0) + 1
    return counts


def gather_chg_tags(filein):
    """Collect ``<chg ...>...</chg>`` spans inside ``<L>..<LEND>`` entries."""
    spans = []
    with open(filein, encoding="utf-8") as handle:
        for line in iter_entry_lines(handle):
            for match in _CHG_RX.finditer(line):
                spans.append(match.group(0))
    return spans


def count_greek_lang(filein):
    """Return ``(total_matches, matching_lines)`` for ``<lang n=\"greek\">`` tags."""
    ntot = 0
    nline = 0
    with open(filein, encoding="utf-8") as handle:
        for line in handle:
            instances = _GREEK_RX.findall(line)
            ntot += len(instances)
            if instances:
                nline += 1
    return ntot, nline
