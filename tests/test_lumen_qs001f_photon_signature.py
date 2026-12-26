import unittest

from tools.lumen_qs001f_photon_signature import analyze_photon_events


class PhotonSignatureTests(unittest.TestCase):
    def setUp(self):
        self.events = [
            {"time_s": 0.001, "wavelength_nm": 520.2, "x_px": 10.2, "y_px": 4.8},
            {"time_s": 0.002, "wavelength_nm": 520.8, "x_px": 10.7, "y_px": 4.1},
            {"time_s": 0.004, "wavelength_nm": 610.1, "x_px": 12.1, "y_px": 8.2},
        ]

    def test_event_count_and_mean_wavelength(self):
        result = analyze_photon_events(self.events)
        self.assertEqual(result["event_count"], 3)
        self.assertAlmostEqual(
            result["observables"]["mean_detected_wavelength_nm"],
            (520.2 + 520.8 + 610.1) / 3,
        )

    def test_histograms_conserve_event_count(self):
        result = analyze_photon_events(self.events)
        obs = result["observables"]
        for name in ("time_histogram", "spectrum_histogram", "spatial_map", "joint_signature"):
            self.assertEqual(sum(row["count"] for row in obs[name]), 3)

    def test_binning_is_deterministic(self):
        a = analyze_photon_events(self.events, time_bin_s=0.002, wavelength_bin_nm=10, spatial_bin_px=2)
        b = analyze_photon_events(self.events, time_bin_s=0.002, wavelength_bin_nm=10, spatial_bin_px=2)
        self.assertEqual(a["observables"], b["observables"])

    def test_calibration_flags_are_explicit(self):
        result = analyze_photon_events(
            self.events,
            calibration={"wavelength_calibrated": True, "spatial_scale_calibrated": True},
        )
        status = result["measurement_status"]
        self.assertTrue(status["wavelength_calibration_verified"])
        self.assertTrue(status["spatial_scale_calibrated"])
        self.assertFalse(status["absolute_quantity_estimate_available"])

    def test_empty_events_rejected(self):
        with self.assertRaises(ValueError):
            analyze_photon_events([])

    def test_missing_fields_rejected(self):
        with self.assertRaises(ValueError):
            analyze_photon_events([{"time_s": 0.0}])

    def test_nonfinite_and_negative_values_rejected(self):
        bad = dict(self.events[0], wavelength_nm=float("nan"))
        with self.assertRaises(ValueError):
            analyze_photon_events([bad])
        bad_time = dict(self.events[0], time_s=-0.1)
        with self.assertRaises(ValueError):
            analyze_photon_events([bad_time])

    def test_invalid_bin_width_rejected(self):
        with self.assertRaises(ValueError):
            analyze_photon_events(self.events, time_bin_s=0)


if __name__ == "__main__":
    unittest.main()
