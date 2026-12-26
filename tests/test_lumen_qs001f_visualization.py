import unittest
from tools.lumen_qs001f_photon_signature import analyze_photon_events
from tools.lumen_qs001f_visualization import build_photon_visualization


class PhotonVisualizationTests(unittest.TestCase):
    def setUp(self):
        self.analysis = analyze_photon_events([
            {"time_s": 0.001, "wavelength_nm": 520.2, "x_px": 10.2, "y_px": 4.8},
            {"time_s": 0.002, "wavelength_nm": 520.8, "x_px": 10.7, "y_px": 4.1},
            {"time_s": 0.004, "wavelength_nm": 610.1, "x_px": 12.1, "y_px": 8.2},
        ])

    def test_returns_four_visual_panels(self):
        result = build_photon_visualization(self.analysis)
        self.assertEqual(set(result["panels"]), {
            "temporal_trace", "spectrum", "spatial_map", "joint_signature"
        })

    def test_panel_counts_match_source_events(self):
        result = build_photon_visualization(self.analysis)
        self.assertEqual(result["event_count"], 3)
        self.assertEqual(sum(p["series"][0]["y"] for p in [result["panels"]["temporal_trace"]]), 1)
        self.assertEqual(sum(r["count"] for r in result["panels"]["joint_signature"]["rows"]), 3)

    def test_pixel_scale_is_not_invented(self):
        result = build_photon_visualization(self.analysis)
        self.assertIn("pixel coordinates", result["panels"]["spatial_map"]["coordinate_status"])

    def test_rejects_foreign_or_malformed_analysis(self):
        with self.assertRaises(ValueError):
            build_photon_visualization({"software": "other"})
        bad = dict(self.analysis)
        bad["event_count"] = 4
        with self.assertRaises(ValueError):
            build_photon_visualization(bad)


if __name__ == "__main__":
    unittest.main()
