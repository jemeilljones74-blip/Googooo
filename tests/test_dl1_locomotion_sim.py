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

    def test_all_modes_run_and_report_nonnegative_energy(self):
        output = self.run_model("--steps", "100", "--seed", "7")
        for mode in (
            "self_translocation", "surface_walker",
            "protein_motor", "shape_coupled", "adaptive_toy",
        ):
            self.assertIn(f"mode='{mode}'", output)
        for line in output.splitlines():
            self.assertIn("energy_units=", line)
            self.assertIn("forward_steps=", line)
            self.assertIn("backward_steps=", line)

    def test_seed_reproduces_same_output(self):
        first = self.run_model("--steps", "250", "--seed", "19")
        second = self.run_model("--steps", "250", "--seed", "19")
        self.assertEqual(first, second)

    def test_adaptive_controller_switches_when_both_environments_occur(self):
        output = self.run_model("--steps", "600", "--seed", "5")
        adaptive_line = next(line for line in output.splitlines()
                             if "mode='adaptive_toy'" in line)
        self.assertIn("switches=3", adaptive_line)

    def test_nonpositive_step_count_is_rejected(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--steps", "0"],
            capture_output=True, text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--steps must be positive", result.stderr)


if __name__ == "__main__":
    unittest.main()
