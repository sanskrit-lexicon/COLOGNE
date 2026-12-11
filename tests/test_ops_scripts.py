"""Regression and hardening tests for operational shell scripts (#486)."""

import os
import shutil
import stat
import subprocess
import sys
import zipfile
from pathlib import Path

from conftest import FIXTURES, ROOT

HARDENED_SCRIPTS = [
    "enhancements/code/dictionary_init.sh",
    "iast/install_local.sh",
    "localinstall/mac/download1.sh",
    "localinstall/mac/download2.sh",
    "localinstall/mac/download2_all.sh",
    "localinstall/mac1/download2.sh",
    "localinstall/mac1/download2_all.sh",
    "eascii/redo_one.sh",
    "eascii/redo_all.sh",
    "eascii/catall.sh",
    "xmltag/redo_one.sh",
    "xmltag/redo_all.sh",
    "xmltag/catall.sh",
    "stardict/redo.sh",
]


def _run_sh(script_rel, *args, cwd=None, env=None):
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    return subprocess.run(
        ["sh", str(ROOT / script_rel), *args],
        cwd=cwd or ROOT,
        env=merged_env,
        capture_output=True,
        text=True,
    )


def test_hardened_scripts_pass_sh_syntax():
    for rel in HARDENED_SCRIPTS:
        res = subprocess.run(["sh", "-n", str(ROOT / rel)], capture_output=True, text=True)
        assert res.returncode == 0, f"{rel} failed sh -n: {res.stderr}"


