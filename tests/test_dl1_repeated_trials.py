"""DL1.27 seeded randomized repeated-trial tests."""
import unittest

from tools.dl1_repeated_trials import generate_schedules, run_repeated_trials


GRAPH = {
    "s": ["a", "b"],
    "a": ["s", "g"],
    "b": ["s", "c"],
    "c": ["b", "g"],
    "g": ["a", "c"],
}


class RepeatedTrialTests(unittest.TestCase):
    def test_same_seed_reproduces_identical_schedules(self):
        a = generate_schedules(GRAPH, "s", "g", seeds=[11, 22])
        b = generate_schedules(GRAPH, "s", "g", seeds=[11, 22])
        self.assertEqual(a, b)

    def test_different_seeds_are_recorded_and_repeatable(self):
        schedules = generate_schedules(GRAPH, "s", "g", seeds=[1, 2, 3])
        self.assertEqual(set(schedules), {1, 2, 3})
        self.assertEqual(schedules, generate_schedules(GRAPH, "s", "g", seeds=[1, 2, 3]))

    def test_both_policies_receive_same_schedule(self):
        result = run_repeated_trials(GRAPH, "s", "g", seeds=[3, 7], ticks=3)
        expected = generate_schedules(GRAPH, "s", "g", seeds=[3, 7], ticks=3)
        for trial in result["trials"]:
            self.assertEqual(trial["schedule"],
                             {t: sorted(nodes) for t, nodes in expected[trial["seed"]].items()})
        self.assertTrue(result["same_schedule_replayed_for_both_policies"])

    def test_summary_metrics_are_bounded(self):
        result = run_repeated_trials(GRAPH, "s", "g", seeds=[5, 6, 7], ticks=2)
        summary = result["summary"]
        self.assertEqual(summary["trial_count"], 3)
        self.assertGreaterEqual(summary["fixed_completion_rate"], 0)
        self.assertLessEqual(summary["fixed_completion_rate"], 1)
        self.assertGreaterEqual(summary["adaptive_completion_rate"], 0)
        self.assertLessEqual(summary["adaptive_completion_rate"], 1)

    def test_zero_obstacles_produces_empty_schedules(self):
        schedules = generate_schedules(
            GRAPH, "s", "g", seeds=[9], ticks=4, obstacles_per_tick=0)
        self.assertEqual(schedules[9], {})

    def test_invalid_seed_and_obstacle_counts_rejected(self):
        with self.assertRaises(ValueError):
            generate_schedules(GRAPH, "s", "g", seeds=[])
        with self.assertRaises(ValueError):
            generate_schedules(GRAPH, "s", "g", seeds=[1, 1])
        with self.assertRaises(ValueError):
            generate_schedules(GRAPH, "s", "g", seeds=[1], obstacles_per_tick=99)


if __name__ == "__main__":
    unittest.main()
