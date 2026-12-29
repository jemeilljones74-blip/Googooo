"""Tests for DL1.23 obstacle classification and recovery."""
import unittest

from tools.dl1_obstacle_recovery import classify_obstacles, recover_route


GRAPH = {
    "start": ["a", "b"],
    "a": ["goal"],
    "b": ["c"],
    "c": ["goal"],
    "goal": [],
}


class ObstacleRecoveryTests(unittest.TestCase):
    def test_classifies_blocked_and_uncertain_nodes(self):
        result = classify_obstacles(GRAPH, {"a": "blocked", "b": "unknown", "c": "clear"})
        self.assertEqual(result["blocked_nodes"], ["a"])
        self.assertEqual(result["uncertain_nodes"], ["b"])
        self.assertEqual(result["planning_blocklist"], ["a", "b"])

    def test_unknown_nodes_are_excluded_fail_safe(self):
        result = recover_route(GRAPH, "start", "goal", {"b": "unknown"})
        self.assertEqual(result["navigation"]["route"], ["start", "a", "goal"])
        self.assertEqual(result["recovery_status"], "route_found_with_uncertain_nodes_excluded")

    def test_blocked_preferred_route_selects_alternative(self):
        result = recover_route(GRAPH, "start", "goal",
                               {"a": "blocked"}, preferred_next="a")
        self.assertEqual(result["navigation"]["route"], ["start", "b", "c", "goal"])
        self.assertEqual(result["recovery_status"], "alternate_route_selected")

    def test_no_route_requests_new_observation(self):
        result = recover_route(GRAPH, "start", "goal",
                               {"a": "blocked", "b": "blocked"})
        self.assertIsNone(result["navigation"]["route"])
        self.assertTrue(result["requires_new_observation_after_failure"])
        self.assertEqual(result["recovery_status"], "no_route_available")

    def test_rejects_unknown_node_and_invalid_label(self):
        with self.assertRaises(ValueError):
            classify_obstacles(GRAPH, {"not_a_node": "blocked"})
        with self.assertRaises(ValueError):
            classify_obstacles(GRAPH, {"a": "maybe"})

    def test_does_not_mutate_graph_or_observations(self):
        graph_copy = {k: list(v) for k, v in GRAPH.items()}
        observations = {"a": "blocked"}
        recover_route(GRAPH, "start", "goal", observations)
        self.assertEqual(GRAPH, graph_copy)
        self.assertEqual(observations, {"a": "blocked"})


if __name__ == "__main__":
    unittest.main()
