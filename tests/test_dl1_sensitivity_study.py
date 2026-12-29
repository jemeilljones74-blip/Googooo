"""Tests for the LUMEN-DL1 Monte Carlo comparison utility."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "dl1_sensitivity_study.py"


class SensitivityStudyTests(unittest.TestCase):
    def run_study(self, *args):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            check=True, capture_output=True, text=True,
        )
        return json.loads(result.stdout)

    def test_all_modes_and_metrics_are_reported(self):
        report = self.run_study("--replicates", "3", "--steps", "20", "--seed", "9")
        self.assertEqual(report["replicates"], 3)
        self.assertEqual(set(report["results"]), {
            "self_translocation", "surface_walker", "protein_motor",
            "shape_coupled", "adaptive_toy",
        })
        for metrics in report["results"].values():
            self.assertIn("directionality", metrics)
            self.assertIn("energy_units", metrics)
            self.assertIn("mean", metrics["displacement"])
            self.assertIn("stdev", metrics["displacement"])

    def test_fixed_seed_is_reproducible(self):
        args = ("--replicates", "4", "--steps", "30", "--seed", "21")
        self.assertEqual(self.run_study(*args), self.run_study(*args))

    def test_invalid_replicate_count_is_rejected(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--replicates", "0"],
            capture_output=True, text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("replicates must be positive", result.stderr)


if __name__ == "__main__":
    unittest.main()
