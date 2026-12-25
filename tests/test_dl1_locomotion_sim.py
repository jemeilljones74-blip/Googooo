"""Smoke tests for the exploratory LUMEN-DL1 simulator."""
import subprocess
import sys
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "dl1_locomotion_sim.py"


class LocomotionSimulatorTests(unittest.TestCase):
    def run_model(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            check=True, capture_output=True, text=True,
        ).stdout

    def test_all_four_modes_and_adaptive_mode_run(self):
        output = self.run_model("--steps", "100", "--seed", "7")
        for mode in (
            "self_translocation", "surface_walker",
            "protein_motor", "shape_coupled", "adaptive_toy",
        ):
            self.assertIn(f"mode='{mode}'", output)

    def test_seed_reproduces_same_output(self):
        first = self.run_model("--steps", "250", "--seed", "19")
        second = self.run_model("--steps", "250", "--seed", "19")
        self.assertEqual(first, second)

    def test_nonpositive_step_count_is_rejected(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--steps", "0"],
            capture_output=True, text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--steps must be positive", result.stderr)


if __name__ == "__main__":
    unittest.main()
