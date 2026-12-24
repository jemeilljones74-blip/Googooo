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
