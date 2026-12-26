import unittest
from tools.lumen_qs001f_calibration import fit_linear_calibration, estimate_sample_concentration


class CalibrationTests(unittest.TestCase):
    def setUp(self):
        self.standards = [
            {"concentration": 0, "detected_counts": 10, "exposure_s": 1},
            {"concentration": 0, "detected_counts": 11, "exposure_s": 1},
            {"concentration": 0, "detected_counts": 9, "exposure_s": 1},
            {"concentration": 1, "detected_counts": 20, "exposure_s": 1},
            {"concentration": 1, "detected_counts": 21, "exposure_s": 1},
            {"concentration": 2, "detected_counts": 30, "exposure_s": 1},
            {"concentration": 2, "detected_counts": 31, "exposure_s": 1},
            {"concentration": 3, "detected_counts": 40, "exposure_s": 1},
            {"concentration": 3, "detected_counts": 41, "exposure_s": 1},
        ]

    def test_fit_returns_positive_slope_and_limits(self):
        result = fit_linear_calibration(self.standards)
        self.assertGreater(result["fit"]["slope"], 0)
        self.assertGreaterEqual(result["estimated_limits"]["loq_concentration"],
                                result["estimated_limits"]["lod_concentration"])

    def test_sample_estimate_and_interval(self):
        fit = fit_linear_calibration(self.standards)
        result = estimate_sample_concentration(fit, detected_counts=25, exposure_s=1)
        self.assertGreater(result["estimated_concentration"], 0)
        self.assertEqual(len(result["approximate_95_percent_interval"]), 2)

    def test_requires_three_blanks(self):
        with self.assertRaises(ValueError):
            fit_linear_calibration(self.standards[3:])

    def test_requires_three_positive_levels(self):
        bad = [r for r in self.standards if r["concentration"] in (0, 1, 2)]
        with self.assertRaises(ValueError):
            fit_linear_calibration(bad)

    def test_rejects_nonpositive_slope(self):
        bad = [
            {"concentration": 0, "detected_counts": 30, "exposure_s": 1},
            {"concentration": 0, "detected_counts": 31, "exposure_s": 1},
            {"concentration": 0, "detected_counts": 29, "exposure_s": 1},
            {"concentration": 1, "detected_counts": 20, "exposure_s": 1},
            {"concentration": 2, "detected_counts": 10, "exposure_s": 1},
            {"concentration": 3, "detected_counts": 5, "exposure_s": 1},
        ]
        with self.assertRaises(ValueError):
            fit_linear_calibration(bad)

    def test_rejects_invalid_sample_count(self):
        fit = fit_linear_calibration(self.standards)
        with self.assertRaises(ValueError):
            estimate_sample_concentration(fit, detected_counts=-1, exposure_s=1)


if __name__ == "__main__":
    unittest.main()
