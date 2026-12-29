"""DL1.35 DNA-walker reaction engine tests."""
import unittest

from tools.dl1_dna_walker_reactions import (
    REACTIONS,
    simulate_dna_walker,
    transition_probability,
)


RATES = {
    "initial_attachment": 100.0,
    "foothold_recognition": 100.0,
    "strand_displacement": 100.0,
    "release": 100.0,
    "reattachment": 100.0,
}


class DNAWalkerReactionTests(unittest.TestCase):
    def test_full_reaction_cycle_order_and_reattachment_advance(self):
        result = simulate_dna_walker(duration_s=2, rate_constants_s=RATES, seed=7)
        reactions = [event["reaction"] for event in result["events"]]
        self.assertGreaterEqual(len(reactions), 5)
        self.assertEqual(reactions[:5], list(REACTIONS))
        self.assertEqual(result["final_position_steps"], result["transition_counts"]["reattachment"])

    def test_initially_attached_skips_initial_attachment(self):
        result = simulate_dna_walker(
            duration_s=1, rate_constants_s=RATES, initially_attached=True, seed=2
        )
        self.assertNotIn("initial_attachment", [e["reaction"] for e in result["events"]])

    def test_seeded_run_is_reproducible(self):
        a = simulate_dna_walker(duration_s=1, rate_constants_s=RATES, seed=42)
        b = simulate_dna_walker(duration_s=1, rate_constants_s=RATES, seed=42)
        self.assertEqual(a, b)

    def test_environment_switch_is_recorded_and_changes_rate(self):
        schedule = [
            {"time_s": 0, "label": "baseline", "multipliers": {}},
            {"time_s": 0.2, "label": "condition_B", "multipliers": {"strand_displacement": 0.0}},
        ]
        result = simulate_dna_walker(
            duration_s=0.5, rate_constants_s=RATES, environment_schedule=schedule, seed=3
        )
        later = [e for e in result["events"] if e["time_s"] >= 0.2]
        self.assertTrue(all(e["environment"] == "condition_B" for e in later))
        self.assertFalse(any(e["reaction"] == "strand_displacement" and e["time_s"] >= 0.2 for e in later))

    def test_zero_rate_blocks_transition_without_hanging(self):
        rates = dict(RATES, strand_displacement=0.0)
        result = simulate_dna_walker(duration_s=10, rate_constants_s=rates)
        self.assertEqual(result["transition_counts"]["strand_displacement"], 0)
        self.assertEqual(result["final_state"], "foothold_recognized")

    def test_transition_probability_matches_exponential_hazard(self):
        self.assertAlmostEqual(transition_probability(2.0, 0.5), 1.0 - 2.718281828459045 ** -1.0, places=10)
        self.assertEqual(transition_probability(0, 100), 0.0)

    def test_zero_duration_has_no_events(self):
        result = simulate_dna_walker(duration_s=0, rate_constants_s=RATES)
        self.assertEqual(result["event_count"], 0)

    def test_rejects_missing_or_extra_rate_keys(self):
        with self.assertRaises(ValueError):
            simulate_dna_walker(duration_s=1, rate_constants_s={})
        with self.assertRaises(ValueError):
            simulate_dna_walker(duration_s=1, rate_constants_s=dict(RATES, unknown=1))

    def test_rejects_invalid_schedule(self):
        with self.assertRaises(ValueError):
            simulate_dna_walker(duration_s=1, rate_constants_s=RATES, environment_schedule=[
                {"time_s": 1, "label": "late", "multipliers": {}},
                {"time_s": 0, "label": "early", "multipliers": {}},
            ])
        with self.assertRaises(ValueError):
            simulate_dna_walker(duration_s=1, rate_constants_s=RATES, environment_schedule=[
                {"time_s": 0, "label": "bad", "multipliers": {"strand_displacement": -1}},
            ])

    def test_rejects_invalid_numeric_inputs(self):
        with self.assertRaises(ValueError):
            simulate_dna_walker(duration_s=-1, rate_constants_s=RATES)
        with self.assertRaises(ValueError):
            transition_probability(float("nan"), 1)


if __name__ == "__main__":
    unittest.main()
