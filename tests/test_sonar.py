import numpy as np
import pytest

from lumencad.sonar import analyze_pulse_echo


def test_pulse_echo_depth_from_known_synthetic_arrival(tmp_path):
    waveform = np.zeros(2000, dtype=float)
    waveform[1000:1005] = [0.3, 0.8, 1.0, 0.7, 0.2]
    path = tmp_path / "ascan.npy"
    np.save(path, waveform)
    result = analyze_pulse_echo(
        path, tmp_path / "out", sample_rate_hz=1_000_000,
        sound_velocity_m_s=4_000, threshold_fraction=0.5,
    )
    assert result["candidate_echo_sample_index"] == 1001
    assert result["candidate_reflector_depth_m"] == pytest.approx(2.002)


def test_pulse_echo_requires_positive_velocity(tmp_path):
    path = tmp_path / "ascan.npy"
    np.save(path, np.ones(100))
    with pytest.raises(ValueError, match="positive"):
        analyze_pulse_echo(path, tmp_path / "out", 1_000_000, 0)


def test_pulse_echo_rejects_invalid_waveform_shape(tmp_path):
    path = tmp_path / "ascan.npy"
    np.save(path, np.ones((10, 10)))
    with pytest.raises(ValueError, match="one-dimensional"):
        analyze_pulse_echo(path, tmp_path / "out", 1_000_000, 4_000)


def test_pulse_echo_applies_coupling_delay_and_propagates_uncertainty(tmp_path):
    waveform = np.zeros(3000, dtype=float)
    waveform[1500:1504] = [0.6, 1.0, 0.8, 0.2]
    path = tmp_path / "ascan.npy"
    np.save(path, waveform)
    result = analyze_pulse_echo(
        path, tmp_path / "out", sample_rate_hz=1_000_000,
        sound_velocity_m_s=4_000, coupling_delay_s=0.0005,
        sample_time_uncertainty_s=1e-6,
        velocity_uncertainty_m_s=20,
        threshold_fraction=0.5,
    )
    corrected = 0.0015 - 0.0005
    expected_uncertainty = 0.5 * np.sqrt((corrected * 20) ** 2 + (4000 * 1e-6) ** 2)
    assert result["candidate_echo_sample_index"] == 1500
    assert result["corrected_round_trip_time_s"] == pytest.approx(corrected)
    assert result["candidate_reflector_depth_m"] == pytest.approx(2.0)
    assert result["propagated_depth_uncertainty_m"] == pytest.approx(expected_uncertainty)


def test_pulse_echo_blanking_skips_early_interface(tmp_path):
    waveform = np.zeros(2500, dtype=float)
    waveform[100:105] = [0.5, 1.0, 0.8, 0.4, 0.1]
    waveform[1200:1205] = [0.5, 1.0, 0.8, 0.4, 0.1]
    path = tmp_path / "ascan.npy"
    np.save(path, waveform)
    result = analyze_pulse_echo(
        path, tmp_path / "out", sample_rate_hz=1_000_000,
        sound_velocity_m_s=4_000, blanking_time_s=0.001,
        threshold_fraction=0.5,
    )
    assert result["candidate_echo_sample_index"] == 1200


def test_pulse_echo_rejects_no_threshold_crossing_after_blanking(tmp_path):
    waveform = np.zeros(1000, dtype=float)
    waveform[10] = 1.0
    path = tmp_path / "ascan.npy"
    np.save(path, waveform)
    with pytest.raises(ValueError, match="threshold"):
        analyze_pulse_echo(
            path, tmp_path / "out", sample_rate_hz=1_000_000,
            sound_velocity_m_s=4_000, blanking_time_s=0.0001,
        )
