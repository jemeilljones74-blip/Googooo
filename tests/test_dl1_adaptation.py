"""DL1.26 tests for adaptive route replanning."""
import unittest

from tools.dl1_adaptation import compare_adaptation, simulate_adaptation


GRAPH = {
    "s": ["a", "b"],
    "a": ["s", "g"],
    "b": ["s", "c"],
    "c": ["b", "g"],
    "g": ["a", "c"],
}


class AdaptiveReplanningTests(unittest.TestCase):
    def test_adaptive_policy_recovers_from_new_obstacle(self):
        result = compare_adaptation(GRAPH, "s", "g", blocked_schedule={1: {"a"}})
        self.assertFalse(result["fixed_route"]["completed"])
        self.assertTrue(result["adaptive_replanning"]["completed"])
        self.assertEqual(result["adaptive_replanning"]["final_position"], "g")

    def test_initial_route_is_shortest_and_replan_is_recorded(self):
        result = simulate_adaptation(GRAPH, "s", "g", blocked_schedule={1: {"a"}})
        self.assertEqual(result["initial_route"], ["s", "a", "g"])
        self.assertEqual(result["route_history"][0]["route"], ["s", "b", "c", "g"])
        self.assertEqual(result["route_history"][0]["tick"], 1)

    def test_both_policies_receive_same_scenario(self):
        result = compare_adaptation(GRAPH, "s", "g", blocked_schedule={1: {"a"}})
        self.assertTrue(result["same_scenario_inputs"])
        self.assertEqual(result["fixed_route"]["synthetic_environment_schedule"],
                         result["adaptive_replanning"]["synthetic_environment_schedule"])

    def test_no_change_produces_no_replan(self):
        result = simulate_adaptation(GRAPH, "s", "g")
        self.assertTrue(result["completed"])
        self.assertEqual(result["route_history"], [])

    def test_unreachable_scenario_is_reported(self):
        result = simulate_adaptation(
            GRAPH, "s", "g", blocked_schedule={1: {"a", "b"}})
        self.assertFalse(result["completed"])
        self.assertEqual(result["final_position"], "s")

    def test_invalid_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            simulate_adaptation(GRAPH, "missing", "g")
        with self.assertRaises(ValueError):
            simulate_adaptation(GRAPH, "s", "g", blocked_schedule={0: {"a"}})
        with self.assertRaises(ValueError):
            simulate_adaptation(GRAPH, "s", "g", blocked_schedule={1: {"missing"}})
        with self.assertRaises(ValueError):
            simulate_adaptation(GRAPH, "s", "g", max_ticks=0)


if __name__ == "__main__":
    unittest.main()
