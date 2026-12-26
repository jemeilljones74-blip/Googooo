"""LUMEN QS-001F photon-event signature analyzer.

Consumes timestamped detector events and produces reproducible spectral,
temporal, and spatial summaries. This is software-side analysis; it does not
control a detector or infer sample concentration without a calibration model.
"""
from __future__ import annotations

import math
from collections import Counter
from typing import Iterable, Mapping, Any


def _number(name: str, value: Any, *, minimum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite")
    if minimum is not None and result < minimum:
        raise ValueError(f"{name} must be >= {minimum}")
    return result


def analyze_photon_events(
    events: Iterable[Mapping[str, Any]],
    *,
    time_bin_s: float = 0.001,
    wavelength_bin_nm: float = 1.0,
    spatial_bin_px: float = 1.0,
    calibration: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Analyze event records with time_s, wavelength_nm, x_px, and y_px.

    Coordinates are detector/image pixels. Time is relative to the acquisition
    start. Wavelength is the detector-reported wavelength in nm. Binning uses
    floor(value / bin_width), with bins represented by their lower edge.
    """
    time_bin_s = _number("time_bin_s", time_bin_s, minimum=1e-15)
    wavelength_bin_nm = _number("wavelength_bin_nm", wavelength_bin_nm, minimum=1e-12)
    spatial_bin_px = _number("spatial_bin_px", spatial_bin_px, minimum=1e-12)
    if calibration is not None and not isinstance(calibration, Mapping):
        raise ValueError("calibration must be a mapping when supplied")

    normalized = []
    for index, event in enumerate(events):
        if not isinstance(event, Mapping):
            raise ValueError(f"event {index} must be a mapping")
        missing = [key for key in ("time_s", "wavelength_nm", "x_px", "y_px") if key not in event]
        if missing:
            raise ValueError(f"event {index} missing fields: {', '.join(missing)}")
        t = _number(f"event {index} time_s", event["time_s"], minimum=0.0)
        wavelength = _number(f"event {index} wavelength_nm", event["wavelength_nm"], minimum=1e-12)
        x = _number(f"event {index} x_px", event["x_px"])
        y = _number(f"event {index} y_px", event["y_px"])
        normalized.append((t, wavelength, x, y))

    if not normalized:
        raise ValueError("at least one photon event is required")

    t0 = min(row[0] for row in normalized)
    t1 = max(row[0] for row in normalized)
    time_counts: Counter[float] = Counter()
    spectral_counts: Counter[float] = Counter()
    spatial_counts: Counter[tuple[float, float]] = Counter()
    joint_counts: Counter[tuple[float, float, float, float]] = Counter()
    wavelength_sum = 0.0

    for t, wavelength, x, y in normalized:
        tb = math.floor((t - t0) / time_bin_s) * time_bin_s
        wb = math.floor(wavelength / wavelength_bin_nm) * wavelength_bin_nm
        xb = math.floor(x / spatial_bin_px) * spatial_bin_px
        yb = math.floor(y / spatial_bin_px) * spatial_bin_px
        time_counts[tb] += 1
        spectral_counts[wb] += 1
        spatial_counts[(xb, yb)] += 1
        joint_counts[(tb, wb, xb, yb)] += 1
        wavelength_sum += wavelength

    def sorted_pairs(counter):
        return [{"bin": key, "count": counter[key]} for key in sorted(counter)]

    spatial = [
        {"x_bin_px": key[0], "y_bin_px": key[1], "count": spatial_counts[key]}
        for key in sorted(spatial_counts)
    ]
    joint = [
        {"time_bin_s": k[0], "wavelength_bin_nm": k[1],
         "x_bin_px": k[2], "y_bin_px": k[3], "count": joint_counts[k]}
        for k in sorted(joint_counts)
    ]
    return {
        "software": "LUMEN QS-001F",
        "analysis": "photon_signature_event_binning",
        "event_count": len(normalized),
        "acquisition": {
            "start_time_s": t0,
            "end_time_s": t1,
            "duration_s": t1 - t0,
            "time_bin_s": time_bin_s,
            "wavelength_bin_nm": wavelength_bin_nm,
            "spatial_bin_px": spatial_bin_px,
        },
        "observables": {
            "mean_detected_wavelength_nm": wavelength_sum / len(normalized),
            "time_histogram": sorted_pairs(time_counts),
            "spectrum_histogram": sorted_pairs(spectral_counts),
            "spatial_map": spatial,
            "joint_signature": joint,
        },
        "calibration": dict(calibration or {}),
        "measurement_status": {
            "detector_events_supplied": True,
            "wavelength_calibration_verified": bool(calibration and calibration.get("wavelength_calibrated", False)),
            "spatial_scale_calibrated": bool(calibration and calibration.get("spatial_scale_calibrated", False)),
            "absolute_quantity_estimate_available": False,
            "experimental_validation_performed": False,
        },
        "limitations": [
            "event records are assumed to be valid detector outputs",
            "no detector control, photon generation, or hardware timing is implemented",
            "no background subtraction, dead-time correction, or detector-efficiency correction",
            "no concentration or absolute molecule-count estimate without a validated sample-specific calibration",
            "spatial coordinates remain pixels unless a spatial calibration is supplied and validated",
        ],
    }
