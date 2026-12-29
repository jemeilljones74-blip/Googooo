"""DL1.36 paired sensitivity sweep tests."""
import unittest

from tools.dl1_dna_walker_sensitivity import run_sensitivity_sweep


RATES = {
    "initial_attachment": 20.0,
    "foothold_recognition": 20.0,
    "strand_displacement": 20.0,
    "release": 20.0,
    "reattachment": 20.0,
}
SEEDS = [11, 22, 33, 44]


class DNAWalkerSensitivityTests(unittest.TestCase):
    def run_sweep(self, **overrides):
        args = {
            "duration_s": 2.0,
            "rate_constants_s": RATES,
            "reaction": "strand_displacement",
            "multipliers": [0.5, 1.0, 2.0],
            "seeds": SEEDS,
        }
        args.update(overrides)
        return run_sensitivity_sweep(**args)

    def test_returns_all_conditions_and_paired_seed_sets(self):
        result = self.run_sweep()
        self.assertEqual(result["milestone"], "DL1.36")
        self.assertEqual(len(result["conditions"]), 3)
        self.assertTrue(all(c["seed_set"] == SEEDS for c in result["conditions"]))
        self.assertEqual(result["trial_count_per_condition"], len(SEEDS))

    def test_baseline_is_required(self):
        with self.assertRaises(ValueError):
            self.run_sweep(multipliers=[0.5, 2.0])

    def test_selected_reaction_only_is_reported(self):
        result = self.run_sweep(reaction="release")
        self.assertEqual(result["reaction"], "release")
        self.assertTrue(all(c["reaction"] == "release" for c in result["conditions"]))

    def test_paired_differences_exclude_baseline(self):
        result = self.run_sweep()
        self.assertEqual([x["multiplier"] for x in result["paired_differences_from_baseline"]], [0.5, 2.0])
        self.assertTrue(all(x["baseline_multiplier"] == 1.0 for x in result["paired_differences_from_baseline"]))

    def test_seeded_replay_is_deterministic(self):
        self.assertEqual(self.run_sweep(), self.run_sweep())

    def test_duplicate_seeds_rejected(self):
        with self.assertRaises(ValueError):
            self.run_sweep(seeds=[1, 1])

    def test_duplicate_multipliers_rejected(self):
        with self.assertRaises(ValueError):
            self.run_sweep(multipliers=[1.0, 1.0])

    def test_invalid_reaction_rejected(self):
        with self.assertRaises(ValueError):
            self.run_sweep(reaction="kinesin_ATP_hydrolysis")

    def test_negative_or_nonfinite_multiplier_rejected(self):
        for values in ([-1.0, 1.0], [float("nan"), 1.0], [float("inf"), 1.0]):
            with self.subTest(values=values), self.assertRaises(ValueError):
                self.run_sweep(multipliers=values)

    def test_metric_summaries_have_descriptive_statistics(self):
        result = self.run_sweep()
        summary = result["conditions"][0]["metrics"]["strand_displacement"]
        self.assertEqual(summary["n"], len(SEEDS))
        self.assertLessEqual(summary["p05"], summary["median"])
        self.assertLessEqual(summary["median"], summary["p95"])
        self.assertLessEqual(summary["minimum"], summary["maximum"])

    def test_no_trials_rejected(self):
        with self.assertRaises(ValueError):
            self.run_sweep(seeds=[])


if __name__ == "__main__":
    unittest.main()
