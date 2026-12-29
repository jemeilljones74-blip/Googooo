"""Tests for DL1.12 paired comparative movement."""
import unittest

from tools.dl1_comparative_movement import (
    STRATEGIES, paired_differences, run_comparative_movement,
)


class ComparativeMovementTests(unittest.TestCase):
    def test_replay_is_deterministic(self):
        args = {"seeds": [3, 7], "trials": 80}
        self.assertEqual(run_comparative_movement(**args),
                         run_comparative_movement(**args))

    def test_all_strategies_share_each_seed(self):
        result = run_comparative_movement(seeds=[11, 12], trials=40)
        self.assertEqual(result["strategies"], list(STRATEGIES))
        self.assertEqual(result["replicate_count"], 6)
        for seed in result["seeds"]:
            self.assertEqual(
                [row["strategy"] for row in result["results"] if row["seed"] == seed],
                list(STRATEGIES),
            )

    def test_paired_differences_match_seed_and_metric(self):
        result = run_comparative_movement(seeds=[5, 6], trials=100)
        paired = paired_differences(result, "net_displacement_proxy")
        self.assertEqual(len(paired["paired_differences"]), 4)
        by_strategy_seed = {
            (row["strategy"], row["seed"]): row["metrics"]["net_displacement_proxy"]
            for row in result["results"]
        }
        for row in paired["paired_differences"]:
            self.assertEqual(
                row["difference"],
                by_strategy_seed[(row["strategy"], row["seed"])]
                - by_strategy_seed[("baseline", row["seed"])],
            )

    def test_fixed_environment_rule_is_labeled_not_learning(self):
        result = run_comparative_movement(seeds=[1])
        row = next(r for r in result["results"]
                   if r["strategy"] == "environment_responsive")
        self.assertIn("not learning", row["rule"])

    def test_invalid_controls_rejected(self):
        with self.assertRaises(ValueError):
            run_comparative_movement(seeds=[], trials=10)
        with self.assertRaises(ValueError):
            run_comparative_movement(seeds=[1], p_forward=0.9, p_backward=0.2)
        with self.assertRaises(ValueError):
            run_comparative_movement(seeds=[1], p_attach=1.1)

    def test_missing_paired_replicate_rejected(self):
        result = run_comparative_movement(seeds=[1], trials=20)
        result["results"].pop()
        with self.assertRaises(ValueError):
            paired_differences(result, "net_displacement_proxy")


if __name__ == "__main__":
    unittest.main()
