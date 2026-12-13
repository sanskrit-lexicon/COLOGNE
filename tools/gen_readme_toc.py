#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Regenerate the README table of contents between its marker comments.

The README carries the block::

    <!-- toc -->
    ...
    <!-- /toc -->

and this tool rewrites only what sits between the two markers, so the TOC
cannot drift from the headings by hand-editing. ``--check`` exits 1 when the
block is stale, which is what CI runs (see the ``readme-toc`` job in
``.github/workflows/ci.yml``).

Anchors follow GitHub's slugger for the subset this README uses: lowercase,
inline code and link syntax flattened to their text, everything that is not
a word character, space or hyphen dropped (unicode letters kept), spaces
turned into hyphens, and repeated slugs suffixed ``-1``, ``-2`` ... like
GitHub does. Heading lines inside fenced code blocks are ignored, as is the
"Table of contents" heading itself.

Usage::

    python tools/gen_readme_toc.py            # rewrite README.md in place
    python tools/gen_readme_toc.py --check    # exit 1 if the TOC is stale
    python tools/gen_readme_toc.py --max-level 3 docs/OTHER.md
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

START = "<!-- toc -->"
END = "<!-- /toc -->"
TOC_TITLE_RE = re.compile(r"^table of contents$", re.I)
HEADING_RE = re.compile(r"^(#{2,3})\s+(.*?)\s*#*\s*$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE_RE = re.compile(r"`([^`]*)`")
LINK_RE = re.compile(r"\[([^\]\n]*)\]\([^)\n]*\)")
SLUG_DROP_RE = re.compile(r"[^\w\- ]", re.UNICODE)


def plain_title(title: str) -> str:
    """Flatten inline code and link syntax so the TOC shows readable text."""
    title = INLINE_CODE_RE.sub(r"\1", title)
    return LINK_RE.sub(r"\1", title)


def github_slug(title: str) -> str:
    """GitHub's anchor for a heading, for the ASCII/unicode subset we use."""
    slug = plain_title(title).strip().lower()
    slug = SLUG_DROP_RE.sub("", slug)
    return slug.replace(" ", "-")


def headings(md_text: str, max_level: int = 2) -> list[tuple[int, str, str]]:
    """Return (level, title, anchor) for every TOC-worthy heading, in order."""
    found: list[tuple[int, str, str]] = []
    seen: dict[str, int] = {}
    in_fence = False
    for line in md_text.splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = HEADING_RE.match(line)
        if not match:
            continue
        level = len(match.group(1))
        title = plain_title(match.group(2))
        if level > max_level or TOC_TITLE_RE.match(title):
            continue
        slug = github_slug(title)
        if slug in seen:
            seen[slug] += 1
            slug = f"{slug}-{seen[slug]}"
        else:
            seen[slug] = 0
        found.append((level, title, slug))
    return found


def render_toc(md_text: str, max_level: int = 2) -> str:
    rows = []
    for level, title, slug in headings(md_text, max_level):
        indent = "  " * (level - 2)
        rows.append(f"{indent}- [{title}](#{slug})")
    return "\n".join(rows)


def splice(md_text: str, toc: str) -> str:
    """Replace the block between the markers with ``toc``, canonically spaced."""
    start = md_text.index(START) + len(START)
    end = md_text.index(END)
    return md_text[:start] + "\n" + toc + "\n" + md_text[end:]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("readme", nargs="?", default="README.md", help="Markdown file (default: README.md)")
    parser.add_argument("--check", action="store_true", help="exit 1 if the TOC block is stale")
    parser.add_argument("--max-level", type=int, default=2, choices=(2, 3), help="deepest heading level in the TOC")
    args = parser.parse_args(argv)

    path = Path(args.readme)
    text = path.read_text(encoding="utf-8")
    if START not in text or END not in text or text.index(START) > text.index(END):
        print(f"{path}: missing or misplaced '{START}' / '{END}' markers", file=sys.stderr)
        return 2

    expected = splice(text, render_toc(text, args.max_level))
    if args.check:
        if expected != text:
            print(f"{path}: TOC is stale - run 'python tools/gen_readme_toc.py'", file=sys.stderr)
            return 1
        return 0
    if expected != text:
        path.write_text(expected, encoding="utf-8")
        print(f"{path}: TOC updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
