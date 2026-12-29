"""DL1.33 parameter-sweep experiment harness tests."""
import unittest
from tools.dl1_experiment_lab import run_parameter_sweep

class ExperimentLabTests(unittest.TestCase):
    def test_grid_cardinality_and_replicate_count(self):
        result = run_parameter_sweep(
            base_parameters={"duration_s": 1, "detach_rate_s": 0},
            parameter_grid={"atp_uM": [0, 100], "load_pN": [0, 1]},
            seeds=[3, 7, 11])
        self.assertEqual(result["cell_count"], 4)
        self.assertTrue(all(c["trial_count"] == 3 for c in result["cells"]))

    def test_seeded_trials_reproduce_exactly(self):
        kwargs = dict(base_parameters={"duration_s": 2},
                      parameter_grid={"atp_uM": [50]}, seeds=[19, 23])
        self.assertEqual(run_parameter_sweep(**kwargs), run_parameter_sweep(**kwargs))

    def test_same_seed_set_is_preserved_in_every_cell(self):
        result = run_parameter_sweep(
            base_parameters={"duration_s": 0},
            parameter_grid={"load_pN": [0, 1, 2]}, seeds=[2, 5])
        self.assertEqual([c["trials"][0]["seed"] for c in result["cells"]], [2, 2, 2])
        self.assertTrue(result["interpretation"]["same_seed_set_per_cell"])

    def test_summary_quantiles_and_counts(self):
        result = run_parameter_sweep(
            base_parameters={"duration_s": 0},
            parameter_grid={"atp_uM": [10]}, seeds=[1, 2, 3, 4])
        summary = result["cells"][0]["summaries"]["net_displacement_nm"]
        self.assertEqual(summary["n"], 4)
        self.assertLessEqual(summary["q05"], summary["median"])
        self.assertLessEqual(summary["median"], summary["q95"])

    def test_one_cell_single_seed_is_supported(self):
        result = run_parameter_sweep(
            base_parameters={"duration_s": 0},
            parameter_grid={"load_pN": [0]}, seeds=[1])
        self.assertEqual(result["cells"][0]["summaries"]["event_count"]["n"], 1)

    def test_rejects_empty_or_duplicate_seeds(self):
        with self.assertRaises(ValueError):
            run_parameter_sweep(base_parameters={}, parameter_grid={"load_pN": [0]}, seeds=[])
        with self.assertRaises(ValueError):
            run_parameter_sweep(base_parameters={}, parameter_grid={"load_pN": [0]}, seeds=[1, 1])

    def test_rejects_unknown_or_empty_grid(self):
        with self.assertRaises(ValueError):
            run_parameter_sweep(base_parameters={}, parameter_grid={"mystery": [1]}, seeds=[1])
        with self.assertRaises(ValueError):
            run_parameter_sweep(base_parameters={}, parameter_grid={"load_pN": []}, seeds=[1])

    def test_invalid_simulation_parameter_propagates(self):
        with self.assertRaises(ValueError):
            run_parameter_sweep(base_parameters={"duration_s": -1},
                                parameter_grid={"load_pN": [0]}, seeds=[1])

if __name__ == "__main__":
    unittest.main()
