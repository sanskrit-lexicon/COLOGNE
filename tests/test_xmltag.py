"""Golden test for xmltag.gather — metaline gating and tag-name counting."""

from conftest import FIXTURES, load_script

xmltag = load_script("xmltag/xmltag.py", "xmltag")


def test_gather_counts_only_open_tags_inside_entries():
    counts = xmltag.gather(str(FIXTURES / "mini_dict.txt"))
    # closing tags are excluded; attribute text is stripped; the pseudo-tag
    # '<>' counts under the empty key; the [Page1] line is outside an entry.
    assert counts == {"": 1, "b": 3, "i": 1}
