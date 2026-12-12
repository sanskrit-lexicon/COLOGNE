"""Shared extended-ASCII (non-ASCII) audit and summary TSV helpers."""

import os
import re
import sys
import unicodedata

from cologne_tools.entries import iter_entry_lines

DEFAULT_DICTLOS = re.split(
    r" +",
    "acc ae ap90 ben   bhs bop bor bur cae "
    "ccs gra gst ieg inm  krm mci md mw mw72 "
    "mwe pe pgn pui    pw pwg sch shs skd "
    "snp stc vcp vei wil  yat lan armh",
)


class EA:
    """Aggregated per-dictionary counts for one extended-ASCII character."""

    def __init__(self, c):
        self.c = c
        self.counts = {}


# Non-ASCII characters only; the regex scans each line in C, so the Python
# loop visits ~1M matches in PWG instead of all ~54M characters.
_NONASCII_RX = re.compile(r"[^\x00-\x7f]")


def count_extended_ascii(lines, *, metaline_only=False):
    """Count non-ASCII characters in entry lines (or metalines only)."""
    counts = {}
    nonascii_findall = _NONASCII_RX.findall
    dict_get = counts.get
    for line in iter_entry_lines(
        lines,
        include_metaline=True,
        metaline_only=metaline_only,
        skip_first_line=False,
        skip_page_lines=True,
    ):
        for ch in nonascii_findall(line):
            counts[ch] = dict_get(ch, 0) + 1
    return counts


def write_extended_ascii_report(fileout, counts):
    """Write sorted single-dictionary extended-ASCII character counts."""
    keys = sorted(counts.keys())
    with open(fileout, "w", encoding="utf-8") as handle:
        for key in keys:
            out = "%s  (\\u%04x) %5d := %s" % (
                key,
                ord(key),
                counts[key],
                unicodedata.name(key, "NO NAME"),
            )
            handle.write(out + "\n")
    print(len(keys), "extended ascii counts written to", fileout)


def _partition_list(seq, size):
    for i in range(0, len(seq), size):
        yield seq[i : i + size]


def summarize_dictionaries(eadicts):
    """Aggregate ``[(dictlo, counts)]`` into ``{char: EA}``."""
    eacodes = {}
    for dictlo, eacounts in eadicts:
        for ch, count in eacounts.items():
            if ch not in eacodes:
                eacodes[ch] = EA(ch)
            eacodes[ch].counts[dictlo] = count
    return eacodes


def filter_by_unicode_prefix(eacodes, prefixes, *, invert=False):
    """Filter ``{char: EA}`` by ``unicodedata.name(char)`` prefix tuple."""
    filtered = {}
    for ch, item in eacodes.items():
        matched = unicodedata.name(ch, "NO NAME").startswith(prefixes)
        if matched != invert:
            filtered[ch] = item
    return filtered


def format_summary_tsv_lines(eacodes, chunksize=5):
    """Format chunked TSV summary lines for ``easummary*.py``."""
    chars = sorted(eacodes.keys())
    header = ["char", "hex", "count", "char name"] + ["dict #"] * chunksize
    outarr = ["\t".join(header)]
    for ch in chars:
        eacode = eacodes[ch]
        c_dictlos = sorted(eacode.counts.keys())
        ntot = sum(eacode.counts[d] for d in c_dictlos)
        first_cols = [ch, "\\u%04x" % ord(ch), str(ntot), unicodedata.name(ch, "NO NAME")]
        blank_cols = ["", "", "", ""]
        for ichunk, chunk in enumerate(_partition_list(c_dictlos, chunksize)):
            cols = first_cols[:] if ichunk == 0 else blank_cols[:]
            dict_cols = [
                f"{chunk[i].ljust(5)} {eacode.counts[chunk[i]]}" if i < len(chunk) else ""
                for i in range(chunksize)
            ]
            outarr.append("\t".join(cols + dict_cols))
    return len(chars), outarr


def write_summary_tsv(fileout, eacodes, chunksize=5):
    """Write a chunked extended-ASCII summary TSV file."""
    nrec, outarr = format_summary_tsv_lines(eacodes, chunksize=chunksize)
    with open(fileout, "w", encoding="utf-8") as handle:
        for out in outarr:
            try:
                handle.write(out + "\n")
            except OSError:
                print("write_ea error:out=", out)
                sys.exit(1)
    print(nrec, "records written to", fileout)


def _scan_dictionary(task):
    """Scan one dictionary file; the unit of work for the process pool."""
    dictlo, csl_orig, metaline_only = task
    filein = f"{csl_orig}/v02/{dictlo}/{dictlo}.txt"
    with open(filein, encoding="utf-8") as handle:
        # Stream the handle: iter_entry_lines rstrips each line anyway, so
        # pre-reading the dictionary only doubled the rstrip and held the
        # whole file in memory.
        return dictlo, count_extended_ascii(handle, metaline_only=metaline_only)


def _scan_dictionaries(csl_orig, dictlos, metaline_only, workers):
    """Scan dictionaries in order, across processes when it pays off."""
    tasks = [(dictlo, csl_orig, metaline_only) for dictlo in dictlos]
    if workers is None:
        workers = min(len(tasks), os.cpu_count() or 1)
    if workers <= 1 or len(tasks) <= 1:
        return [_scan_dictionary(task) for task in tasks]

    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(max_workers=workers) as executor:
        # map preserves input order, so the per-dictionary prints and the TSV
        # columns stay in DEFAULT_DICTLOS order regardless of completion order.
        return list(executor.map(_scan_dictionary, tasks))


def run_summary_cli(
    csl_orig,
    fileout,
    *,
    metaline_only=False,
    split_scripts=False,
    workers=None,
):
    """Run the cross-dictionary extended-ASCII summary pipeline.

    ``workers`` is the number of processes for the 36 independent dictionary
    scans (default: one per CPU, capped at the dictionary count; 1 runs
    in-process).
    """
    from cologne_tools.run_record import emit, finish, from_argv

    record = from_argv("easummary", (csl_orig, fileout), metaline_only=metaline_only)
    eadicts = []
    for dictlo, eacounts in _scan_dictionaries(
        csl_orig, DEFAULT_DICTLOS, metaline_only, workers
    ):
        print(len(eacounts), "extended ascii characters for", dictlo)
        eadicts.append((dictlo, eacounts))

    agg = summarize_dictionaries(eadicts)

    if split_scripts:
        for suffix, prefix in (
            ("greek", ("GREEK",)),
            ("arabic", ("ARABIC",)),
            ("cyrillic", ("CYRILLIC",)),
        ):
            write_summary_tsv(
                f"{fileout}_{suffix}.tsv",
                filter_by_unicode_prefix(agg, prefix),
            )
        rest = filter_by_unicode_prefix(agg, ("GREEK", "ARABIC", "CYRILLIC"), invert=True)
    else:
        rest = filter_by_unicode_prefix(agg, ("GREEK", "ARABIC"), invert=True)
    write_summary_tsv(f"{fileout}.tsv", rest)

    record = finish(record, "ok", dictionaries=len(DEFAULT_DICTLOS), outputs=1)
    emit(record)
