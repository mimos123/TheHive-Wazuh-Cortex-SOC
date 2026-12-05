"""Experimental TheHive forwarding client; requires explicit invocation.

This standalone client is not yet registered with Wazuh and its payload has not
been validated against a live TheHive API. It performs no response actions.
"""

import argparse
import json
import ssl
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPSHandler, HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from soc_portfolio.alerts import build_preview  # noqa: E402
from soc_portfolio.cli import load_event  # noqa: E402


class RejectRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise HTTPError(req.full_url, code, "Redirect rejected", headers, fp)


def validate_url(url: str) -> str:
    parsed = urlsplit(url)
    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError("TheHive URL must be HTTPS without credentials, query or fragment")
    return url.rstrip("/") + "/api/v1/alert"


def forward(event_path: Path, base_url: str, token_path: Path, ca_file: Path | None) -> int:
    """Send one locally validated preview; return HTTP status or raise on failure."""
    url = validate_url(base_url)
    with token_path.open("rb") as handle:
        token_bytes = handle.read(4097)
    if len(token_bytes) > 4096:
        raise ValueError("token file is too large")
    token = token_bytes.decode("ascii").strip()
    if not token or not token.isprintable() or any(c.isspace() for c in token):
        raise ValueError("token must be a single nonempty printable string")
    payload = build_preview(load_event(event_path))
    context = ssl.create_default_context(cafile=str(ca_file) if ca_file else None)
    request = Request(
        url,
        data=json.dumps(payload, ensure_ascii=True).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + token},
        method="POST",
    )
    opener = build_opener(HTTPSHandler(context=context), RejectRedirects())
    with opener.open(request, timeout=15) as response:
        status = response.status
    if status not in (200, 201):
        raise ValueError("TheHive did not accept the alert")
    return status


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("event", type=Path)
    parser.add_argument("--url", required=True, help="TheHive HTTPS base URL")
    parser.add_argument("--token-file", required=True, type=Path)
    parser.add_argument("--ca-file", type=Path, help="trusted private CA, if needed")
    args = parser.parse_args()
    try:
        status = forward(args.event, args.url, args.token_file, args.ca_file)
    except (OSError, ValueError, URLError, RecursionError, OverflowError):
        print("Alert forwarding failed; inspect configuration and service health.", file=sys.stderr)
        return 1
    print(f"Alert accepted by TheHive (HTTP {status}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
