import io
import unittest

from tools.lumen_qs001f_instrument import (
    EventBatchAdapter, calibrate_wavelengths, correct_nonparalyzable_dead_time,
    load_events, subtract_background, synchronize_timestamps, validate_events,
)


EVENTS = [
    {"time_s": 1.0, "wavelength_nm": 500.0, "x_px": 2, "y_px": 3, "channel": 0},
    {"time_s": 2.0, "wavelength_nm": 501.0, "x_px": 4, "y_px": 5, "channel": 0},
]


class InstrumentIntegrationTests(unittest.TestCase):
    def test_csv_import(self):
        data = "time_s,wavelength_nm,x_px,y_px,channel\n1,500,2,3,0\n2,501,4,5,0\n"
        rows = load_events(io.StringIO(data), format="csv")
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["wavelength_nm"], 500.0)

    def test_json_import(self):
        data = '[{"time_s":1,"wavelength_nm":500,"x_px":2,"y_px":3}]'
        rows = load_events(io.StringIO(data), format="json")
        self.assertEqual(rows[0]["time_s"], 1.0)

    def test_jsonl_import(self):
        data = '{"time_s":1,"wavelength_nm":500,"x_px":2,"y_px":3}\n'
        rows = load_events(io.StringIO(data), format="jsonl")
        self.assertEqual(len(rows), 1)

    def test_rejects_missing_or_nonfinite_fields(self):
        with self.assertRaises(ValueError):
            validate_events([{"time_s": 1, "wavelength_nm": 500, "x_px": 1}])
        bad = [dict(EVENTS[0], time_s=float("nan"))]
        with self.assertRaises(ValueError):
            validate_events(bad)

    def test_unsynchronized_clock_is_explicit(self):
        result = synchronize_timestamps(EVENTS)
        self.assertEqual(result["clock_status"], "unsynchronized")
        self.assertIsNone(result["clock_mapping"])

    def test_explicit_timestamp_mapping(self):
        result = synchronize_timestamps(EVENTS, offset_s=0.25, scale=1.0001,
                                        sync_metadata={"method": "external_sync_markers"})
        self.assertAlmostEqual(result["events"][0]["time_s"], 1.2501)
        self.assertEqual(result["events"][0]["time_s_raw"], 1.0)

    def test_wavelength_polynomial(self):
        result = calibrate_wavelengths(EVENTS, [1.0, 1.01], raw_range_nm=(490, 510))
        self.assertAlmostEqual(result["events"][0]["wavelength_nm"], 506.0)
        self.assertEqual(result["events"][0]["wavelength_nm_raw"], 500.0)

    def test_wavelength_rejects_nonmonotonic_curve(self):
        with self.assertRaises(ValueError):
            calibrate_wavelengths(EVENTS, [510000.0, -2000.0, 1.0],
                                  raw_range_nm=(490, 510))

    def test_background_subtraction_preserves_negative_result(self):
        result = subtract_background(5, 1, 10, 1, settings_match=True)
        self.assertEqual(result["background_subtracted_rate_counts_per_s"], -5)
        self.assertEqual(result["raw_sample_counts"], 5)

    def test_background_requires_matched_settings(self):
        with self.assertRaises(ValueError):
            subtract_background(10, 1, 2, 1, settings_match=False)

    def test_nonparalyzable_dead_time_correction(self):
        result = correct_nonparalyzable_dead_time(10, 1, 0.01)
        self.assertAlmostEqual(result["corrected_rate_counts_per_s"], 10 / 0.9)

    def test_dead_time_rejects_saturation_region(self):
        with self.assertRaises(ValueError):
            correct_nonparalyzable_dead_time(100, 1, 0.01)

    def test_batch_adapter(self):
        batches = list(EventBatchAdapter().iter_batches([EVENTS[:1], EVENTS[1:]]))
        self.assertEqual([b["batch_index"] for b in batches], [0, 1])


if __name__ == "__main__":
    unittest.main()
