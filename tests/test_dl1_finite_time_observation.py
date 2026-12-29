"""Tests for DL1.42 finite-exposure categorical observation."""
import unittest
from tools.dl1_finite_time_observation import CATEGORIES, observe_finite_exposure, state_category

class FiniteExposureTests(unittest.TestCase):
    def test_constant_state_full_occupancy(self):
        r = observe_finite_exposure(initial_state="S1", events=[], duration_s=1, frame_interval_s=.5, exposure_s=.25)
        self.assertEqual(r["frame_count"], 2)
        self.assertTrue(all(f["occupancy_fraction"]["FOOTHOLD_S1"] == 1 for f in r["frames"]))
    def test_transition_inside_exposure_integrates_both_states(self):
        r = observe_finite_exposure(initial_state="S1", events=[{"time_s":.25,"state_after":"B1_1"}],
            duration_s=.5, frame_interval_s=.5, exposure_s=.5)
        f = r["frames"][0]
        self.assertAlmostEqual(f["occupancy_s"]["FOOTHOLD_S1"], .25)
        self.assertAlmostEqual(f["occupancy_s"]["HYBRID_S1_2"], .25)
        self.assertAlmostEqual(sum(f["occupancy_fraction"].values()), 1)
    def test_exposure_integral_differs_from_point_sample(self):
        r = observe_finite_exposure(initial_state="S1", events=[{"time_s":.1,"state_after":"B2_2"}],
            duration_s=.2, frame_interval_s=.2, exposure_s=.2)
        self.assertEqual(r["frames"][0]["dominant_category"], "FOOTHOLD_S1")
        self.assertAlmostEqual(r["frames"][0]["occupancy_fraction"]["HYBRID_S2_1PRIME"], .5)
        self.assertAlmostEqual(r["frames"][0]["occupancy_fraction"]["FOOTHOLD_S1"], .5)
    def test_partial_final_window(self):
        r = observe_finite_exposure(initial_state="S2", events=[], duration_s=.6, frame_interval_s=.5, exposure_s=.4)
        self.assertEqual(r["frame_count"], 2)
        self.assertAlmostEqual(r["frames"][1]["exposure_s"], .1)
    def test_seeded_missing_and_confusion_replay(self):
        kw=dict(initial_state="S1",events=[],duration_s=1,frame_interval_s=.25,exposure_s=.2,
            missing_probability=.5,confusion_probability=.5,seed=19)
        self.assertEqual(observe_finite_exposure(**kw),observe_finite_exposure(**kw))
    def test_missing_probability_one(self):
        r=observe_finite_exposure(initial_state="S1",events=[],duration_s=.5,frame_interval_s=.25,
            exposure_s=.2,missing_probability=1)
        self.assertTrue(all(f["observed_category"] is None for f in r["frames"]))
    def test_confusion_never_returns_dominant(self):
        r=observe_finite_exposure(initial_state="S1",events=[],duration_s=.5,frame_interval_s=.25,
            exposure_s=.2,confusion_probability=1)
        self.assertTrue(all(f["observed_category"] in CATEGORIES and
            f["observed_category"] != f["dominant_category"] for f in r["frames"]))
    def test_invalid_exposure_and_probabilities(self):
        base=dict(initial_state="S1",events=[],duration_s=1,frame_interval_s=.5,exposure_s=.25)
        for change in ({"exposure_s":0},{"exposure_s":.6},{"missing_probability":1.1},{"confusion_probability":-.1}):
            with self.assertRaises(ValueError): observe_finite_exposure(**(base|change))
    def test_unordered_or_out_of_range_events_rejected(self):
        base=dict(initial_state="S1",duration_s=1,frame_interval_s=.5,exposure_s=.25)
        with self.assertRaises(ValueError):
            observe_finite_exposure(events=[{"time_s":.8,"state_after":"S2"},{"time_s":.2,"state_after":"S1"}],**base)
        with self.assertRaises(ValueError):
            observe_finite_exposure(events=[{"time_s":1.1,"state_after":"S2"}],**base)
    def test_hybrid_identity(self):
        self.assertEqual(state_category("B1_13"),"HYBRID_S1_2")
        self.assertEqual(state_category("B2_13"),"HYBRID_S2_1PRIME")

if __name__ == "__main__":
    unittest.main()
