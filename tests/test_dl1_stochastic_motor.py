"""DL1.32 stochastic stepping model tests."""
import unittest

from tools.dl1_stochastic_motor import simulate_motor


class StochasticMotorTests(unittest.TestCase):
    def test_seeded_run_is_reproducible(self):
        a = simulate_motor(duration_s=2, seed=42)
        b = simulate_motor(duration_s=2, seed=42)
        self.assertEqual(a, b)

    def test_zero_duration_has_no_events(self):
        r = simulate_motor(duration_s=0)
        self.assertEqual(r["event_count"], 0)
        self.assertEqual(r["net_displacement_nm"], 0)

    def test_zero_step_rates_prevent_movement(self):
        r = simulate_motor(duration_s=10, forward_rate_s=0,
                           backward_rate_s=0, detach_rate_s=0)
        self.assertEqual(r["forward_steps"], 0)
        self.assertEqual(r["backward_steps"], 0)

    def test_atp_count_matches_step_events(self):
        r = simulate_motor(duration_s=10, seed=8)
        self.assertEqual(r["atp_used_model_count"],
                         r["forward_steps"] + r["backward_steps"])

    def test_detached_motor_can_reattach(self):
        r = simulate_motor(duration_s=5, initially_attached=False,
                           attach_rate_s=100, detach_rate_s=0, seed=4)
        self.assertGreater(r["attachment_events"], 0)

    def test_zero_atp_suppresses_atp_gated_stepping(self):
        r = simulate_motor(duration_s=10, atp_uM=0, attach_rate_s=0,
                           detach_rate_s=0)
        self.assertEqual(r["forward_steps"] + r["backward_steps"], 0)

    def test_invalid_parameters_rejected(self):
        with self.assertRaises(ValueError):
            simulate_motor(duration_s=-1)
        with self.assertRaises(ValueError):
            simulate_motor(duration_s=1, step_nm=0)
        with self.assertRaises(ValueError):
            simulate_motor(duration_s=1, seed=True)

    def test_load_reduces_forward_and_increases_backward_rate(self):
        zero = simulate_motor(duration_s=0, load_pN=0)
        loaded = simulate_motor(duration_s=0, load_pN=2)
        self.assertLess(loaded["effective_forward_rate_s"],
                        zero["effective_forward_rate_s"])
        self.assertGreater(loaded["effective_backward_rate_s"],
                           zero["effective_backward_rate_s"])

    def test_displacement_matches_step_counts(self):
        r = simulate_motor(duration_s=5, seed=17)
        expected = 8 * (r["forward_steps"] - r["backward_steps"])
        self.assertEqual(r["net_displacement_nm"], expected)


if __name__ == "__main__":
    unittest.main()
