import numpy as np
import pytest

from lumencad.sonar import analyze_pulse_echo, build_c_scan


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


import json


def test_c_scan_builds_measured_position_map_without_interpolation(tmp_path):
    first = np.zeros(1200)
    first[500:503] = [0.6, 1.0, 0.4]
    second = np.zeros(1200)
    second[700:703] = [0.6, 1.0, 0.4]
    np.save(tmp_path / "a.npy", first)
    np.save(tmp_path / "b.npy", second)
    manifest = {
        "coordinate_units": "mm",
        "scans": [
            {"file": "a.npy", "x": 0, "y": 0},
            {"file": "b.npy", "x": 25, "y": 0},
        ],
    }
    manifest_path = tmp_path / "scans.json"
    manifest_path.write_text(json.dumps(manifest))
    report = build_c_scan(
        manifest_path, tmp_path / "out",
        sample_rate_hz=1_000_000, sound_velocity_m_s=4_000,
        threshold_fraction=0.5,
    )
    assert report["scan_count"] == 2
    assert report["points"][0]["candidate_depth_m"] == pytest.approx(1.0)
    assert report["points"][1]["candidate_depth_m"] == pytest.approx(1.4)
    csv_text = (tmp_path / "out" / "c_scan_points.csv").read_text()
    assert "25.0" in csv_text
    assert len(report["points"]) == 2


def test_c_scan_rejects_missing_coordinate_units(tmp_path):
    wave = np.zeros(100)
    wave[50] = 1
    np.save(tmp_path / "a.npy", wave)
    manifest_path = tmp_path / "scans.json"
    manifest_path.write_text(json.dumps({"scans": [{"file": "a.npy", "x": 0, "y": 0}]}))
    with pytest.raises(ValueError, match="coordinate_units"):
        build_c_scan(manifest_path, tmp_path / "out", 1_000_000, 4_000)


def test_c_scan_rejects_inconsistent_acquisition_lengths(tmp_path):
    a = np.zeros(100)
    b = np.zeros(101)
    a[50] = 1
    b[50] = 1
    np.save(tmp_path / "a.npy", a)
    np.save(tmp_path / "b.npy", b)
    manifest_path = tmp_path / "scans.json"
    manifest_path.write_text(json.dumps({
        "coordinate_units": "m",
        "scans": [{"file": "a.npy", "x": 0, "y": 0}, {"file": "b.npy", "x": 1, "y": 0}],
    }))
    with pytest.raises(ValueError, match="same sample count"):
        build_c_scan(manifest_path, tmp_path / "out", 1_000_000, 4_000)
