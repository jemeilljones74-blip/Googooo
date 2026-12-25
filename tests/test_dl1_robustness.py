"""Tests for DL1.13 sensitivity and robustness sweeps."""
import unittest

from tools.dl1_robustness import run_robustness_sweep, summarize_robustness


class RobustnessSweepTests(unittest.TestCase):
    def test_grid_cardinality_and_replicates(self):
        sweep = run_robustness_sweep(
            seeds=[1, 2, 3], attachment_levels=[0.2, 0.8],
            environment_shifts=[0.0, 0.2], trials=40,
        )
        self.assertEqual(sweep["cell_count"], 4)
        self.assertEqual(len(sweep["cells"]), 4)
        self.assertEqual(sweep["cells"][0]["result"]["replicate_count"], 9)

    def test_replay_is_deterministic(self):
        args = dict(seeds=[4, 8], attachment_levels=[0.3, 0.7],
                    environment_shifts=[0.1], trials=60)
        self.assertEqual(run_robustness_sweep(**args), run_robustness_sweep(**args))

    def test_summary_stays_per_cell_and_strategy(self):
        sweep = run_robustness_sweep(
            seeds=[10, 20], attachment_levels=[0.5],
            environment_shifts=[0.0, 0.2], trials=50,
        )
        summary = summarize_robustness(sweep)
        self.assertEqual(len(summary["summaries"]), 2)
        for cell in summary["summaries"]:
            self.assertEqual(
                set(cell["strategies_vs_baseline"]),
                {"attachment_gated", "environment_responsive"},
            )
            self.assertEqual(
                cell["strategies_vs_baseline"]["attachment_gated"]["paired_seed_count"], 2
            )

    def test_invalid_grid_rejected(self):
        with self.assertRaises(ValueError):
            run_robustness_sweep(seeds=[], attachment_levels=[0.5],
                                 environment_shifts=[0.1])
        with self.assertRaises(ValueError):
            run_robustness_sweep(seeds=[1], attachment_levels=[1.2],
                                 environment_shifts=[0.1])
        with self.assertRaises(ValueError):
            run_robustness_sweep(seeds=[1], attachment_levels=[0.5],
                                 environment_shifts=[-0.1])
        with self.assertRaises(ValueError):
            run_robustness_sweep(seeds=[1, 1], attachment_levels=[0.5],
                                 environment_shifts=[0.1])

    def test_empty_summary_rejected(self):
        with self.assertRaises(ValueError):
            summarize_robustness({"cells": []})


if __name__ == "__main__":
    unittest.main()
