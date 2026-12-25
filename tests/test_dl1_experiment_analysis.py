"""Tests for DL1.11 replicate statistics and sensitivity summaries."""
import unittest

from tools.dl1_experiment_engine import run_factorial_design
from tools.dl1_experiment_analysis import summarize_replicates, analyze_factorial_design


class ExperimentAnalysisTests(unittest.TestCase):
    def test_known_mean_sd_and_interval(self):
        rows = [{"metrics": {"x": 1}}, {"metrics": {"x": 3}},
                {"metrics": {"x": 5}}]
        result = summarize_replicates(rows, "x")
        self.assertEqual(result["n"], 3)
        self.assertEqual(result["mean"], 3.0)
        self.assertEqual(result["sample_sd"], 2.0)
        self.assertAlmostEqual(result["standard_error"], 2 / (3 ** 0.5))
        self.assertEqual(len(result["ci95_normal"]), 2)

    def test_single_replicate_has_no_interval(self):
        result = summarize_replicates([{"metrics": {"x": 4}}], "x")
        self.assertEqual(result["mean"], 4.0)
        self.assertIsNone(result["ci95_normal"])

    def test_factorial_sensitivity_is_within_track(self):
        design = run_factorial_design(
            "locomotion",
            {"p_forward": [0.4, 0.8], "p_backward": [0.1]},
            seeds=[1, 2, 3, 4], trials=100,
        )
        result = analyze_factorial_design(design, "track_net_displacement_proxy")
        self.assertEqual(result["track"], "locomotion")
        self.assertEqual(len(result["settings"]), 2)
        self.assertEqual(result["settings"][0]["difference_from_reference"], 0.0)
        self.assertNotEqual(result["settings"][1]["difference_from_reference"], 0.0)

    def test_mixed_tracks_rejected(self):
        design = {"track": "locomotion", "results": [
            {"track": "locomotion", "parameters": {}, "metrics": {"x": 1}},
            {"track": "attachment", "parameters": {}, "metrics": {"x": 2}},
        ]}
        with self.assertRaises(ValueError):
            analyze_factorial_design(design, "x")

    def test_missing_or_nonnumeric_metric_rejected(self):
        with self.assertRaises(ValueError):
            summarize_replicates([{"metrics": {}}], "x")
        with self.assertRaises(ValueError):
            summarize_replicates([{"metrics": {"x": "bad"}}], "x")


if __name__ == "__main__":
    unittest.main()
