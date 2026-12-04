"""Check shipped examples and documentation, without claiming live rule validation."""

import ipaddress
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_example_addresses_use_documentation_ranges():
    network = ipaddress.ip_network("192.0.2.0/24")
    for path in (ROOT / "examples").glob("*.json"):
        event = json.loads(path.read_text())
        assert event["id"].startswith("synthetic-")
        for key in ("srcip", "dstip"):
            if key in event.get("data", {}):
                assert ipaddress.ip_address(event["data"][key]) in network


def test_rule_excerpt_is_well_formed_xml_only():
    root = ET.parse(ROOT / "examples/wazuh_local_rule_100100.xml.example").getroot()
    assert root.tag == "group"
    assert root.find("rule").get("id") == "100100"


def test_local_markdown_links_exist():
    for path in [ROOT / "README.md", *(ROOT / "docs").glob("*.md")]:
        for target in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            if "://" not in target and not target.startswith("#"):
                assert (path.parent / target.split("#")[0]).exists(), (path.name, target)
