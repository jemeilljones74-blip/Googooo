"""Tests for the DL1 ordered-event modular runner."""
import unittest

from tools.dl1_modular_runner import run_scenario


class ModularRunnerTests(unittest.TestCase):
    def test_separate_dna_and_motor_coordinates(self):
        result = run_scenario([
            {"type": "move", "mover": "protein_motor", "direction": 1},
            {"type": "shape", "shape": "bent"},
            {"type": "move", "mover": "dna", "direction": -1, "step_size": 2.0},
        ], seed=23)
        state = result["state"]
        self.assertEqual(state["motor_track_position"], 1.0)
        self.assertEqual(state["dna_contour_coordinate"], -2.0)
        self.assertEqual(state["dna_center_of_mass"], 0.0)
        self.assertEqual(state["shape_state"], "bent")

    def test_detached_walker_is_blocked_then_moves_after_attachment(self):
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

    def test_replay_is_deterministic(self):
        events = [{"type": "move", "mover": "dna", "direction": 1}]
        self.assertEqual(run_scenario(events, seed=8), run_scenario(events, seed=8))

    def test_unknown_event_is_rejected(self):
        with self.assertRaises(ValueError):
            run_scenario([{"type": "teleport"}])

    def test_event_log_digest_and_count(self):
        result = run_scenario([{"type": "move", "mover": "dna", "direction": 0}])
        self.assertEqual(result["event_count"], 1)
        self.assertEqual(len(result["event_log_sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
