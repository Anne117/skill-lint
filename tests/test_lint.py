"""Tests for skilllint."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "skilllint.py"
GOOD = ROOT / "tests/fixtures/good"
BAD = ROOT / "tests/fixtures/bad"


def run(*args, check=True):
    return subprocess.run([sys.executable, str(TOOL), *map(str, args)],
                          capture_output=True, text=True, check=check)


def test_good_skill_passes():
    res = run("check", GOOD)
    assert res.returncode == 0
    assert "OK" in res.stdout


def test_bad_skill_fails():
    res = run("check", BAD, check=False)
    assert res.returncode == 1
    text = res.stdout
    assert "does not match directory" in text
    assert "max 60" in text
    assert "missing platforms" in text
    assert "absolute machine path" in text


def test_json_output():
    res = run("check", BAD, "--json", check=False)
    doc = json.loads(res.stdout)
    assert doc["errors"] >= 3
    assert doc["skills"][0]["name"] == "other-name"


def test_missing_path():
    res = run("check", ROOT / "nope", check=False)
    assert res.returncode == 2
