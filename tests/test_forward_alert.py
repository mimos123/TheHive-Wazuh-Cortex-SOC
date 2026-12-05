"""Security and request-construction tests; no live TheHive is contacted."""

import importlib.util
import json
from pathlib import Path
from unittest.mock import MagicMock

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "forward_alert", ROOT / "deploy/wazuh/forward_alert.py"
)
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)
EVENT = ROOT / "examples/synthetic_wazuh_ssh_alert.json"


@pytest.mark.parametrize(
    "url",
    [
        "http://hive",
        "https://user:pass@hive",
        "https://hive?token=abc",
        "https://hive/#frag",
        "https://",
    ],
)
def test_insecure_or_ambiguous_destinations_are_rejected(url):
    with pytest.raises(ValueError):
        module.validate_url(url)


def test_forward_sends_expected_request_without_raw_log(tmp_path, monkeypatch):
    token = tmp_path / "token"
    token.write_text("synthetic-token\n")
    opener = MagicMock()
    opener.open.return_value.__enter__.return_value.status = 201
    monkeypatch.setattr(module, "build_opener", lambda *args: opener)
    assert module.forward(EVENT, "https://hive.example", token, None) == 201
    request = opener.open.call_args.args[0]
    assert request.full_url == "https://hive.example/api/v1/alert"
    assert request.method == "POST"
    assert request.get_header("Authorization") == "Bearer synthetic-token"
    payload = json.loads(request.data)
    assert payload["sourceRef"] == "synthetic-ssh-0001"
    assert "full_log" not in payload
    assert opener.open.call_args.kwargs["timeout"] == 15


@pytest.mark.parametrize("value", ["", "two words", "contains\nline", "x" * 4097])
def test_malformed_token_never_reaches_network(tmp_path, monkeypatch, value):
    token = tmp_path / "token"
    token.write_text(value)
    monkeypatch.setattr(module, "build_opener", lambda *args: pytest.fail("network attempted"))
    with pytest.raises(ValueError):
        module.forward(EVENT, "https://hive.example", token, None)


def test_redirect_is_rejected():
    with pytest.raises(module.HTTPError):
        module.RejectRedirects().redirect_request(
            module.Request("https://hive.example"), None, 302, "", {}, "https://other.example"
        )


def test_unexpected_success_status_is_rejected(tmp_path, monkeypatch):
    token = tmp_path / "token"
    token.write_text("synthetic-token")
    opener = MagicMock()
    opener.open.return_value.__enter__.return_value.status = 204
    monkeypatch.setattr(module, "build_opener", lambda *args: opener)
    with pytest.raises(ValueError):
        module.forward(EVENT, "https://hive.example", token, None)
