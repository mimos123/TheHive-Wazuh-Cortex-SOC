"""Validate the deliberately small input contract used by the offline preview."""

from typing import Any


def text_field(value: Any, field: str, *, default: str | None = None) -> str:
    """Accept bounded, single-line strings without silently coercing objects."""
    if value is None and default is not None:
        return default
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    if len(value) > 512 or any(ord(char) < 32 or ord(char) == 127 for char in value):
        raise ValueError(f"{field} must be at most 512 characters without control characters")
    return value.strip()


def object_field(event: dict[str, Any], field: str) -> dict[str, Any]:
    """Missing optional objects are allowed; malformed supplied objects are not."""
    value = event.get(field, {})
    if not isinstance(value, dict):
        raise ValueError(f"{field} must be an object")
    return value


def rule_level(rule: dict[str, Any]) -> int:
    value = rule.get("level")
    # bool is a subclass of int; coercing floats also silently loses information.
    if type(value) is not int or not 0 <= value <= 16:
        raise ValueError("rule.level must be a JSON integer between 0 and 16")
    return value


def rule_identifier(value: Any) -> str:
    if type(value) is int and value >= 0:
        return str(value)
    return text_field(value, "rule.id")
