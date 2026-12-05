"""Verify lab credential generation without starting containers."""

import importlib.util
import json
from pathlib import Path

import bcrypt
import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("tp5_setup", ROOT / "deploy/full-lab/setup_lab.py")
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


def test_setup_generates_matching_unique_credentials_and_refuses_overwrite(tmp_path):
    module.initialize(tmp_path)
    env = dict(line.split("=", 1) for line in (tmp_path / ".env").read_text().splitlines())
    assert env["THEHIVE_API_KEY"] == ""
    values = [value for key, value in env.items() if key != "THEHIVE_API_KEY"]
    assert len(set(values)) == len(values)
    assert all(len(value) >= 32 for value in values)
    users = (tmp_path / "runtime/internal_users.yml").read_text().splitlines()
    hashes = [line.split('"')[1].encode() for line in users if "hash:" in line]
    assert bcrypt.checkpw(env["INDEXER_PASSWORD"].encode(), hashes[0])
    assert bcrypt.checkpw(env["DASHBOARD_PASSWORD"].encode(), hashes[1])
    dashboard = (tmp_path / "runtime/wazuh.yml").read_text()
    assert "password: " + json.dumps(env["API_PASSWORD"]) in dashboard
    before = (tmp_path / ".env").read_bytes()
    with pytest.raises(FileExistsError):
        module.initialize(tmp_path)
    assert (tmp_path / ".env").read_bytes() == before


def test_setup_refuses_partial_existing_runtime_file(tmp_path):
    runtime = tmp_path / "runtime"
    runtime.mkdir()
    (runtime / "wazuh.yml").write_text("existing")
    with pytest.raises(FileExistsError):
        module.initialize(tmp_path)
    assert (runtime / "wazuh.yml").read_text() == "existing"
    assert not (tmp_path / ".env").exists()
