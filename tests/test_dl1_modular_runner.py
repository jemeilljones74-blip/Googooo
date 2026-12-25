"""Tests for the DL1 modular scenario runner."""
import unittest

from tools.dl1_modular_runner import run_scenario


class ModularRunnerTests(unittest.TestCase):
    def test_mixed_scenario_keeps_coordinates_separate(self):
        result = run_scenario([
            {"type": "move", "mover": "protein_motor", "direction": 1},
            {"type": "shape", "shape": "bent"},
            {"type": "move", "mover": "dna", "direction": 1, "step_size": 2.0},
        ], seed=23)
        state = result["state"]
        self.assertEqual(state["motor_track_position"], 1.0)
        self.assertEqual(state["dna_contour_coordinate"], 2.0)
        self.assertEqual(state["dna_center_of_mass"], 0.0)
        self.assertEqual(state["shape_state"], "bent")

    def test_detachment_blocks_walker_until_reattachment(self):
        result = run_scenario([
            {"type": "detach"},
            {"type": "move", "mover": "walker", "direction": 1},
            {"type": "attach"},
            {"type": "move", "mover": "walker", "direction": 1},
        ])
        state = result["state"]
        self.assertEqual(state["motor_track_position"], 1.0)
        self.assertEqual(state["detachment_events"], 1)
        self.assertEqual(state["attachment_events"], 1)
        self.assertIn("blocked_detached", [e["event_type"] for e in result["event_log"]])

    def test_identical_scenario_and_seed_are_reproducible(self):
        events = [
            {"type": "move", "mover": "protein_motor", "direction": 1},
            {"type": "switch", "from": "motor", "to": "shape"},
            {"type": "shape", "shape": "bent"},
        ]
        self.assertEqual(run_scenario(events, seed=9), run_scenario(events, seed=9))

    def test_unknown_event_is_rejected(self):
        with self.assertRaises(ValueError):
            run_scenario([{"type": "teleport"}])

    def test_event_log_and_configuration_are_returned(self):
        result = run_scenario([{"type": "move", "mover": "dna", "direction": -1}])
        self.assertEqual(len(result["configuration_id"]), 16)
        self.assertEqual(len(result["event_log_sha256"]), 64)
        self.assertEqual(result["event_count"], 1)


if __name__ == "__main__":
    unittest.main()
