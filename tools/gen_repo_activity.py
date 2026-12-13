#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Generate the README activity figures - a year x month heatmap and a monthly
commit trend - as committed SVG, from the repo's git history.

The figure is a *rendered table*, not a hand-drawn picture: the committed
``docs/figures/repo_activity.csv`` is the feed, the two SVGs are its
deterministic rendering, and ``--check`` (the CI gate, ``readme-figures`` job)
re-renders the SVGs from the committed CSV and fails on any mismatch - so an
SVG can never disagree with its data, and a hand-edited SVG is a red check.

The CSV itself is a dated snapshot refreshed with::

    python tools/gen_repo_activity.py            # re-read git, rewrite CSV + SVGs

Refresh it after merges land if you want the figures current; the README
states the data date beside them. Binning for the heatmap: 0 · 1-2 · 3-5 ·
6-10 · 11+ commits per month, GitHub's green ramp.
"""
from __future__ import annotations

import argparse
import csv
import io
import math
import subprocess
import sys
from collections import Counter
from pathlib import Path

OUT_DIR = Path("docs/figures")
CSV_NAME = "repo_activity.csv"
HEATMAP_NAME = "repo_activity_heatmap.svg"
TREND_NAME = "repo_activity_trend.svg"

FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONTH_LABELS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
CELL, GAP = 14, 3
LEFT_LABEL, TOP_LABEL = 36, 18


# ---------------------------------------------------------------- data

def parse_git_dates(text: str) -> Counter:
    """Count commits per ``YYYY-MM`` from ``git log --format=%ad --date=short``."""
    counter: Counter = Counter()
    for line in text.splitlines():
        line = line.strip()
        if len(line) >= 7 and line[4] == "-" and line[:4].isdigit() and line[5:7].isdigit():
            counter[line[:7]] += 1
    return counter


def read_git_months(repo: str = ".") -> Counter:
    result = subprocess.run(
        ["git", "-C", repo, "log", "--format=%ad", "--date=short"],
        capture_output=True, text=True, check=True,
    )
    return parse_git_dates(result.stdout)


def month_range(counter: Counter) -> list[str]:
    """Every ``YYYY-MM`` from the first to the last month with a row (gaps included)."""
    keys = sorted(counter)
    if not keys:
        return []
    (y0, m0), (y1, m1) = (int(p) for p in keys[0].split("-")), (int(p) for p in keys[-1].split("-"))
    months, (y, m) = [], (y0, m0)
    while (y, m) <= (y1, m1):
        months.append(f"{y:04d}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return months


def level(count: int) -> int:
    """Heatmap bin: 0 · 1-2 · 3-5 · 6-10 · 11+."""
    if count <= 0:
        return 0
    if count <= 2:
        return 1
    if count <= 5:
        return 2
    if count <= 10:
        return 3
    return 4


# ---------------------------------------------------------------- csv feed

def render_csv(counter: Counter, months: list[str]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["month", "commits"])
    for month in months:
        writer.writerow([month, counter.get(month, 0)])
    return buf.getvalue()


def read_csv(path: Path) -> Counter:
    counter: Counter = Counter()
    with path.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            counter[row["month"]] = int(row["commits"])
    return counter


# ---------------------------------------------------------------- svg

def _style(extra: str = "") -> str:
    return f"""<style>
    text {{ font: 11px {FONT}; fill: #57606a; }}
    .title {{ font-weight: 600; fill: #1f2328; }}
    .grid {{ stroke: #d0d7de; stroke-width: 1; }}
    .axis {{ stroke: #57606a; stroke-width: 1; }}
    .l0 {{ fill: #ebedf0; }} .l1 {{ fill: #9be9a8; }} .l2 {{ fill: #40c463; }}
    .l3 {{ fill: #30a14e; }} .l4 {{ fill: #216e39; }}
    .cell {{ stroke: #ffffff; stroke-width: 1; }}
    .area-top {{ stop-color: #40c463; stop-opacity: 0.45; }}
    .area-bottom {{ stop-color: #40c463; stop-opacity: 0.06; }}
    .line {{ stroke: #40c463; stroke-width: 1.6; fill: none; }}
    .mean {{ stroke: #216e39; stroke-width: 1.6; fill: none; stroke-dasharray: 5 3; }}
    @media (prefers-color-scheme: dark) {{
      text {{ fill: #8b949e; }}
      .title {{ fill: #e6edf3; }}
      .grid {{ stroke: #30363d; }}
      .l0 {{ fill: #161b22; }} .l1 {{ fill: #0e4429; }} .l2 {{ fill: #006d32; }}
      .l3 {{ fill: #26a641; }} .l4 {{ fill: #39d353; }}
      .cell {{ stroke: #0d1117; }}
      .area-top {{ stop-color: #3fb950; }} .area-bottom {{ stop-color: #3fb950; }}
      .line {{ stroke: #3fb950; }} .mean {{ stroke: #39d353; }}
    }}{extra}
  </style>"""


def render_heatmap(counter: Counter, months: list[str]) -> str:
    """720 px wide - the same canvas as the trend - with the legend and the
    feed's summary stats filling the right half instead of empty margin."""
    years = sorted({int(m[:4]) for m in months})
    width = 720
    top = 30
    grid_w = 12 * (CELL + GAP) - GAP
    grid_h = len(years) * (CELL + GAP) - GAP
    height = top + grid_h + 12
    total = sum(counter.get(m, 0) for m in months)
    active = sum(1 for m in months if counter.get(m, 0))
    busiest = max(months, key=lambda m: counter.get(m, 0))
    mean = total / len(months) if months else 0.0

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="COLOGNE commits per month, {years[0]}-{years[-1]}">',
        "<title>COLOGNE commits per month by year</title>",
        _style(),
        '<text class="title" x="10" y="14">COLOGNE commits per month</text>',
    ]
    # legend, top right: Less [ramp] More, binning rule under it
    swatch_w = 5 * (CELL + GAP) - GAP
    more_x = width - 10
    swatch_x = more_x - 30 - swatch_w
    less_x = swatch_x - 6
    parts.append(f'<text x="{less_x}" y="19" text-anchor="end">Less</text>')
    for lvl in range(5):
        parts.append(
            f'<rect class="l{lvl}" x="{swatch_x + lvl * (CELL + GAP)}" y="7" width="{CELL}" height="{CELL}" rx="2"/>'
        )
    parts.append(f'<text x="{more_x}" y="19" text-anchor="end">More</text>')
    parts.append(f'<text x="{more_x}" y="36" text-anchor="end">bins: 0 · 1-2 · 3-5 · 6-10 · 11+</text>')
    for col, label in enumerate(MONTH_LABELS):
        if col % 2 == 0:
            x = LEFT_LABEL + col * (CELL + GAP) + CELL // 2
            parts.append(f'<text x="{x}" y="{top + 10}" text-anchor="middle">{label}</text>')
    for row, year in enumerate(years):
        y = top + 14 + row * (CELL + GAP)
        parts.append(f'<text x="{LEFT_LABEL - 6}" y="{y + 11}" text-anchor="end">{year}</text>')
        for col in range(12):
            month = f"{year:04d}-{col + 1:02d}"
            count = counter.get(month, 0)
            x = LEFT_LABEL + col * (CELL + GAP)
            parts.append(
                f'<rect class="cell l{level(count)}" x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2">'
                f"<title>{month}: {count} commits</title></rect>"
            )
    # summary panel: every number derived from the same feed
    px = LEFT_LABEL + grid_w + 28
    py = top + 26
    stats = [
        (f"{total} commits", "title"),
        (f"{len(months)} months · {months[0]} to {months[-1]}", ""),
        (f"busiest {busiest}: {counter.get(busiest, 0)} commits", ""),
        (f"mean {mean:.1f} / month · {active} active months", ""),
    ]
    for line, cls in stats:
        attr = f' class="{cls}"' if cls else ""
        parts.append(f'<text{attr} x="{px}" y="{py}">{line}</text>')
        py += 22 if cls else 18
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _nice_step(ymax: int) -> int:
    raw = max(1.0, ymax / 4)
    magnitude = 10 ** int(math.floor(math.log10(raw)))
    for factor in (1, 2, 5, 10):
        if raw <= factor * magnitude:
            return factor * magnitude
    return 10 * magnitude


def render_trend(counter: Counter, months: list[str]) -> str:
    """Cumulative commits - the growth curve. Per-month intensity is the heatmap's job,
    so this panel never squashes 155 quiet months under one busy one."""
    width, height = 720, 240
    left, right, top, bottom = 44, 14, 22, 30
    plot_w = width - left - right
    plot_h = height - top - bottom
    cumulative, total = [], 0
    for month in months:
        total += counter.get(month, 0)
        cumulative.append(total)
    step = _nice_step(cumulative[-1] if cumulative else 0)
    ymax = max(step, ((cumulative[-1] + step - 1) // step) * step) if cumulative else step

    def x(i: int) -> float:
        return left + (i * plot_w / (len(months) - 1) if len(months) > 1 else 0)

    def y(v: float) -> float:
        return top + plot_h - (v / ymax) * plot_h

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="COLOGNE cumulative commits">',
        "<title>COLOGNE cumulative commits by month</title>",
        _style(),
        '<defs><linearGradient id="area-fill" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" class="area-top"/><stop offset="1" class="area-bottom"/>'
        "</linearGradient></defs>",
        f'<text class="title" x="10" y="14">Cumulative commits</text>',
    ]
    for t in range(0, ymax + 1, step):
        yy = y(t)
        parts.append(f'<line class="grid" x1="{left}" y1="{yy:.1f}" x2="{width - right}" y2="{yy:.1f}"/>')
        parts.append(f'<text x="{left - 6}" y="{yy + 4:.1f}" text-anchor="end">{t}</text>')
    area = [f"M {x(0):.1f} {y(0):.1f}"] + [f"L {x(i):.1f} {y(v):.1f}" for i, v in enumerate(cumulative)]
    area.append(f"L {x(len(cumulative) - 1):.1f} {y(0):.1f} Z")
    parts.append(f'<path d="{" ".join(area)}" fill="url(#area-fill)"/>')
    parts.append(
        '<path class="line" d="M ' + " L ".join(f"{x(i):.1f} {y(v):.1f}" for i, v in enumerate(cumulative)) + '"/>'
    )
    last_x, last_y = x(len(cumulative) - 1), y(cumulative[-1])
    parts.append(f'<circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="3" fill="#40c463"/>')
    parts.append(f'<text x="{last_x - 10:.1f}" y="{last_y - 8:.1f}" text-anchor="end">{cumulative[-1]}</text>')
    for i, month in enumerate(months):
        if month.endswith("-01"):
            parts.append(f'<text x="{x(i):.1f}" y="{height - 10}" text-anchor="middle">{month[:4]}</text>')
    parts.append(f'<line class="axis" x1="{left}" y1="{y(0):.1f}" x2="{width - right}" y2="{y(0):.1f}"/>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


# ---------------------------------------------------------------- modes

def write_outputs(counter: Counter, out_dir: Path) -> None:
    months = month_range(counter)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / CSV_NAME).write_text(render_csv(counter, months), encoding="utf-8")
    (out_dir / HEATMAP_NAME).write_text(render_heatmap(counter, months), encoding="utf-8")
    (out_dir / TREND_NAME).write_text(render_trend(counter, months), encoding="utf-8")


def check_outputs(out_dir: Path) -> int:
    """Re-render from the committed CSV; any mismatch (or a gap) is a failure."""
    csv_path = out_dir / CSV_NAME
    if not csv_path.is_file():
        print(f"{csv_path}: missing - run 'python tools/gen_repo_activity.py'", file=sys.stderr)
        return 2
    counter = read_csv(csv_path)
    if not counter:
        print(f"{csv_path}: no rows - the figure feed cannot be empty", file=sys.stderr)
        return 1
    months = month_range(counter)
    expected_months = sorted(counter)
    if months != expected_months:
        print(f"{csv_path}: month series has gaps - every YYYY-MM between the first and last row is required",
              file=sys.stderr)
        return 1
    failures = []
    for name, rendered in (
        (HEATMAP_NAME, render_heatmap(counter, months)),
        (TREND_NAME, render_trend(counter, months)),
    ):
        path = out_dir / name
        if not path.is_file() or path.read_text(encoding="utf-8") != rendered:
            failures.append(name)
    if failures:
        print(f"stale figure(s): {', '.join(failures)} - run 'python tools/gen_repo_activity.py'",
              file=sys.stderr)
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true",
                        help="re-render from the committed CSV and exit 1 on any mismatch")
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR)
    parser.add_argument("--repo", default=".", help="git repository to read (default: .)")
    args = parser.parse_args(argv)
    if args.check:
        return check_outputs(args.out_dir)
    counter = read_git_months(args.repo)
    if not counter:
        print("no commits found - is this a git repository with history?", file=sys.stderr)
        return 2
    write_outputs(counter, args.out_dir)
    months = month_range(counter)
    print(f"Wrote {sum(counter.values())} commits over {len(months)} months to {args.out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
