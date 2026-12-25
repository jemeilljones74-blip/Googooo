"""DL1.37 competing-pathway model tests."""
import unittest

from tools.dl1_dna_walker_competition import REACTIONS, simulate_competing_pathways


RATES = {name: 1.0 for name in REACTIONS}


class CompetingPathwayTests(unittest.TestCase):
    def run_model(self, **overrides):
        args = {"duration_s": 20.0, "rate_constants_s": RATES, "seed": 17}
        args.update(overrides)
        return simulate_competing_pathways(**args)

    def test_reproducible_seeded_replay(self):
        self.assertEqual(self.run_model(), self.run_model())

    def test_event_log_has_valid_state_transitions(self):
        result = self.run_model()
        allowed = {
            "detached": {"initial_attachment", "off_pathway_attachment"},
            "attached": {"foothold_recognition_route_a", "foothold_recognition_route_b", "detachment"},
            "recognized_route_a": {"strand_displacement_route_a", "detachment"},
            "recognized_route_b": {"strand_displacement_route_b", "detachment"},
            "displaced_route_a": {"release_route_a"},
            "displaced_route_b": {"release_route_b"},
            "released_route_a": {"reattachment_route_a"},
            "released_route_b": {"reattachment_route_b"},
            "off_pathway": {"off_pathway_detachment"},
        }
        for event in result["events"]:
            self.assertIn(event["reaction"], allowed[event["state_before"]])
            self.assertGreater(event["effective_rate_s"], 0)
            self.assertGreaterEqual(event["total_competing_hazard_s"], event["effective_rate_s"])

    def test_competing_route_recognition_can_select_both_routes(self):
        rates = dict(RATES)
        rates["initial_attachment"] = 1_000_000.0
        rates["off_pathway_attachment"] = 0.0
        rates["detachment"] = 0.0
        rates["foothold_recognition_route_a"] = 1.0
        rates["foothold_recognition_route_b"] = 1.0
        a = self.run_model(duration_s=100.0, rate_constants_s=rates, seed=4)
        b = self.run_model(duration_s=100.0, rate_constants_s=rates, seed=5)
        self.assertGreater(a["transition_counts"]["foothold_recognition_route_a"], 0)
        self.assertGreater(b["transition_counts"]["foothold_recognition_route_b"], 0)

    def test_off_pathway_attachment_and_detachment_are_counted(self):
        rates = dict(RATES)
        rates["initial_attachment"] = 0.0
        rates["off_pathway_attachment"] = 100.0
        rates["off_pathway_detachment"] = 100.0
        result = self.run_model(duration_s=2.0, rate_constants_s=rates)
        self.assertGreater(result["transition_counts"]["off_pathway_attachment"], 0)
        self.assertGreater(result["transition_counts"]["off_pathway_detachment"], 0)

    def test_route_specific_reattachment_controls_displacement(self):
        rates = {name: 0.0 for name in REACTIONS}
        rates.update({
            "initial_attachment": 100.0,
            "foothold_recognition_route_a": 100.0,
            "strand_displacement_route_a": 100.0,
            "release_route_a": 100.0,
            "reattachment_route_a": 100.0,
        })
        result = self.run_model(duration_s=10.0, rate_constants_s=rates,
                                route_a_step_length=3)
        self.assertGreater(result["completed_cycles"], 0)
        self.assertEqual(result["final_position_steps"], 3 * result["route_counts"]["route_a"])

    def test_route_b_step_length_is_explicit(self):
        rates = {name: 0.0 for name in REACTIONS}
        rates.update({
            "initial_attachment": 100.0,
            "foothold_recognition_route_b": 100.0,
            "strand_displacement_route_b": 100.0,
            "release_route_b": 100.0,
            "reattachment_route_b": 100.0,
        })
        result = self.run_model(duration_s=10.0, rate_constants_s=rates,
                                route_b_step_length=4)
        self.assertEqual(result["final_position_steps"], 4 * result["route_counts"]["route_b"])

    def test_zero_outgoing_hazard_stops_without_fake_events(self):
        rates = {name: 0.0 for name in REACTIONS}
        result = self.run_model(duration_s=5.0, rate_constants_s=rates)
        self.assertEqual(result["event_count"], 0)
        self.assertEqual(result["final_time_s"], 5.0)

    def test_zero_duration_has_no_events(self):
        result = self.run_model(duration_s=0.0)
        self.assertEqual(result["event_count"], 0)

    def test_invalid_rate_key_set_rejected(self):
        with self.assertRaises(ValueError):
            self.run_model(rate_constants_s={"initial_attachment": 1.0})

    def test_negative_nonfinite_and_boolean_rates_rejected(self):
        for bad in (-1.0, float("nan"), float("inf"), True):
            rates = dict(RATES)
            rates["initial_attachment"] = bad
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.run_model(rate_constants_s=rates)

    def test_invalid_route_length_rejected(self):
        with self.assertRaises(ValueError):
            self.run_model(route_a_step_length=0)

    def test_event_limit_is_enforced(self):
        rates = {name: 100.0 for name in REACTIONS}
        with self.assertRaises(RuntimeError):
            self.run_model(duration_s=10.0, rate_constants_s=rates, max_events=1)


if __name__ == "__main__":
    unittest.main()
