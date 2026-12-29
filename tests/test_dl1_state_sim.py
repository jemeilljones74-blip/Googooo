"""Tests for DL1.20 abstract state-transition simulation."""
import unittest

from tools.dl1_state_sim import SimulationConfig, simulate, validate_config


class StateSimulationTests(unittest.TestCase):
    def test_fixed_seed_is_reproducible(self):
        config = SimulationConfig(ticks=40, seed=17)
        self.assertEqual(simulate(config), simulate(config))

    def test_trace_and_event_counts_are_consistent(self):
        result = simulate(SimulationConfig(ticks=25, seed=4))
        summary = result["summary"]
        self.assertEqual(len(result["trace"]), 25)
        self.assertEqual(summary["step_events"], summary["final_position_steps"])
        self.assertEqual(summary["adaptation_policy_ticks"], 0)

    def test_adaptation_policy_is_condition_gated(self):
        config = SimulationConfig(ticks=4, adaptation_threshold=0.5)
        result = simulate(config, [0.0, 0.5, 0.9, 0.2])
        self.assertEqual(result["summary"]["adaptation_policy_ticks"], 2)
        self.assertEqual([x["adapted_policy"] for x in result["trace"]],
                         [False, True, True, False])

    def test_detachment_and_attachment_can_be_disabled(self):
        config = SimulationConfig(ticks=8, seed=2,
            initial_attachment_probability=1.0, detach_probability=0.0,
            attach_probability=0.0, step_probability=0.0)
        result = simulate(config)
        self.assertTrue(result["summary"]["attached_at_end"])
        self.assertEqual(result["summary"]["detach_events"], 0)
        self.assertEqual(result["summary"]["attach_events"], 0)

    def test_rejects_invalid_probability_and_condition_length(self):
        with self.assertRaises(ValueError):
            validate_config(SimulationConfig(step_probability=1.2))
        with self.assertRaises(ValueError):
            simulate(SimulationConfig(ticks=3), [0.0, 1.0])

    def test_rejects_non_probability_condition(self):
        with self.assertRaises(ValueError):
            simulate(SimulationConfig(ticks=2), [0.0, -0.1])


if __name__ == "__main__":
    unittest.main()
