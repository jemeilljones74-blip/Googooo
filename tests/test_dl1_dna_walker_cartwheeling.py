"""Tests for DL1.39 reduced cartwheeling-walker CTMC."""
import unittest

from tools.dl1_dna_walker_cartwheeling import (
    RATE_NAMES, build_state_network, simulate_cartwheeling_reduced,
)

RATES = {name: 1.0 for name in RATE_NAMES}


class CartwheelingReducedTests(unittest.TestCase):
    def run_model(self, **overrides):
        args = {
            "duration_s": 2.0, "rate_constants_s": RATES,
            "branch_length": 4, "frame_interval_s": 0.1, "seed": 23,
        }
        args.update(overrides)
        return simulate_cartwheeling_reduced(**args)

    def test_state_count_matches_reduced_formula(self):
        for b in (1, 4, 13, 20):
            network = build_state_network(b)
            self.assertEqual(len(network), 2 * (b + 1) + 3)

    def test_network_contains_reversible_branch_ladders(self):
        network = build_state_network(3)
        self.assertIn(("migrate_forward_1", "B1_1"), network["B1_0"])
        self.assertIn(("migrate_reverse_1", "B1_0"), network["B1_1"])
        self.assertIn(("complete_1", "S2"), network["B1_3"])
        self.assertIn(("reverse_complete_1", "B1_3"), network["S2"])

    def test_seeded_replay_is_reproducible(self):
        self.assertEqual(self.run_model(), self.run_model())

    def test_observation_frames_are_regular_and_categorical(self):
        result = self.run_model(duration_s=0.5, frame_interval_s=0.1)
        self.assertEqual([x["time_s"] for x in result["frames"]],
                         [0.0, 0.1, 0.2, 0.3, 0.4, 0.5])
        allowed = {
            "FOOTHOLD_S1", "FOOTHOLD_S2", "FOOTHOLD_S1_PRIME",
            "HYBRID_S1_2", "HYBRID_S2_1PRIME",
        }
        self.assertTrue(all(x["fret_category"] in allowed for x in result["frames"]))

    def test_two_hybrid_ladders_have_distinct_observation_categories(self):
        first = self.run_model(duration_s=0.0, initial_state="B1_2")
        second = self.run_model(duration_s=0.0, initial_state="B2_2")
        self.assertEqual(first["frames"][0]["fret_category"], "HYBRID_S1_2")
        self.assertEqual(second["frames"][0]["fret_category"], "HYBRID_S2_1PRIME")

    def test_terminal_states_have_distinct_symbolic_labels(self):
        expected = {
            "S1": "FOOTHOLD_S1",
            "S2": "FOOTHOLD_S2",
            "S1_prime": "FOOTHOLD_S1_PRIME",
        }
        for state, category in expected.items():
            result = self.run_model(duration_s=0.0, initial_state=state)
            self.assertEqual(result["frames"][0]["fret_category"], category)

    def test_completed_step_counts_crossing_between_hybrid_ladders(self):
        rates = {name: 0.0 for name in RATE_NAMES}
        rates["complete_1"] = 1_000_000.0
        rates["initiate_2"] = 1_000_000.0
        result = self.run_model(
            duration_s=1.0, initial_state="B1_4", rate_constants_s=rates,
        )
        self.assertEqual(result["completed_step_count"], 1)
        self.assertEqual(result["step_events"][0]["from_hybrid"], "S1+2")
        self.assertEqual(result["step_events"][0]["to_hybrid"], "S2+1_prime")
        self.assertEqual(result["step_events"][0]["via_state"], "S2")

    def test_return_to_same_hybrid_does_not_count_as_step(self):
        rates = {name: 0.0 for name in RATE_NAMES}
        # Keep this reversible two-state loop at ordinary illustrative rates.
        # Extreme rates create an enormous event count without adding coverage
        # for the completed-step invariant.
        rates["complete_1"] = 1.0
        rates["reverse_complete_1"] = 1.0
        result = self.run_model(
            duration_s=1.0, initial_state="B1_4", rate_constants_s=rates,
        )
        self.assertEqual(result["completed_step_count"], 0)

    def test_zero_rates_hold_state_without_fabricated_events(self):
        rates = {name: 0.0 for name in RATE_NAMES}
        result = self.run_model(duration_s=1.0, rate_constants_s=rates)
        self.assertEqual(result["event_count"], 0)
        self.assertEqual(result["final_state"], "S1")

    def test_branch_length_and_initial_state_validation(self):
        with self.assertRaises(ValueError):
            build_state_network(0)
        with self.assertRaises(ValueError):
            self.run_model(initial_state="not_a_state")

    def test_rate_validation(self):
        for bad in (-1.0, float("nan"), float("inf"), True):
            rates = dict(RATES)
            rates["initiate_1"] = bad
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.run_model(rate_constants_s=rates)

    def test_invalid_frame_and_duration_rejected(self):
        with self.assertRaises(ValueError):
            self.run_model(frame_interval_s=0)
        with self.assertRaises(ValueError):
            self.run_model(duration_s=-1)

    def test_event_log_transitions_follow_network(self):
        network = build_state_network(4)
        result = self.run_model()
        for event in result["events"]:
            self.assertIn((event["reaction"], event["state_after"]),
                          network[event["state_before"]])
            self.assertGreater(event["reaction_rate_s"], 0)
            self.assertGreaterEqual(event["total_hazard_s"], event["reaction_rate_s"])


if __name__ == "__main__":
    unittest.main()
