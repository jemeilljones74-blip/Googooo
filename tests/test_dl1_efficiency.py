"""DL1.29 movement efficiency and cost-proxy tests."""
import unittest

from tools.dl1_efficiency import compare_efficiency


GRAPH = {
    "s": ["a", "b"],
    "a": ["s", "g"],
    "b": ["s", "c"],
    "c": ["b", "g"],
    "g": ["a", "c"],
}


class EfficiencyTests(unittest.TestCase):
    def test_adaptive_route_can_recover_when_fixed_route_waits(self):
        result = compare_efficiency(GRAPH, "s", "g",
                                    blocked_schedule={1: {"a"}})
        self.assertFalse(result["fixed_route"]["completed"])
        self.assertTrue(result["adaptive_replanning"]["completed"])

    def test_cost_proxy_is_transparent_weighted_sum(self):
        result = compare_efficiency(
            GRAPH, "s", "g", blocked_schedule={1: {"a"}},
            move_cost=2, wait_cost=3, replan_cost=5)
        adaptive = result["adaptive_replanning"]
        self.assertEqual(adaptive["cost_proxy"],
                         2 * adaptive["movement_steps"]
                         + 3 * adaptive["waiting_ticks"]
                         + 5 * adaptive["replans"])

    def test_same_scenario_and_weights_reported(self):
        result = compare_efficiency(GRAPH, "s", "g")
        self.assertTrue(result["same_scenario_inputs"])
        self.assertEqual(result["cost_weights"]["movement_step"], 1.0)
        self.assertFalse(result["cost_proxy_is_physical_energy"])

    def test_zero_weights_are_valid(self):
        result = compare_efficiency(
            GRAPH, "s", "g", move_cost=0, wait_cost=0, replan_cost=0)
        self.assertEqual(result["fixed_route"]["cost_proxy"], 0)
        self.assertEqual(result["adaptive_replanning"]["cost_proxy"], 0)

    def test_negative_or_boolean_weights_rejected(self):
        with self.assertRaises(ValueError):
            compare_efficiency(GRAPH, "s", "g", move_cost=-1)
        with self.assertRaises(ValueError):
            compare_efficiency(GRAPH, "s", "g", wait_cost=True)

    def test_invalid_graph_rejected_by_underlying_model(self):
        with self.assertRaises(ValueError):
            compare_efficiency({"s": ["missing"]}, "s", "missing")


if __name__ == "__main__":
    unittest.main()
