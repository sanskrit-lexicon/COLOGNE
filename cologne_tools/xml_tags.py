"""Shared XML-like tag scanning helpers for CDSL digitization files."""

import re

from cologne_tools.entries import iter_entry_lines

_TAG_RX = re.compile(r"<(.*?)>")
# Attribute portion of a tag; compiled once so the per-match attribute strip
# below does not recompile a pattern for every one of the ~2.5M tags in PWG.
_ATTR_RX = re.compile(r" .*$")
_CHG_RX = re.compile(r"<chg.*?</chg>")
_GREEK_RX = re.compile(r'<lang n="greek">.*?</lang>')


def gather_open_tags(filein):
    """Count opening/self-closing XML-like tag names inside ``<L>..<LEND>`` entries."""
    counts = {}
    tag_rx_match = _TAG_RX.finditer
    attr_sub = _ATTR_RX.sub
    dict_get = counts.get
    with open(filein, encoding="utf-8") as handle:
        for line in iter_entry_lines(handle):
            for match in tag_rx_match(line):
                # Strip attributes and the self-closing slash: <pb/> -> pb,
                # <div n="1"/> -> div. Closing tags are skipped below.
                tag = attr_sub("", match.group(1)).rstrip("/")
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
