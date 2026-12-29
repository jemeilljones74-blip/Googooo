"""Tests for DL1.14 paired robustness uncertainty summaries."""
import unittest

from tools.dl1_robustness_analysis import (
    analyze_robustness_uncertainty, bootstrap_paired_summary,
)
from tools.dl1_robustness import run_robustness_sweep


class RobustnessAnalysisTests(unittest.TestCase):
    def test_known_summary_and_deterministic_bootstrap(self):
        values = [-1.0, 0.0, 1.0, 2.0]
        a = bootstrap_paired_summary(values, seed=12, resamples=500)
        b = bootstrap_paired_summary(values, seed=12, resamples=500)
        self.assertEqual(a, b)
        self.assertEqual(a["n"], 4)
        self.assertEqual(a["mean_difference"], 0.5)
        self.assertEqual(a["median_difference"], 0.5)
        self.assertEqual(len(a["percentile_interval_95"]), 2)

    def test_single_seed_suppresses_interval(self):
        result = bootstrap_paired_summary([2.5], resamples=100)
        self.assertIsNone(result["percentile_interval_95"])

    def test_sweep_analysis_preserves_cells_and_strategies(self):
        sweep = run_robustness_sweep(
            seeds=[1, 2, 3, 4], attachment_levels=[0.2, 0.8],
            environment_shifts=[0.0], trials=50,
        )
        report = analyze_robustness_uncertainty(sweep, resamples=200)
        self.assertEqual(len(report["cells"]), 2)
        for cell in report["cells"]:
            self.assertEqual(
                set(cell["strategies_vs_baseline"]),
                {"attachment_gated", "environment_responsive"},
            )
            self.assertEqual(
                cell["strategies_vs_baseline"]["attachment_gated"]["n"], 4
            )

    def test_invalid_inputs_rejected(self):
        with self.assertRaises(ValueError):
            bootstrap_paired_summary([])
        with self.assertRaises(ValueError):
            bootstrap_paired_summary([1, 2], resamples=0)
        with self.assertRaises(ValueError):
            bootstrap_paired_summary([1, float("nan")])
        with self.assertRaises(ValueError):
            analyze_robustness_uncertainty({"cells": []})


if __name__ == "__main__":
    unittest.main()
