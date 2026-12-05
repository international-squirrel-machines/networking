"""Exercise the offline networking benchmark checkers through their CLIs."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from unittest.mock import patch

from routers import address_plan


NETWORKING = Path(__file__).resolve().parent


def segment(name, gateway="192.0.2.1"):
    return {"domain": "office", "name": name, "prefix": "192.0.2.0/24", "gateway": gateway}


class AddressPlanTests(unittest.TestCase):
    def test_conflict_limit_distinguishes_exact_count_from_truncation(self):
        entries = [segment(name) for name in ("one", "two", "three", "four")]
        with patch.object(address_plan, "MAX_CONFLICTS", 3):
            exact = address_plan.validate({"segments": entries[:3]})
            capped = address_plan.validate({"segments": entries})
            with self.assertRaisesRegex(ValueError, "outside"):
                address_plan.validate({"segments": entries + [segment("last", gateway="203.0.113.1")]})
        self.assertNotIn("conflicts_truncated", exact)
        self.assertEqual(capped["conflicts"], exact["conflicts"])
        self.assertTrue(capped["conflicts_truncated"])
        self.assertFalse(capped["valid"])

    def test_segment_limit(self):
        with patch.object(address_plan, "MAX_SEGMENTS", 1):
            self.assertTrue(address_plan.validate({"segments": [segment("one")]})["valid"])
            with self.assertRaisesRegex(ValueError, "segment records"):
                address_plan.validate({"segments": [segment("one"), segment("two")]})


class BenchmarkCheckerTests(unittest.TestCase):
    def run_checker(self, device, fixture, expected_code):
        result = subprocess.run(
            [sys.executable, str(NETWORKING / device / "check_results.py"), str(fixture)],
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, expected_code, result.stdout + result.stderr)
        if expected_code == 2:
            return result.stderr
        report = json.loads(result.stdout)
        self.assertIs(report["synthetic"], True)
        self.assertIs(report["targets_met"], expected_code == 0)
        return report

    def test_router_passes(self):
        self.run_checker("routers", NETWORKING / "routers" / "synthetic-pass.json", 0)

    def test_router_misses_targets(self):
        report = self.run_checker("routers", NETWORKING / "routers" / "synthetic-fail.json", 1)
        self.assertIs(report["throughput"]["ipsec_imix"]["target_pass"], False)
        self.assertIs(report["candidate_interop_pass"], False)

    def test_switch_passes(self):
        self.run_checker("switches", NETWORKING / "switches" / "example-results.json", 0)

    def test_switch_frame_loss_misses_targets(self):
        fixture = NETWORKING / "switches" / "example-results.json"
        results = json.loads(fixture.read_text(encoding="utf-8"))
        results["candidate"]["loss_frames"][0] = 1
        with tempfile.TemporaryDirectory() as directory:
            modified = Path(directory) / "switch-loss.json"
            modified.write_text(json.dumps(results), encoding="utf-8")
            report = self.run_checker("switches", modified, 1)
        self.assertIs(report["throughput_pass"], False)

    def test_mismatched_profiles_are_invalid(self):
        for device, fixture in (
            ("routers", "synthetic-pass.json"),
            ("switches", "example-results.json"),
        ):
            with self.subTest(device=device), tempfile.TemporaryDirectory() as directory:
                source = NETWORKING / device / fixture
                results = json.loads(source.read_text(encoding="utf-8"))
                results["candidate"]["profile"] += "-mismatch"
                modified = Path(directory) / "invalid-profile.json"
                modified.write_text(json.dumps(results), encoding="utf-8")
                error = self.run_checker(device, modified, 2)
                self.assertIn("same test profile", error)


if __name__ == "__main__":
    unittest.main(verbosity=2)
