"""Local JSON input and CLI orchestration. No network or response operations."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from soc_portfolio.alerts import build_preview

MAX_INPUT_BYTES = 1024 * 1024


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise ValueError("non-finite JSON number")


def load_event(path: Path) -> Any:
    """Read one UTF-8 JSON document with bounded memory and unambiguous keys."""
    with path.open("rb") as handle:
        content = handle.read(MAX_INPUT_BYTES + 1)
    if len(content) > MAX_INPUT_BYTES:
        raise ValueError("input exceeds the 1 MiB limit")
    return json.loads(
        content.decode("utf-8-sig"),
        object_pairs_hook=_unique_object,
        parse_constant=_reject_constant,
    )


def _error(code: str, message: str) -> int:
    # Fixed diagnostics avoid leaking input contents, filenames or raw logs.
    print(json.dumps({"level": "error", "code": code, "message": message}), file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("event_json", type=Path, help="one synthetic Wazuh JSON event")
    args = parser.parse_args(argv)
    try:
        preview = build_preview(load_event(args.event_json))
    except OSError:
        return _error("input_io", "Could not read the input file.")
    except (ValueError, RecursionError, OverflowError):
        return _error(
            "invalid_input",
            "Expected a valid UTF-8 Wazuh event of at most 1 MiB; see the input contract.",
        )
    try:
        print(json.dumps(preview, indent=2, sort_keys=True, ensure_ascii=True))
    except OSError:
        return _error("output_io", "Could not write the preview.")
    return 0
