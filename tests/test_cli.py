"""Exercise the actual README entry point, error channels and bounded loader."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from soc_portfolio.cli import MAX_INPUT_BYTES, load_event, main

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/preview_thehive_alert.py"


@pytest.mark.parametrize("scenario", ["ssh", "privilege"])
def test_documented_script_works_outside_repo(scenario, tmp_path):
    sample = ROOT / f"examples/synthetic_wazuh_{scenario}_alert.json"
    completed = subprocess.run(
        [sys.executable, str(SCRIPT), str(sample)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    assert completed.stderr == ""
    assert json.loads(completed.stdout)["severity"] == 3


@pytest.mark.parametrize(
    "content",
    [
        b"{broken",
        b"\xff",
        b"[]",
        b'{"id":1,"id":2}',
        b'{"x":NaN}',
        b'{"x":Infinity}',
        b"[" * 2000,
        b" " * (MAX_INPUT_BYTES + 1),
    ],
    ids=["syntax", "encoding", "array", "duplicate", "nan", "infinity", "depth", "size"],
)
def test_invalid_input_returns_structured_error_without_raw_data(content, tmp_path, capsys):
    path = tmp_path / "confidential-filename.json"
    path.write_bytes(content)
    assert main([str(path)]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert json.loads(captured.err)["code"] == "invalid_input"
    assert "confidential" not in captured.err
    assert "Traceback" not in captured.err


def test_missing_file_has_io_error(tmp_path, capsys):
    assert main([str(tmp_path / "missing.json")]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert json.loads(captured.err)["code"] == "input_io"


def test_utf8_bom_is_supported(tmp_path):
    path = tmp_path / "bom.json"
    path.write_text('{"message":"caf\u00e9"}', encoding="utf-8-sig")
    assert load_event(path) == {"message": "caf\u00e9"}


def test_nested_duplicate_keys_rejected(tmp_path):
    path = tmp_path / "ambiguous.json"
    path.write_text('{"rule":{"level":1,"level":15}}')
    with pytest.raises(ValueError, match="duplicate"):
        load_event(path)
