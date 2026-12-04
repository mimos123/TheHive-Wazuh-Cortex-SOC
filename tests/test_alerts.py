"""Tests for the offline alert adapter. No Docker or network required."""

import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from soc_portfolio.alerts import build_preview, _severity, _milliseconds, _safe_ip


class TestAlertPreview(unittest.TestCase):
    def setUp(self):
        self.ssh = json.loads((ROOT / "examples" / "synthetic_wazuh_ssh_alert.json").read_text())
        self.priv = json.loads(
            (ROOT / "examples" / "synthetic_wazuh_privilege_alert.json").read_text()
        )

    def test_ssh_is_high(self):
        self.assertEqual(build_preview(self.ssh)["severity"], 3)

    def test_alert_source_ref(self):
        self.assertEqual(build_preview(self.ssh)["sourceRef"], "synthetic-ssh-0001")

    def test_two_ip_observables(self):
        self.assertEqual(len(build_preview(self.ssh)["observables"]), 2)

    def test_privileged_account_no_ip(self):
        self.assertEqual(build_preview(self.priv)["observables"], [])

    def test_deduplicate_identical_ips(self):
        self.ssh["data"]["dstip"] = self.ssh["data"]["srcip"]
        self.assertEqual(len(build_preview(self.ssh)["observables"]), 1)

    def test_invalid_ip_skipped(self):
        self.ssh["data"]["srcip"] = "not-an-ip"
        self.assertEqual(len(build_preview(self.ssh)["observables"]), 1)

    def test_missing_rule_rejected(self):
        self.ssh.pop("rule")
        with self.assertRaises(ValueError):
            build_preview(self.ssh)

    def test_no_timezone_rejected(self):
        self.ssh["timestamp"] = "2026-11-30T21:47:48"
        with self.assertRaises(ValueError):
            build_preview(self.ssh)

    def test_missing_event_id_rejected(self):
        self.ssh.pop("id")
        with self.assertRaises(ValueError):
            build_preview(self.ssh)

    def test_bad_severity_rejected(self):
        self.ssh["rule"]["level"] = 99
        with self.assertRaises(ValueError):
            build_preview(self.ssh)

    def test_level_policy(self):
        self.assertEqual(
            [_severity(n) for n in (0, 5, 6, 9, 10, 14, 15, 16)], [1, 1, 2, 2, 3, 3, 4, 4]
        )

    def test_time_epoch_milliseconds(self):
        self.assertEqual(_milliseconds("1970-01-01T00:00:01Z"), 1000)

    def test_ip_parser(self):
        self.assertEqual(_safe_ip("192.0.2.1"), "192.0.2.1")
        self.assertIsNone(_safe_ip("example.invalid"))


if __name__ == "__main__":
    unittest.main()
