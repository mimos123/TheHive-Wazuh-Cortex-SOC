#!/usr/bin/env python3
"""Build a local TheHive-style alert preview from a synthetic Wazuh JSON file.

No HTTP calls are made. Intended for offline demonstration only.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from soc_portfolio.cli import main  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main())
