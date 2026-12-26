"""LUMEN QS-001F.2 render-ready visualization data builder.

Produces chart/map series from analyze_photon_events output. It does not
render pixels itself; clients can render the returned schema using a chart
library or the LUMEN dashboard.
"""
from __future__ import annotations

import math
from typing import Any, Mapping


def build_photon_visualization(analysis: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(analysis, Mapping):
        raise ValueError("analysis must be a mapping")
    if analysis.get("software") != "LUMEN QS-001F":
        raise ValueError("analysis is not a LUMEN QS-001F result")
    obs = analysis.get("observables")
    if not isinstance(obs, Mapping):
        raise ValueError("analysis is missing observables")

    def rows(name: str, required: tuple[str, ...]):
        value = obs.get(name)
        if not isinstance(value, list):
            raise ValueError(f"{name} must be a list")
        result = []
        for index, row in enumerate(value):
            if not isinstance(row, Mapping):
                raise ValueError(f"{name}[{index}] must be a mapping")
            if any(k not in row for k in required):
                raise ValueError(f"{name}[{index}] is missing required fields")
            count = row["count"]
            if isinstance(count, bool) or not isinstance(count, int) or count < 0:
                raise ValueError(f"{name}[{index}].count must be a non-negative integer")
            result.append(row)
        return result

    time = rows("time_histogram", ("bin", "count"))
    spectrum = rows("spectrum_histogram", ("bin", "count"))
    spatial = rows("spatial_map", ("x_bin_px", "y_bin_px", "count"))
    joint = rows("joint_signature", ("time_bin_s", "wavelength_bin_nm", "x_bin_px", "y_bin_px", "count"))

    def finite(v, label):
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(float(v)):
            raise ValueError(f"{label} must be finite numeric data")
        return float(v)

    total = analysis.get("event_count")
    if isinstance(total, bool) or not isinstance(total, int) or total < 1:
        raise ValueError("event_count must be a positive integer")
    for name, data in (("time_histogram", time), ("spectrum_histogram", spectrum),
                       ("spatial_map", spatial), ("joint_signature", joint)):
        if sum(r["count"] for r in data) != total:
            raise ValueError(f"{name} does not conserve event_count")

    return {
        "software": "LUMEN QS-001F",
        "visualization_schema": "qs001f-photon-dashboard-v1",
        "event_count": total,
        "panels": {
            "temporal_trace": {
                "kind": "bar",
                "title": "Photon detections over time",
                "x_label": "Time from acquisition start (s)",
                "y_label": "Detected events",
                "series": [{"x": finite(r["bin"], "time bin"), "y": r["count"]} for r in time],
            },
            "spectrum": {
                "kind": "bar",
                "title": "Detected wavelength distribution",
                "x_label": "Reported wavelength (nm)",
                "y_label": "Detected events",
                "series": [{"x": finite(r["bin"], "wavelength bin"), "y": r["count"]} for r in spectrum],
            },
            "spatial_map": {
                "kind": "heatmap",
                "title": "Photon event locations",
                "x_label": "Detector x (px)",
                "y_label": "Detector y (px)",
                "points": [{"x": finite(r["x_bin_px"], "x"), "y": finite(r["y_bin_px"], "y"), "value": r["count"]} for r in spatial],
                "coordinate_status": "pixel coordinates; physical scale not inferred",
            },
            "joint_signature": {
                "kind": "event_table",
                "title": "Joint time–wavelength–position signature",
                "columns": ["time_bin_s", "wavelength_bin_nm", "x_bin_px", "y_bin_px", "count"],
                "rows": [{
                    "time_bin_s": finite(r["time_bin_s"], "joint time"),
                    "wavelength_bin_nm": finite(r["wavelength_bin_nm"], "joint wavelength"),
                    "x_bin_px": finite(r["x_bin_px"], "joint x"),
                    "y_bin_px": finite(r["y_bin_px"], "joint y"),
                    "count": r["count"],
                } for r in joint],
            },
        },
        "measurement_annotations": {
            "absolute_quantity": "not available without validated sample-specific calibration",
            "wavelength": "reported detector wavelength; calibration status must be reviewed",
            "spatial_scale": "pixels unless a traceable spatial calibration is supplied",
            "source_data": "event records supplied to QS-001F analyzer",
        },
    }
