"""Generate ignored TP5 lab credentials and Wazuh configuration once.

Requires bcrypt from requirements-setup.txt. Does not start or modify containers.
"""

import argparse
import json
import os
import secrets
from pathlib import Path

import bcrypt


def _write_new(path: Path, data: str) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(data)


def initialize(directory: Path) -> None:
    """Write new files only; existing credentials or data are never overwritten."""
    env_path = directory / ".env"
    runtime = directory / "runtime"
    indexer_path = runtime / "internal_users.yml"
    dashboard_path = runtime / "wazuh.yml"
    if any(path.exists() for path in (env_path, indexer_path, dashboard_path)):
        raise FileExistsError("Setup files already exist; refusing to overwrite them")
    runtime.mkdir(mode=0o700, parents=True, exist_ok=True)
    values = {
        "THEHIVE_SECRET": "Aa1-" + secrets.token_urlsafe(48),
        "INDEXER_PASSWORD": "Aa1-" + secrets.token_urlsafe(32),
        "DASHBOARD_PASSWORD": "Aa1-" + secrets.token_urlsafe(32),
        "API_PASSWORD": "Aa1-" + secrets.token_urlsafe(32),
        "LAB_ACCOUNT_PASSWORD": "Aa1-" + secrets.token_urlsafe(32),
        "THEHIVE_API_KEY": "",
    }
    hashes = {
        key: bcrypt.hashpw(values[key].encode(), bcrypt.gensalt(rounds=12, prefix=b"2a")).decode()
        for key in ("INDEXER_PASSWORD", "DASHBOARD_PASSWORD")
    }
    indexer = (
        '_meta:\n  type: "internalusers"\n  config_version: 2\n'
        f'admin:\n  hash: "{hashes["INDEXER_PASSWORD"]}"\n'
        '  reserved: true\n  backend_roles: ["admin"]\n'
        f'kibanaserver:\n  hash: "{hashes["DASHBOARD_PASSWORD"]}"\n'
        "  reserved: true\n"
    )
    dashboard = (
        'hosts:\n  - 1513629884013:\n      url: "https://wazuh.manager"\n'
        '      port: 55000\n      username: "wazuh-wui"\n'
        f'      password: {json.dumps(values["API_PASSWORD"])}\n      run_as: true\n'
    )
    env = "".join(f"{key}={value}\n" for key, value in values.items())
    _write_new(indexer_path, indexer)
    _write_new(dashboard_path, dashboard)
    _write_new(env_path, env)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    try:
        initialize(args.directory.resolve())
    except (OSError, ValueError) as error:
        parser.exit(1, f"Setup failed: {error}\n")
    print("Local .env and runtime configuration created. Keep them private.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