def test_hardened_scripts_pass_shellcheck_when_installed():
    shellcheck = shutil.which("shellcheck")
    if shellcheck is None:
        return
    res = subprocess.run(
        [shellcheck, *(str(ROOT / rel) for rel in HARDENED_SCRIPTS)],
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, res.stdout + res.stderr


def test_hardened_scripts_use_https_urls_only():
    """Anti-regrowth: no tracked shell script may carry a plaintext http:// URL."""
    offenders = []
    for rel in HARDENED_SCRIPTS:
        for i, line in enumerate((ROOT / rel).read_text(encoding="utf-8").splitlines(), 1):
            if "http://" in line:
                offenders.append(f"{rel}:{i}: {line.strip()}")
    assert offenders == [], "plaintext http:// found:\n" + "\n".join(offenders)


def test_download_and_redo_scripts_reject_missing_and_traversal_args(tmp_path):
    scripts = [
        "enhancements/code/dictionary_init.sh",
        "localinstall/mac/download1.sh",
        "localinstall/mac/download2.sh",
        "localinstall/mac1/download2.sh",
        "eascii/redo_one.sh",
        "xmltag/redo_one.sh",
    ]
    for rel in scripts:
        missing = _run_sh(rel, cwd=tmp_path)
        assert missing.returncode != 0, f"{rel} should fail without args"
        bad = _run_sh(rel, "../evil", cwd=tmp_path)
        assert bad.returncode != 0, f"{rel} should reject path traversal"


def test_redo_one_honors_csl_orig_and_fails_on_missing_input(tmp_path):
    csl_orig = tmp_path / "csl-orig"
    dict_dir = csl_orig / "v02" / "mw"
    dict_dir.mkdir(parents=True)
    shutil.copyfile(FIXTURES / "mini_dict.txt", dict_dir / "mw.txt")

    ea_out = tmp_path / "ea_out"
    xml_out = tmp_path / "xml_out"
    env = {"CSL_ORIG": str(csl_orig), "PYTHON": sys.executable}

    ea_res = _run_sh("eascii/redo_one.sh", "mw", cwd=tmp_path, env={**env, "OUT_DIR": str(ea_out)})
    assert ea_res.returncode == 0, ea_res.stderr
    assert (ea_out / "ea_mw.txt").is_file()

    xml_res = _run_sh("xmltag/redo_one.sh", "mw", cwd=tmp_path, env={**env, "OUT_DIR": str(xml_out)})
    assert xml_res.returncode == 0, xml_res.stderr
    assert (xml_out / "xmltag_mw.txt").is_file()

    missing_res = _run_sh("xmltag/redo_one.sh", "no_such_dict", cwd=tmp_path, env={**env, "OUT_DIR": str(xml_out)})
    assert missing_res.returncode != 0
    assert "input file not found" in missing_res.stderr


def test_catall_fails_fast_when_report_missing(tmp_path):
    for rel in ("eascii/catall.sh", "xmltag/catall.sh"):
        res = _run_sh(rel, cwd=tmp_path, env={"OUT_DIR": str(tmp_path / "empty")})
        assert res.returncode != 0
        assert "missing report file" in res.stderr


def test_install_local_honors_cologne_root_and_checks_targets(tmp_path):
    bad = _run_sh("iast/install_local.sh", cwd=tmp_path, env={"COLOGNE_ROOT": str(tmp_path / "absent")})
    assert bad.returncode != 0
    assert "does not exist" in bad.stderr

    apidev = tmp_path / "csl-apidev" / "utilities" / "transcoder"
    web = tmp_path / "csl-websanlexicon" / "v02" / "makotemplates" / "web" / "utilities" / "transcoder"
    apidev.mkdir(parents=True)
    web.mkdir(parents=True)

    ok = _run_sh("iast/install_local.sh", cwd=tmp_path, env={"COLOGNE_ROOT": str(tmp_path)})
    assert ok.returncode == 0, ok.stderr
    assert (apidev / "slp1_roman.xml").is_file()
    assert (apidev / "roman_slp1.xml").is_file()
    assert (web / "slp1_roman.xml").is_file()
    assert (web / "roman_slp1.xml").is_file()


def _install_stub_curl(bin_dir, log_file, payload_zip=None, fail=False):
    curl_path = bin_dir / "curl"
    if fail:
        script = "#!/bin/sh\necho \"$*\" >> \"$STUB_CURL_LOG\"\nexit 22\n"
    else:
        script = (
            "#!/bin/sh\n"
            "echo \"$*\" >> \"$STUB_CURL_LOG\"\n"
            "out=''\n"
            "while [ $# -gt 0 ]; do\n"
            "  if [ \"$1\" = '-o' ]; then out=$2; shift 2; continue; fi\n"
            "  shift\n"
            "done\n"
            f"cp \"{payload_zip}\" \"$out\"\n"
        )
    curl_path.write_text(script, encoding="utf-8")
    curl_path.chmod(curl_path.stat().st_mode | stat.S_IXUSR)


def test_dictionary_init_uses_https_failfast_and_verifies_zip(tmp_path):
    if shutil.which("unzip") is None:
        return
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    good_zip = tmp_path / "good.zip"
    with zipfile.ZipFile(good_zip, "w") as zf:
        zf.writestr("marker.txt", "ok\n")

    log_file = tmp_path / "curl.log"
    _install_stub_curl(bin_dir, log_file, payload_zip=good_zip)
    work = tmp_path / "work"
    work.mkdir()
    env = {"PATH": f"{bin_dir}:{os.environ['PATH']}", "STUB_CURL_LOG": str(log_file)}

    ok = _run_sh("enhancements/code/dictionary_init.sh", "MW", cwd=work, env=env)
    assert ok.returncode == 0, ok.stderr
    assert (work / "mw" / "marker.txt").read_text(encoding="utf-8") == "ok\n"

    calls = log_file.read_text(encoding="utf-8").splitlines()
    assert len(calls) == 3
    assert all("-fSL" in line and "https://s3.amazonaws.com/sanskrit-lexicon/blobs/" in line for line in calls)

    # Corrupt payload must fail before unpacking
    corrupt = tmp_path / "bad.zip"
    corrupt.write_text("not a zip", encoding="utf-8")
    _install_stub_curl(bin_dir, log_file, payload_zip=corrupt)
    work2 = tmp_path / "work2"
    work2.mkdir()
    bad = _run_sh("enhancements/code/dictionary_init.sh", "mw", cwd=work2, env=env)
    assert bad.returncode != 0


def test_download2_handles_existing_dir_and_lrv_year(tmp_path):
    if shutil.which("unzip") is None:
        return
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    good_zip = tmp_path / "good.zip"
    with zipfile.ZipFile(good_zip, "w") as zf:
        zf.writestr("web/index.html", "ok\n")

    log_file = tmp_path / "curl.log"
    _install_stub_curl(bin_dir, log_file, payload_zip=good_zip)
    work = tmp_path / "work"
    (work / "lrv").mkdir(parents=True)  # pre-existing dir used to break on mkdir
    env = {"PATH": f"{bin_dir}:{os.environ['PATH']}", "STUB_CURL_LOG": str(log_file)}

    res = _run_sh("localinstall/mac/download2.sh", "lrv", cwd=work, env=env)
    assert res.returncode == 0, res.stderr
    assert (work / "lrv" / "web" / "index.html").is_file()
    log_text = log_file.read_text(encoding="utf-8")
    assert "LRVScan/2022/downloads/lrvweb1.zip" in log_text
    assert "-fSL" in log_text
