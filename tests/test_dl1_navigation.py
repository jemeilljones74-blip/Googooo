"""Tests for DL1.22 abstract navigation."""
import unittest

from tools.dl1_navigation import navigate, shortest_path, validate_graph


GRAPH = {
    "A": ["B", "C"],
    "B": ["D"],
    "C": ["E"],
    "D": ["F"],
    "E": ["F"],
    "F": [],
}


class NavigationTests(unittest.TestCase):
    def test_shortest_path_is_selected(self):
        self.assertEqual(shortest_path(GRAPH, "A", "F"), ["A", "B", "D", "F"])

    def test_blocked_node_causes_alternate_route(self):
        result = navigate(GRAPH, "A", "F", blocked={"B"})
        self.assertEqual(result["route"], ["A", "C", "E", "F"])
        self.assertTrue(result["reachable"])

    def test_preferred_route_is_used_when_available(self):
        result = navigate(GRAPH, "A", "F", preferred_next="C")
        self.assertEqual(result["route"][1], "C")
        self.assertFalse(result["rerouted"])

    def test_preference_failure_is_reported(self):
        result = navigate(GRAPH, "A", "F", blocked={"C"}, preferred_next="C")
        self.assertEqual(result["route"][1], "B")
        self.assertTrue(result["rerouted"])

    def test_unreachable_goal_returns_none(self):
        graph = {"A": ["B"], "B": [], "C": []}
        self.assertIsNone(shortest_path(graph, "A", "C"))

    def test_invalid_graph_edges_are_rejected(self):
        with self.assertRaises(ValueError):
            validate_graph({"A": ["missing"]})


if __name__ == "__main__":
    unittest.main()
