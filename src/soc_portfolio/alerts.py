"""Offline preview conversion: synthetic Wazuh JSON -> TheHive-like alert JSON.

Does not connect to external systems. This educational adapter is not the
original Wazuh/TheHive integration used during the practical lab.
"""

from datetime import datetime, timezone
import ipaddress
from typing import Any

from soc_portfolio.validation import object_field, rule_identifier, rule_level, text_field


def _severity(wazuh_level: int) -> int:
    """Demo mapping: TheHive-like 1=low, 2=medium, 3=high, 4=critical.

    This is a portfolio policy, not the original lab's configuration.
    """
    if wazuh_level >= 15:
        return 4
    if wazuh_level >= 10:
        return 3
    if wazuh_level >= 6:
        return 2
    return 1


def _safe_ip(value: Any) -> str | None:
    if not isinstance(value, str) or "%" in value:
        return None
    try:
        return str(ipaddress.ip_address(value))
    except ValueError:
        return None


def _milliseconds(timestamp: Any) -> int:
    if not isinstance(timestamp, str):
        raise ValueError("timestamp must be an ISO-8601 string")
    try:
        dt = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except ValueError as ex:
        raise ValueError("invalid ISO-8601 timestamp") from ex
    if dt.tzinfo is None:
        raise ValueError("timestamp must specify timezone")
    try:
        delta = dt.astimezone(timezone.utc) - datetime(1970, 1, 1, tzinfo=timezone.utc)
    except (OverflowError, ValueError) as ex:
        raise ValueError("timestamp is outside the supported range") from ex
    return (delta.days * 86400 + delta.seconds) * 1000 + delta.microseconds // 1000


def build_preview(event: Any) -> dict[str, Any]:
    """Return a TheHive-style offline alert payload from a Wazuh-like event."""
    if not isinstance(event, dict):
        raise ValueError("event must be a JSON object")
    rule = event.get("rule")
    if not isinstance(rule, dict):
        raise ValueError("missing rule object")
    level = rule_level(rule)
    source_ref = text_field(event.get("id"), "event.id")
    rule_id = rule_identifier(rule.get("id"))
    date = _milliseconds(event.get("timestamp"))
    agent = object_field(event, "agent")
    event_data = object_field(event, "data")
    observables: list[dict[str, str]] = []
    seen: set[str] = set()
    for field in ("srcip", "dstip"):
        ip = _safe_ip(event_data.get(field))
        if ip and ip not in seen:
            observables.append({"dataType": "ip", "data": ip, "message": field})
            seen.add(ip)
    title = text_field(rule.get("description"), "rule.description", default="Wazuh alert")
    hostname = text_field(agent.get("name"), "agent.name", default="unknown")
    account = text_field(event_data["dstuser"], "data.dstuser") if "dstuser" in event_data else None
    description = f"Offline preview for Wazuh rule {rule_id} on {hostname}."
    if account:
        description += f" Target account: {account}."
    description += " Demonstration only; input authenticity is not verified."
    return {
        "type": "wazuh",
        "source": "wazuh-portfolio-preview",
        "sourceRef": source_ref,
        "title": title,
        "description": description,
        "severity": _severity(level),
        "date": date,
        "tags": [f"wazuh-rule:{rule_id}", f"wazuh-agent:{hostname}"],
        "observables": observables,
    }
