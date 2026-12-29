"""Tests for DL1.24 independent/cooperative graph walkers."""
import unittest

from tools.dl1_cooperative_locomotion import compare_walkers, simulate_walkers


GRAPH = {
    "s1": ["x", "y"], "s2": ["x", "y"],
    "x": ["g1", "g2"], "y": ["g1", "g2"],
    "g1": [], "g2": [],
}
WALKERS = {
    "walker_a": {"start": "s1", "goal": "g1"},
    "walker_b": {"start": "s2", "goal": "g2"},
}


class CooperativeLocomotionTests(unittest.TestCase):
    def test_independent_mode_is_reproducible(self):
        a = simulate_walkers(GRAPH, WALKERS)
        b = simulate_walkers(GRAPH, WALKERS)
        self.assertEqual(a, b)
        self.assertFalse(a["cooperative"])

    def test_cooperative_mode_reserves_distinct_next_nodes(self):
        result = simulate_walkers(GRAPH, WALKERS, cooperative=True)
        first_moves = result["trace"][0]["moves"]
        self.assertEqual(set(first_moves.values()), {"x", "y"})

    def test_comparison_reports_both_policies(self):
        result = compare_walkers(GRAPH, WALKERS)
        self.assertTrue(result["synthetic_only"])
        self.assertIn("independent", result)
        self.assertIn("cooperative", result)

    def test_walkers_reach_goals(self):
        result = simulate_walkers(GRAPH, WALKERS, cooperative=True)
        self.assertTrue(result["all_completed"])
        self.assertEqual(result["final_positions"], {"walker_a": "g1", "walker_b": "g2"})

    def test_unreachable_goal_is_reported_without_false_completion(self):
        graph = {"start": [], "goal": []}
        result = simulate_walkers(graph, {"a": {"start": "start", "goal": "goal"}})
        self.assertFalse(result["all_completed"])
        self.assertEqual(result["final_positions"]["a"], "start")

    def test_invalid_graph_walker_and_step_limit_rejected(self):
        with self.assertRaises(ValueError):
            simulate_walkers({"a": ["missing"]}, {"w": {"start": "a", "goal": "a"}})
        with self.assertRaises(ValueError):
            simulate_walkers(GRAPH, {"w": {"start": "missing", "goal": "g1"}})
        with self.assertRaises(ValueError):
            simulate_walkers(GRAPH, WALKERS, max_steps=0)


if __name__ == "__main__":
    unittest.main()
