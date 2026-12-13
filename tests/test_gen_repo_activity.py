"""Tests for tools/gen_repo_activity.py - the README activity figures.

The feed is the committed CSV; the SVGs must be a pure function of it (that is
what --check, the CI gate, verifies), and the month series must stay
contiguous so a missing measurement can never render as zero.
"""

import subprocess
import sys

from conftest import ROOT, load_script

ACTIVITY = load_script("tools/gen_repo_activity.py", "gen_repo_activity")

SAMPLE = {
    "2014-01": 1,
    "2014-02": 0,
    "2014-03": 4,
    "2014-04": 7,
    "2014-05": 0,
    "2014-06": 11,
    "2014-07": 2,
}


def run_tool(*args):
    return subprocess.run(
        [sys.executable, str(ROOT / "tools" / "gen_repo_activity.py"), *args],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )


def write_sample(tmp_path, counter=SAMPLE):
    months = ACTIVITY.month_range(counter)
    ACTIVITY.write_outputs(counter, tmp_path)
    return months


def test_level_bins():
    assert [ACTIVITY.level(n) for n in (0, 1, 2, 3, 5, 6, 10, 11, 48)] == [0, 1, 1, 2, 2, 3, 3, 4, 4]


def test_parse_git_dates_counts_per_month():
    text = "2014-01-14\n2014-01-20\n2014-03-02\n2026-12-13\n\n"
    counter = ACTIVITY.parse_git_dates(text)
    assert counter == {"2014-01": 2, "2014-03": 1, "2026-12": 1}


def test_parse_git_dates_ignores_junk_lines():
    assert ACTIVITY.parse_git_dates("not-a-date\n2014-1-4\n") == {}


def test_month_range_fills_gaps_across_years():
    counter = {"2014-11": 1, "2015-02": 2}
    assert ACTIVITY.month_range(counter) == ["2014-11", "2014-12", "2015-01", "2015-02"]


def test_month_range_empty():
    assert ACTIVITY.month_range({}) == []


def test_csv_roundtrip(tmp_path):
    months = write_sample(tmp_path)
    reread = ACTIVITY.read_csv(tmp_path / ACTIVITY.CSV_NAME)
    assert list(reread) == months
    assert reread["2014-06"] == 11
    assert reread["2014-02"] == 0


def test_render_is_deterministic(tmp_path):
    months = ACTIVITY.month_range(SAMPLE)
    assert ACTIVITY.render_heatmap(SAMPLE, months) == ACTIVITY.render_heatmap(SAMPLE, months)
    assert ACTIVITY.render_trend(SAMPLE, months) == ACTIVITY.render_trend(SAMPLE, months)


def test_heatmap_has_one_cell_per_year_month(tmp_path):
    months = ACTIVITY.month_range(SAMPLE)
    svg = ACTIVITY.render_heatmap(SAMPLE, months)
    assert svg.count('class="cell') == 12 * len({m[:4] for m in months})
    assert "2014-06: 11 commits" in svg


def test_trend_is_cumulative_and_ends_at_total():
    months = ACTIVITY.month_range(SAMPLE)
    svg = ACTIVITY.render_trend(SAMPLE, months)
    total = sum(SAMPLE.values())
    assert f">{total}</text>" in svg


def test_check_passes_after_write(tmp_path):
    write_sample(tmp_path)
    assert ACTIVITY.check_outputs(tmp_path) == 0


def test_check_fails_on_tampered_svg(tmp_path):
    write_sample(tmp_path)
    path = tmp_path / ACTIVITY.HEATMAP_NAME
    path.write_text(path.read_text(encoding="utf-8").replace("</svg>", ""), encoding="utf-8")
    assert ACTIVITY.check_outputs(tmp_path) == 1


def test_check_fails_on_gap_in_csv(tmp_path):
    write_sample(tmp_path)
    csv_path = tmp_path / ACTIVITY.CSV_NAME
    lines = csv_path.read_text(encoding="utf-8").splitlines()
    csv_path.write_text("\n".join(lines[:3] + lines[4:]) + "\n", encoding="utf-8")
    assert ACTIVITY.check_outputs(tmp_path) == 1


def test_check_fails_on_empty_csv(tmp_path):
    (tmp_path / ACTIVITY.CSV_NAME).write_text("month,commits\n", encoding="utf-8")
    assert ACTIVITY.check_outputs(tmp_path) == 1


def test_repo_figures_are_current():
    """The CI gate, also runnable locally: committed SVGs must match the committed CSV."""
    result = run_tool("--check")
    assert result.returncode == 0, result.stderr
