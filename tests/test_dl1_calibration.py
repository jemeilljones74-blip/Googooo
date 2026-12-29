"""Tests for DL1.19 calibration diagnostics."""
import unittest

from tools.dl1_calibration import calibration_diagnostics, validate_pairs


def pair(pair_id, observed, predicted, **overrides):
    p = {
        "pair_id": pair_id,
        "system_class": "synthetic_DNA_walker",
        "observable": "step_rate",
        "unit": "s^-1",
        "comparability_group": "assay_A_step_rate",
        "observed": observed,
        "predicted": predicted,
        "observed_sigma": 0.1,
        "predicted_sigma": 0.1,
        "source": "doi:10.example/primary-study",
    }
    p.update(overrides)
    return p


class CalibrationTests(unittest.TestCase):
    def test_known_diagnostics(self):
        result = calibration_diagnostics([pair("a", 1.0, 1.2), pair("b", 2.0, 2.1)])
        self.assertAlmostEqual(result["mean_bias"], 0.15)
        self.assertAlmostEqual(result["mae"], 0.15)
        self.assertAlmostEqual(result["rmse"], ((0.2**2 + 0.1**2) / 2) ** 0.5)

    def test_requires_two_pairs(self):
        self.assertTrue(validate_pairs([pair("a", 1, 1)]))
        with self.assertRaises(ValueError):
            calibration_diagnostics([pair("a", 1, 1)])

    def test_rejects_mixed_observables(self):
        values = [pair("a", 1, 1), pair("b", 2, 2, observable="step_size")]
        self.assertTrue(any("observable" in e for e in validate_pairs(values)))

    def test_rejects_negative_uncertainty(self):
        values = [pair("a", 1, 1), pair("b", 2, 2, observed_sigma=-0.1)]
        self.assertTrue(any("negative:observed_sigma" in e for e in validate_pairs(values)))

    def test_uncertainty_diagnostics_are_missing_if_both_zero(self):
        values = [pair("a", 1, 1, observed_sigma=0, predicted_sigma=0),
                  pair("b", 2, 2, observed_sigma=0, predicted_sigma=0)]
        result = calibration_diagnostics(values)
        self.assertIsNone(result["mean_standardized_residual"])
        self.assertIsNone(result["within_combined_1sigma_fraction"])

    def test_calibration_is_scoped_to_one_comparability_group(self):
        values = [pair("a", 1, 1), pair("b", 2, 2, comparability_group="different")]
        self.assertTrue(any("comparability_group" in e for e in validate_pairs(values)))


if __name__ == "__main__":
    unittest.main()
