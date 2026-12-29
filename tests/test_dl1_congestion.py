"""DL1.25 synthetic congestion and multi-walker tests."""
import unittest

from tools.dl1_congestion import compare_congestion, simulate_congestion


GRAPH = {
    "s1": ["a", "b"], "s2": ["a", "b"],
    "a": ["g1", "g2"], "b": ["g1", "g2"],
    "g1": [], "g2": [],
}
WALKERS = {
    "walker_a": {"start": "s1", "goal": "g1"},
    "walker_b": {"start": "s2", "goal": "g2"},
}


class CongestionTests(unittest.TestCase):
    def test_cooperative_routes_avoid_same_next_node(self):
        result = simulate_congestion(GRAPH, WALKERS, cooperative=True)
        first = result["trace"][0]["moves"]
        self.assertEqual(set(first.values()), {"a", "b"})

    def test_comparison_uses_identical_scenario_inputs(self):
        result = compare_congestion(GRAPH, WALKERS)
        self.assertEqual(result["independent"]["initial_positions"],
                         result["cooperative"]["initial_positions"])
        self.assertEqual(result["independent"]["goals"],
                         result["cooperative"]["goals"])

    def test_all_walkers_can_complete(self):
        result = simulate_congestion(GRAPH, WALKERS, cooperative=True)
        self.assertTrue(result["all_completed"])
        self.assertEqual(result["final_positions"], {"walker_a": "g1", "walker_b": "g2"})

    def test_blocked_bottleneck_is_respected(self):
        result = simulate_congestion(GRAPH, WALKERS, cooperative=True,
                                     blocked_nodes={"a", "b"})
        self.assertFalse(result["all_completed"])
        self.assertEqual(result["ticks_executed"], 50)

    def test_wait_counts_are_nonnegative(self):
        result = simulate_congestion(GRAPH, WALKERS)
        self.assertTrue(all(value >= 0 for value in result["wait_counts"].values()))

    def test_invalid_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            simulate_congestion({"s": ["missing"]},
                                {"w": {"start": "s", "goal": "s"}})
        with self.assertRaises(ValueError):
            simulate_congestion(GRAPH, WALKERS, blocked_nodes={"missing"})
        with self.assertRaises(ValueError):
            simulate_congestion(GRAPH, WALKERS, max_ticks=0)


if __name__ == "__main__":
    unittest.main()
