from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np


def analyze_pulse_echo(
    waveform_path: str | Path,
    output_dir: str | Path,
    sample_rate_hz: float,
    sound_velocity_m_s: float,
    *,
    coupling_delay_s: float = 0.0,
    blanking_time_s: float = 0.0,
    threshold_fraction: float = 0.2,
    sample_time_uncertainty_s: float = 0.0,
    velocity_uncertainty_m_s: float = 0.0,
) -> dict:
    """Identify a candidate pulse-echo arrival in a recorded NumPy A-scan.

    This is signal screening, not a validated flaw detector. The caller must
    establish waveform format, material velocity, timing calibration, probe
    configuration, and inspection procedure.
    """
    source = Path(waveform_path).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    values = {
        "sample_rate_hz": sample_rate_hz,
        "sound_velocity_m_s": sound_velocity_m_s,
        "coupling_delay_s": coupling_delay_s,
        "blanking_time_s": blanking_time_s,
        "threshold_fraction": threshold_fraction,
        "sample_time_uncertainty_s": sample_time_uncertainty_s,
        "velocity_uncertainty_m_s": velocity_uncertainty_m_s,
    }
    if not all(np.isfinite(v) for v in values.values()):
        raise ValueError("All timing, velocity, threshold, and uncertainty inputs must be finite.")
    if sample_rate_hz <= 0 or sound_velocity_m_s <= 0:
        raise ValueError("sample_rate_hz and sound_velocity_m_s must be positive.")
    if coupling_delay_s < 0 or blanking_time_s < 0:
        raise ValueError("coupling_delay_s and blanking_time_s cannot be negative.")
    if not 0 < threshold_fraction <= 1:
        raise ValueError("threshold_fraction must be in (0, 1].")
    if sample_time_uncertainty_s < 0 or velocity_uncertainty_m_s < 0:
        raise ValueError("Uncertainties cannot be negative.")

    try:
        waveform = np.load(source, allow_pickle=False)
    except Exception as exc:
        raise ValueError("Waveform must be a readable NumPy .npy array.") from exc
    waveform = np.asarray(waveform, dtype=np.float64).squeeze()
    if waveform.ndim != 1 or waveform.size < 4 or not np.isfinite(waveform).all():
        raise ValueError("Waveform must be a finite one-dimensional array with at least four samples.")
    envelope = np.abs(waveform)
    peak = float(envelope.max())
    if peak <= 0:
        raise ValueError("Waveform contains no non-zero signal.")
    start = int(np.ceil(blanking_time_s * sample_rate_hz))
    if start >= envelope.size:
        raise ValueError("blanking_time_s excludes the entire waveform.")
    gate = envelope[start:]
    threshold = threshold_fraction * peak
    hits = np.flatnonzero(gate >= threshold)
    if hits.size == 0:
        raise ValueError("No candidate echo crossed the requested amplitude threshold.")
    index = start + int(hits[0])
    measured_time_s = index / sample_rate_hz
    corrected_time_s = measured_time_s - coupling_delay_s
    if corrected_time_s <= 0:
        raise ValueError("Candidate arrival is not after the calibrated coupling delay.")
    depth_m = sound_velocity_m_s * corrected_time_s / 2.0
    depth_uncertainty_m = 0.5 * float(np.sqrt(
        (corrected_time_s * velocity_uncertainty_m_s) ** 2
        + (sound_velocity_m_s * sample_time_uncertainty_s) ** 2
    ))
    report = {
        "source_file": source.name,
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "method": "first_absolute_amplitude_threshold_crossing",
        "candidate_echo_sample_index": index,
        "sample_rate_hz": float(sample_rate_hz),
        "measured_arrival_time_s": measured_time_s,
        "coupling_delay_s": float(coupling_delay_s),
        "corrected_round_trip_time_s": corrected_time_s,
        "sound_velocity_m_s": float(sound_velocity_m_s),
        "candidate_reflector_depth_m": depth_m,
        "propagated_depth_uncertainty_m": depth_uncertainty_m,
        "uncertainty_inputs": {
            "sample_time_uncertainty_s": float(sample_time_uncertainty_s),
            "velocity_uncertainty_m_s": float(velocity_uncertainty_m_s),
        },
        "threshold_fraction_of_global_peak": float(threshold_fraction),
        "status": "candidate_echo_requires_qualified_inspection_review",
        "limitations": [
            "Amplitude thresholding does not distinguish the intended reflector from noise, ringing, mode conversion, or earlier interfaces.",
            "Depth assumes a valid pulse-echo path and the supplied material sound velocity.",
            "Anisotropy, temperature, coupling, geometry, attenuation, and probe calibration can affect interpretation.",
            "This report does not detect or size cracks and does not assess structural adequacy.",
        ],
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / "acoustic_echo_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def build_c_scan(
    scan_manifest_path: str | Path,
    output_dir: str | Path,
    sample_rate_hz: float,
    sound_velocity_m_s: float,
    *,
    coupling_delay_s: float = 0.0,
    blanking_time_s: float = 0.0,
    threshold_fraction: float = 0.2,
) -> dict:
    """Build a coordinate-tagged C-scan point map from a JSON list of A-scans.

    Manifest schema: {"coordinate_units":"m","scans":[
      {"file":"scan_001.npy","x":0.0,"y":0.0}, ...]}
    Coordinates are measured probe positions; no interpolation is performed.
    """
    manifest_path = Path(scan_manifest_path).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    if not manifest_path.is_file():
        raise FileNotFoundError(manifest_path)
    if not np.isfinite(sample_rate_hz) or sample_rate_hz <= 0:
        raise ValueError("sample_rate_hz must be finite and positive.")
    if not np.isfinite(sound_velocity_m_s) or sound_velocity_m_s <= 0:
        raise ValueError("sound_velocity_m_s must be finite and positive.")
    if not np.isfinite(coupling_delay_s) or coupling_delay_s < 0:
        raise ValueError("coupling_delay_s must be finite and non-negative.")
    if not np.isfinite(blanking_time_s) or blanking_time_s < 0:
        raise ValueError("blanking_time_s must be finite and non-negative.")
    if not np.isfinite(threshold_fraction) or not 0 < threshold_fraction <= 1:
        raise ValueError("threshold_fraction must be in (0, 1].")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("Scan manifest must be valid readable JSON.") from exc
    if manifest.get("coordinate_units") not in {"m", "mm"}:
        raise ValueError("coordinate_units must explicitly be 'm' or 'mm'.")
    scans = manifest.get("scans")
    if not isinstance(scans, list) or not scans:
        raise ValueError("Manifest must contain a non-empty scans list.")
    base = manifest_path.parent
    points = []
    hashes = []
    expected_length = None
    for number, entry in enumerate(scans):
        if not isinstance(entry, dict) or not isinstance(entry.get("file"), str):
            raise ValueError(f"Scan entry {number} must contain a file path.")
        try:
            x, y = float(entry["x"]), float(entry["y"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"Scan entry {number} must contain numeric x and y coordinates.") from exc
        if not np.isfinite(x) or not np.isfinite(y):
            raise ValueError(f"Scan entry {number} coordinates must be finite.")
        source = (base / entry["file"]).resolve()
        if not source.is_file():
            raise FileNotFoundError(source)
        try:
            wave = np.asarray(np.load(source, allow_pickle=False), dtype=np.float64).squeeze()
        except Exception as exc:
            raise ValueError(f"Invalid NumPy waveform for scan entry {number}.") from exc
        if wave.ndim != 1 or wave.size < 4 or not np.isfinite(wave).all():
            raise ValueError(f"Scan entry {number} must be a finite 1D waveform with at least four samples.")
        if expected_length is None:
            expected_length = wave.size
        elif wave.size != expected_length:
            raise ValueError("All A-scans must have the same sample count and acquisition window.")
        envelope = np.abs(wave)
        peak = float(envelope.max())
        if peak <= 0:
            raise ValueError(f"Scan entry {number} contains no signal.")
        start = int(np.ceil(blanking_time_s * sample_rate_hz))
        if start >= wave.size:
            raise ValueError("blanking_time_s excludes the entire waveform.")
        hits = np.flatnonzero(envelope[start:] >= threshold_fraction * peak)
        if not hits.size:
            raise ValueError(f"Scan entry {number} has no candidate threshold crossing.")
        index = start + int(hits[0])
        corrected = index / sample_rate_hz - coupling_delay_s
        if corrected <= 0:
            raise ValueError(f"Scan entry {number} arrival is not after coupling delay.")
        points.append({
            "scan_index": number,
            "x": x, "y": y,
            "coordinate_units": manifest["coordinate_units"],
            "peak_amplitude": peak,
            "candidate_echo_sample_index": index,
            "candidate_depth_m": sound_velocity_m_s * corrected / 2.0,
        })
        hashes.append({
            "file": str(source.relative_to(base)),
            "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        })
    out.mkdir(parents=True, exist_ok=True)
    csv_path = out / "c_scan_points.csv"
    import csv
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(points[0]))
        writer.writeheader()
        writer.writerows(points)
    report = {
        "method": "measured_position_A_scan_threshold_map",
        "scan_count": len(points),
        "coordinate_units": manifest["coordinate_units"],
        "sample_rate_hz": float(sample_rate_hz),
        "sound_velocity_m_s": float(sound_velocity_m_s),
        "coupling_delay_s": float(coupling_delay_s),
        "blanking_time_s": float(blanking_time_s),
        "threshold_fraction": float(threshold_fraction),
        "source_manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        "waveform_sources": hashes,
        "points": points,
        "outputs": ["c_scan_points.csv", "c_scan_report.json"],
        "status": "candidate_acoustic_map_requires_qualified_inspection_review",
        "limitations": [
            "No interpolation is performed; points represent measured probe positions only.",
            "Depth is conditional on a valid pulse-echo path and supplied calibrated material velocity.",
            "Threshold crossing is not validated echo classification or flaw sizing.",
            "Coordinate registration, probe footprint, scan pitch, coupling, and material anisotropy require separate validation.",
            "This map is not a structural assessment or construction approval.",
        ],
    }
    (out / "c_scan_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def export_c_scan_point_cloud(
    c_scan_report_path: str | Path,
    output_dir: str | Path,
) -> dict:
    """Export measured C-scan locations as an ASCII PLY point cloud.

    The scan plane is XY and candidate reflector depth is mapped to negative Z.
    Millimetre coordinates are converted to metres. No interpolation, meshing,
    surface fitting, or claim of volumetric reconstruction is performed.
    """
    report_path = Path(c_scan_report_path).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    if not report_path.is_file():
        raise FileNotFoundError(report_path)
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("C-scan report must be valid readable JSON.") from exc
    units = report.get("coordinate_units")
    if units not in {"m", "mm"}:
        raise ValueError("C-scan report must declare coordinate_units as 'm' or 'mm'.")
    points = report.get("points")
    if not isinstance(points, list) or not points:
        raise ValueError("C-scan report must contain a non-empty points list.")
    scale = 0.001 if units == "mm" else 1.0
    vertices = []
    for index, point in enumerate(points):
        if not isinstance(point, dict):
            raise ValueError(f"C-scan point {index} must be an object.")
        try:
            x = float(point["x"]) * scale
            y = float(point["y"]) * scale
            depth = float(point["candidate_depth_m"])
            amplitude = float(point["peak_amplitude"])
            scan_index = int(point["scan_index"])
        except (KeyError, TypeError, ValueError, OverflowError) as exc:
            raise ValueError(f"C-scan point {index} is missing valid coordinate/depth/amplitude fields.") from exc
        if not all(np.isfinite(v) for v in (x, y, depth, amplitude)) or depth < 0:
            raise ValueError(f"C-scan point {index} contains non-finite values or negative depth.")
        if scan_index < 0:
            raise ValueError(f"C-scan point {index} has a negative scan_index.")
        vertices.append((x, y, -depth, amplitude, depth, scan_index))

    out.mkdir(parents=True, exist_ok=True)
    ply_path = out / "acoustic_candidate_points.ply"
    with ply_path.open("w", encoding="ascii", newline="\\n") as handle:
        handle.write("ply\\nformat ascii 1.0\\n")
        handle.write(f"element vertex {len(vertices)}\\n")
        handle.write("property double x\\nproperty double y\\nproperty double z\\n")
        handle.write("property double peak_amplitude\\nproperty double candidate_depth_m\\n")
        handle.write("property int scan_index\\nend_header\\n")
        for x, y, z, amplitude, depth, scan_index in vertices:
            handle.write(f"{x:.12g} {y:.12g} {z:.12g} {amplitude:.12g} {depth:.12g} {scan_index}\\n")
    csv_path = out / "acoustic_candidate_points.csv"
    import csv
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["x_m", "y_m", "z_m", "peak_amplitude", "candidate_depth_m", "scan_index"])
        writer.writerows(vertices)
    result = {
        "method": "measured_C_scan_candidate_point_export",
        "coordinate_frame": {"x": "scan horizontal", "y": "scan vertical", "z": "negative candidate reflector depth"},
        "output_coordinate_units": "m",
        "input_coordinate_units": units,
        "point_count": len(vertices),
        "source_report": report_path.name,
        "source_report_sha256": hashlib.sha256(report_path.read_bytes()).hexdigest(),
        "outputs": ["acoustic_candidate_points.ply", "acoustic_candidate_points.csv"],
        "status": "candidate_points_only_not_a_surface_or_structural_model",
        "limitations": [
            "Each vertex corresponds to one measured A-scan position; no interpolation is performed.",
            "Z is the negative threshold-derived candidate depth, conditional on calibrated pulse-echo assumptions.",
            "The point cloud is not a volumetric reconstruction, defect boundary, mesh, or structural assessment.",
            "Coordinate-frame registration to camera, LiDAR, CAD, or building coordinates is not included.",
        ],
    }
    (out / "acoustic_point_cloud_report.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result
