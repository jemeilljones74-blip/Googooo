"""Tests for the DL1.10 reproducible experiment engine."""
import unittest

from tools.dl1_experiment_engine import run_experiment, run_factorial_design


class ExperimentEngineTests(unittest.TestCase):
    def test_replay_is_deterministic(self):
        args = ("locomotion", {"p_forward": 0.6, "p_backward": 0.2})
        self.assertEqual(
            run_experiment(*args, seed=41, trials=250),
            run_experiment(*args, seed=41, trials=250),
        )

    def test_different_seeds_are_separate_replicates(self):
        first = run_experiment("attachment", {"p_attach": 0.7}, seed=1)
        second = run_experiment("attachment", {"p_attach": 0.7}, seed=2)
        self.assertNotEqual(first["seed"], second["seed"])

    def test_attachment_metrics_are_bounded(self):
        result = run_experiment(
            "attachment", {"p_attach": 1.0, "p_detach": 0.0},
            seed=2, trials=20,
        )
        self.assertEqual(result["metrics"]["attachment_fraction"], 1.0)
        self.assertEqual(result["metrics"]["attach_events"], 1)

    def test_barrier_proxy_is_monotonic_in_drive(self):
        low = run_experiment(
            "tunneling", {"barrier_index": 1.0, "drive_index": 0.0},
            seed=3,
        )
        high = run_experiment(
            "tunneling", {"barrier_index": 1.0, "drive_index": 2.0},
            seed=3,
        )
        self.assertLess(
            low["metrics"]["barrier_crossing_probability_proxy"],
            high["metrics"]["barrier_crossing_probability_proxy"],
        )

    def test_locomotion_rejects_invalid_probability_sum(self):
        with self.assertRaises(ValueError):
            run_experiment(
                "locomotion", {"p_forward": 0.8, "p_backward": 0.4},
                seed=1,
            )

    def test_adaptation_is_explicitly_prescribed_not_learning(self):
        result = run_experiment(
            "adaptation",
            {"baseline_forward_probability": 0.4,
             "environment_delta": 0.5, "response_gain": 0.5},
            seed=7, trials=200,
        )
        self.assertEqual(
            result["metrics"]["adaptation_label"],
            "fixed response rule; not autonomous learning",
        )
        self.assertAlmostEqual(
            result["metrics"]["prescribed_probability_shift"], 0.25,
        )

    def test_factorial_design_preserves_all_seeded_replicates(self):
        result = run_factorial_design(
            "locomotion",
            {"p_forward": [0.4, 0.6], "p_backward": [0.1]},
            seeds=[11, 12, 13], trials=50,
        )
        self.assertEqual(result["replicate_count"], 6)
        self.assertEqual(len(result["results"]), 6)
        self.assertEqual(
            [row["seed"] for row in result["results"]],
            [11, 12, 13, 11, 12, 13],
        )

    def test_unknown_track_and_empty_design_rejected(self):
        with self.assertRaises(ValueError):
            run_experiment("quantum", {}, seed=1)
        with self.assertRaises(ValueError):
            run_factorial_design("attachment", {}, seeds=[1])


if __name__ == "__main__":
    unittest.main()
