"""Shared utilities for the COLOGNE Sanskrit Lexicon build-meta toolkit."""

from cologne_tools.changes import Change, init_changein, update

try:
    from cologne_tools.changes import update_combined
except ImportError as exc:  # documented "before" engine predates multi-file mode
    if "update_combined" not in str(exc):
        raise
    update_combined = None
from cologne_tools.entries import iter_entry_lines
from cologne_tools.run_record import emit, finish, from_argv
from cologne_tools.transliteration import (
    transcoder_get_dir,
    transcoder_processElements,
    transcoder_processString,
    transcoder_set_dir,
)
from cologne_tools.unicode_audit import (
    EA,
    count_extended_ascii,
    write_extended_ascii_report,
)
from cologne_tools.xml_tags import count_greek_lang, gather_chg_tags, gather_open_tags

__all__ = [
    "Change",
    "EA",
    "count_extended_ascii",
    "count_greek_lang",
    "gather_chg_tags",
    "gather_open_tags",
    "init_changein",
    "iter_entry_lines",
    "transcoder_get_dir",
    "transcoder_processElements",
    "transcoder_processString",
    "transcoder_set_dir",
    "update",
    "write_extended_ascii_report",
]

if update_combined is not None:
    __all__.append("update_combined")

run_record_exports = ["emit", "finish", "from_argv"]
__all__ += run_record_exports
