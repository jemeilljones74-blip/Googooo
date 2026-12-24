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
