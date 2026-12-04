"""Regression coverage for untrusted event shapes and deterministic previews."""

import copy
import json
from pathlib import Path

import pytest

from soc_portfolio.alerts import _milliseconds, build_preview

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def event():
    return json.loads((ROOT / "examples/synthetic_wazuh_ssh_alert.json").read_text())


@pytest.mark.parametrize("value", [True, False, 10.9, 10.0, "10", None, [], {}, -1, 17])
def test_severity_requires_a_json_integer(event, value):
    event["rule"]["level"] = value
    with pytest.raises(ValueError, match="rule.level"):
        build_preview(event)


@pytest.mark.parametrize("value", [None, "", "  ", [], {}, 42, True, "a\nb", "x" * 513])
def test_source_reference_validation(event, value):
    event["id"] = value
    with pytest.raises(ValueError, match="event.id"):
        build_preview(event)


@pytest.mark.parametrize("field", ["agent", "data"])
@pytest.mark.parametrize("value", [None, [], "malformed", False])
def test_supplied_optional_objects_must_be_objects(event, field, value):
    event[field] = value
    with pytest.raises(ValueError, match=field):
        build_preview(event)


@pytest.mark.parametrize("value", [None, True, -1, {}, [], ""])
def test_rule_identifier_validation(event, value):
    event["rule"]["id"] = value
    with pytest.raises(ValueError, match="rule.id"):
        build_preview(event)


@pytest.mark.parametrize("value", [[], None, "text", 1])
def test_top_level_must_be_object(value):
    with pytest.raises(ValueError):
        build_preview(value)


@pytest.mark.parametrize("value", [None, {}, "bad-date", "2026-11-30", "2026-11-30T12:00:00"])
def test_timestamp_validation(event, value):
    event["timestamp"] = value
    with pytest.raises(ValueError):
        build_preview(event)


def test_equivalent_timezones_and_subsecond_precision():
    assert _milliseconds("1970-01-01T01:00:01.123999+01:00") == 1123
    assert _milliseconds("1969-12-31T23:59:59.999Z") == -1


def test_normalized_ipv6_is_deduplicated(event):
    event["data"] = {"srcip": "2001:db8::1", "dstip": "2001:0db8:0:0:0:0:0:1"}
    assert build_preview(event)["observables"] == [
        {"dataType": "ip", "data": "2001:db8::1", "message": "srcip"}
    ]


def test_missing_optional_fields_and_integer_rule_id(event):
    del event["agent"], event["data"], event["rule"]["description"]
    event["rule"]["id"] = 5763
    preview = build_preview(event)
    assert preview["title"] == "Wazuh alert"
    assert preview["observables"] == []
    assert preview["tags"] == ["wazuh-rule:5763", "wazuh-agent:unknown"]


def test_deterministic_nonmutating_output_and_data_minimization(event):
    event["full_log"] = "PRIVATE RAW LOG"
    event["credentials"] = "PRIVATE CREDENTIAL"
    before = copy.deepcopy(event)
    assert build_preview(event) == build_preview(event)
    assert event == before
    assert "PRIVATE" not in json.dumps(build_preview(event))


def test_privilege_preview_retains_target_account():
    event = json.loads((ROOT / "examples/synthetic_wazuh_privilege_alert.json").read_text())
    assert "Target account: svc-backup" in build_preview(event)["description"]


@pytest.mark.parametrize("path", ["agent.name", "rule.description", "data.dstuser"])
def test_display_fields_reject_objects(event, path):
    parent, key = path.split(".")
    event[parent][key] = {"unexpected": "object"}
    with pytest.raises(ValueError):
        build_preview(event)
