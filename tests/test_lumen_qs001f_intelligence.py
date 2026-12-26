import unittest
from tools.lumen_qs001f_intelligence import analyze_photon_signatures


def event(t, wavelength=500.0, x=1.0, y=2.0):
    return {"time_s": t, "wavelength_nm": wavelength, "x_px": x, "y_px": y}


class PhotonIntelligenceTests(unittest.TestCase):
    def test_builds_signature_and_conserves_histogram_counts(self):
        rows = [event(0.0), event(0.2, 510.0, 2.0, 3.0), event(0.4, 520.0, 3.0, 4.0)]
        result = analyze_photon_signatures(rows, time_bins=4, wavelength_bins=4, spatial_bins=4)
        sig = result["signature"]
        self.assertEqual(result["event_count"], 3)
        self.assertEqual(sum(sig["temporal_histogram"]), 3)
        self.assertEqual(sum(sig["wavelength_histogram"]), 3)
        self.assertEqual(sum(sig["spatial_x_histogram"]), 3)
        self.assertEqual(sum(sig["spatial_y_histogram"]), 3)

    def test_pair_delay_histogram_counts_close_pairs(self):
        result = analyze_photon_signatures([event(0), event(0.1), event(2)], correlation_window_s=0.2)
        self.assertEqual(result["temporal_correlation"]["pairs_within_window"], 1)
        self.assertEqual(sum(result["temporal_correlation"]["pair_delay_histogram"]), 1)

    def test_spatial_centroid_and_covariance(self):
        result = analyze_photon_signatures([event(1, x=0, y=0), event(2, x=2, y=4)])
        self.assertEqual(result["spatial_reconstruction"]["centroid"], {"x_px": 1.0, "y_px": 2.0})
        self.assertEqual(result["spatial_reconstruction"]["population_covariance"]["xy_px2"], 2.0)

    def test_reference_similarity_is_one_for_same_signature(self):
        rows = [event(0), event(1, 510, 2, 3)]
        base = analyze_photon_signatures(rows)
        compared = analyze_photon_signatures(rows, reference_signature=base["signature"])
        self.assertAlmostEqual(compared["reference_comparison"]["cosine_similarity"], 1.0)

    def test_rejects_pair_limit_exceeded(self):
        with self.assertRaises(ValueError):
            analyze_photon_signatures([event(0), event(1), event(2)], max_pair_comparisons=2)

    def test_rejects_bad_reference_length(self):
        with self.assertRaises(ValueError):
            analyze_photon_signatures([event(0)], reference_signature={"normalized_vector": [1.0]})

    def test_rejects_empty_events(self):
        with self.assertRaises(ValueError):
            analyze_photon_signatures([])


if __name__ == "__main__":
    unittest.main()
