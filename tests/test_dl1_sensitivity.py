"""Tests for DL1.21 parameter sensitivity diagnostics."""
import unittest

from tools.dl1_sensitivity import analyze_sensitivity


class SensitivityTests(unittest.TestCase):
    def setUp(self):
        self.params = {"attach_rate": 0.5, "step_rate": 0.4}
        self.outputs = {"attached_fraction": 0.6, "progress_steps": 10.0}
        self.perturbations = [
            {"scenario_id": "a_up", "parameter": "attach_rate",
             "perturbed_value": 0.6,
             "outputs": {"attached_fraction": 0.7, "progress_steps": 11.0}},
            {"scenario_id": "b_up", "parameter": "step_rate",
             "perturbed_value": 0.5,
             "outputs": {"attached_fraction": 0.6, "progress_steps": 13.0}},
        ]

    def test_computes_changes_and_elasticity(self):
        result = analyze_sensitivity(self.params, self.outputs, self.perturbations)
        a = next(x for x in result["results"] if x["parameter"] == "attach_rate"
                 and x["output"] == "attached_fraction")
        self.assertAlmostEqual(a["output_change"], 0.1)
        self.assertAlmostEqual(a["local_elasticity"], (0.1 / 0.6) / (0.1 / 0.5))

    def test_ranks_supplied_absolute_effects(self):
        result = analyze_sensitivity(self.params, self.outputs, self.perturbations)
        self.assertEqual(result["descriptive_parameter_ranking"][0]["parameter"], "step_rate")

    def test_rejects_unknown_parameter(self):
        bad = [{"scenario_id": "x", "parameter": "unknown", "perturbed_value": 1,
                "outputs": self.outputs}]
        with self.assertRaises(ValueError):
            analyze_sensitivity(self.params, self.outputs, bad)

    def test_rejects_duplicate_parameter_for_one_at_a_time(self):
        bad = self.perturbations + [dict(self.perturbations[0], scenario_id="a2")]
        with self.assertRaises(ValueError):
            analyze_sensitivity(self.params, self.outputs, bad)

    def test_rejects_output_schema_mismatch(self):
        bad = [dict(self.perturbations[0], outputs={"other": 1})]
        with self.assertRaises(ValueError):
            analyze_sensitivity(self.params, self.outputs, bad)

    def test_zero_baseline_yields_no_elasticity(self):
        result = analyze_sensitivity({"p": 1.0}, {"y": 0.0}, [
            {"scenario_id": "s", "parameter": "p", "perturbed_value": 2.0,
             "outputs": {"y": 1.0}}
        ])
        self.assertIsNone(result["results"][0]["local_elasticity"])


if __name__ == "__main__":
    unittest.main()
