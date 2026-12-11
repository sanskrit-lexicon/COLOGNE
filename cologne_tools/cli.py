"""Shared argparse conventions for the active COLOGNE command-line tools.

The active tools keep their historical positional arguments so that the shell
workflows in ``eascii/``, ``xmltag/`` and ``stardict/`` keep working unchanged;
argparse adds ``-h``/``--help``, readable usage errors (exit code 2) and one
place to grow common options.
"""

import argparse


def make_parser(description, prog=None, epilog=None):
    """Return an ``ArgumentParser`` using the repository's help conventions.

    ``RawDescriptionHelpFormatter`` keeps the multi-line usage notes that the
    older scripts carried in their module docstrings readable under ``-h``.
    """
    return argparse.ArgumentParser(
        prog=prog,
        description=description,
        epilog=epilog,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
