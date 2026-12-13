"""Tests for tools/gen_readme_toc.py - the README TOC generator and its CI gate."""

import subprocess
import sys
from pathlib import Path

from conftest import ROOT

TOOL = ROOT / "tools" / "gen_readme_toc.py"

SAMPLE = """# Title

## Table of contents

<!-- toc -->
<!-- /toc -->

## First section

```markdown
## not a heading
```

### Sub section

## Second section, with `code` and a [link](https://example.com)

## Second section, with `code` and a [link](https://example.com)
"""


def run_tool(*args):
    return subprocess.run(
        [sys.executable, str(TOOL), *args],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )


def write_sample(tmp_path, text=SAMPLE):
    path = tmp_path / "README.md"
    path.write_text(text, encoding="utf-8")
    return path


def test_check_fails_on_stale_toc(tmp_path):
    path = write_sample(tmp_path)
    result = run_tool("--check", str(path))
    assert result.returncode == 1
    assert "stale" in result.stderr


def test_generate_then_check_passes(tmp_path):
    path = write_sample(tmp_path)
    assert run_tool(str(path)).returncode == 0
    assert run_tool("--check", str(path)).returncode == 0


def test_generated_toc_skips_code_blocks_and_toc_heading(tmp_path):
    path = write_sample(tmp_path)
    run_tool(str(path))
    text = path.read_text(encoding="utf-8")
    block = text.split("<!-- toc -->")[1].split("<!-- /toc -->")[0]
    assert "- [First section](#first-section)" in block
    assert "- [Second section, with code and a link](#second-section-with-code-and-a-link)" in block
    assert "not a heading" not in block
    assert "Table of contents" not in block
    assert "  - [Sub section](#sub-section)" not in block  # max-level 2 by default


def test_duplicate_headings_get_github_suffixes(tmp_path):
    path = write_sample(tmp_path)
    run_tool(str(path))
    block = path.read_text(encoding="utf-8").split("<!-- toc -->")[1]
    assert "(#second-section-with-code-and-a-link)" in block
    assert "(#second-section-with-code-and-a-link-1)" in block


def test_max_level_3_includes_subsections(tmp_path):
    path = write_sample(tmp_path)
    run_tool("--max-level", "3", str(path))
    block = path.read_text(encoding="utf-8").split("<!-- toc -->")[1]
    assert "  - [Sub section](#sub-section)" in block


def test_missing_markers_is_an_error(tmp_path):
    path = write_sample(tmp_path, "# Title\n\n## Section\n")
    result = run_tool("--check", str(path))
    assert result.returncode == 2
    assert "markers" in result.stderr


def test_idempotent(tmp_path):
    path = write_sample(tmp_path)
    run_tool(str(path))
    once = path.read_text(encoding="utf-8")
    run_tool(str(path))
    assert path.read_text(encoding="utf-8") == once


def test_repo_readme_toc_is_current():
    """The CI gate, also runnable locally: README.md's TOC must match its headings."""
    result = run_tool("--check", str(ROOT / "README.md"))
    assert result.returncode == 0, result.stderr


def test_tool_is_stdlib_only():
    import ast

    tree = ast.parse(TOOL.read_text(encoding="utf-8"))
    modules = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module.split(".")[0])
    assert modules <= {"argparse", "re", "sys", "pathlib", "__future__"}, modules
