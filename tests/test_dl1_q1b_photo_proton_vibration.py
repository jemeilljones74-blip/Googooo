"""Tests for LUMEN-DL1 Q1B-02 coupled photo-nuclear model."""
import pytest
from tools.dl1_q1b_photo_proton_vibration import simulate_photo_proton_vibration

def test_zero_field_preserves_ground_surface_population():
    result = simulate_photo_proton_vibration(
        field_amplitude=0.0, duration=0.01, dt=0.0001, n_q=9, n_Q=9)
    obs = result["observables"]
    assert obs["excited_population"] < 1e-10
    assert abs(obs["ground_population"] - 1.0) < 2e-5

def test_optical_pulse_populates_excited_surface():
    result = simulate_photo_proton_vibration(
        field_amplitude=0.8, dipole=0.8, laser_frequency=1.0,
        pulse_center=0.01, pulse_width=0.02, duration=0.03,
        dt=0.0001, n_q=9, n_Q=9)
    assert result["observables"]["excited_population"] > 1e-8

def test_total_norm_is_reported_and_bounded_for_short_run():
    result = simulate_photo_proton_vibration(
        duration=0.005, dt=0.0001, n_q=9, n_Q=9)
    assert abs(result["observables"]["norm_drift"]) < 2e-5

def test_left_right_probability_partitions_total_probability():
    obs = simulate_photo_proton_vibration(
        duration=0.005, dt=0.0001, n_q=9, n_Q=9)["observables"]
    assert abs(obs["left_probability"] + obs["right_probability"] - 1.0) < 2e-5

def test_under_resolved_carrier_is_rejected():
    with pytest.raises(ValueError, match="too large"):
        simulate_photo_proton_vibration(laser_frequency=10.0, dt=0.02)

def test_invalid_dipole_is_rejected():
    with pytest.raises(ValueError, match="finite and real"):
        simulate_photo_proton_vibration(dipole=float("nan"))
