"""Slice 5: one canonical transcoder, module-relative tables, loud failure."""

import pytest

from conftest import ROOT, load_script


@pytest.fixture
def transcoder():
    return load_script("iast/transcoder.py", "transcoder_canonical")


def test_default_table_dir_is_beside_the_module(transcoder):
    assert transcoder.transcoder_get_dir() == str(ROOT / "iast")


def test_transcodes_from_repo_root_without_a_cd(transcoder):
    assert transcoder.transcoder_processString("rAma", "slp1", "roman") == "rāma"
    assert transcoder.transcoder_processString("rāma", "roman", "slp1") == "rAma"


def test_process_elements_uses_the_same_tables(transcoder):
    assert transcoder.transcoder_processElements(
        "The word <SA>rAma</SA> refers to a person", "slp1", "roman", "SA"
    ) == "The word rāma refers to a person"


def test_missing_table_raises_instead_of_silent_passthrough(transcoder, tmp_path):
    transcoder.transcoder_set_dir(str(tmp_path))
    with pytest.raises(IOError, match="slp1_roman.xml not found"):
        transcoder.transcoder_processString("rAma", "slp1", "roman")


def test_stardict_shim_delegates_to_the_canonical_module():
    shim = load_script("stardict/transcoder.py", "transcoder_shim")
    assert shim.transcoder_get_dir() == str(ROOT / "iast")
    assert shim.transcoder_processString("rAma", "slp1", "roman") == "rāma"
