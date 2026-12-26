"""QS-001F.4 vendor-neutral detector event ingestion and correction layer."""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from typing import Any, Iterable, Mapping, TextIO


REQUIRED_EVENT_FIELDS = ("time_s", "wavelength_nm", "x_px", "y_px")


def _number(name: str, value: Any, *, minimum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite")
    if minimum is not None and result < minimum:
        raise ValueError(f"{name} must be >= {minimum}")
    return result


def validate_events(events: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Normalize events while retaining optional vendor fields."""
    normalized = []
    for index, event in enumerate(events):
        if not isinstance(event, Mapping):
            raise ValueError(f"event {index} must be an object")
        row = dict(event)
        for field in REQUIRED_EVENT_FIELDS:
            if field not in row:
                raise ValueError(f"event {index} missing {field}")
        row["time_s"] = _number(f"event {index} time_s", row["time_s"])
        row["wavelength_nm"] = _number(
            f"event {index} wavelength_nm", row["wavelength_nm"], minimum=0
        )
        row["x_px"] = _number(f"event {index} x_px", row["x_px"])
        row["y_px"] = _number(f"event {index} y_px", row["y_px"])
        if "channel" in row and row["channel"] is not None:
            if isinstance(row["channel"], bool) or not isinstance(row["channel"], (str, int)):
                raise ValueError(f"event {index} channel must be string or integer")
        normalized.append(row)
    if not normalized:
        raise ValueError("at least one event is required")
    return normalized


def load_events(source: str | Path | TextIO, *, format: str | None = None) -> list[dict[str, Any]]:
    """Load CSV, JSON array/object, or JSONL into the normalized event schema."""
    close_after = False
    if hasattr(source, "read"):
        handle = source
        inferred = format
    else:
        path = Path(source)
        handle = path.open("r", encoding="utf-8", newline="")
        close_after = True
        inferred = format or path.suffix.lower().lstrip(".")
    try:
        kind = (inferred or "").lower()
        if kind == "csv":
            rows = list(csv.DictReader(handle))
            # CSV values arrive as strings; convert only the required numeric fields.
            for row in rows:
                for field in REQUIRED_EVENT_FIELDS:
                    if field in row:
                        try:
                            row[field] = float(row[field])
                        except (TypeError, ValueError) as exc:
                            raise ValueError(f"CSV field {field} must be numeric") from exc
                if "channel" in row and row["channel"] == "":
                    row["channel"] = None
        elif kind in ("json", "jsonl", "ndjson"):
            if kind == "json":
                payload = json.load(handle)
                rows = payload.get("events") if isinstance(payload, dict) else payload
            else:
                rows = [json.loads(line) for line in handle if line.strip()]
        else:
            raise ValueError("format must be csv, json, or jsonl")
        if not isinstance(rows, list):
            raise ValueError("event file must contain an array or an object with an events array")
        return validate_events(rows)
    finally:
        if close_after:
            handle.close()


def synchronize_timestamps(
    events: Iterable[Mapping[str, Any]], *, offset_s: float | None = None,
    scale: float = 1.0, sync_metadata: Mapping[str, Any] | None = None
) -> dict[str, Any]:
    """Apply explicit affine clock mapping: synchronized_t = raw_t * scale + offset."""
    rows = validate_events(events)
    scale_value = _number("scale", scale, minimum=1e-15)
    if offset_s is None:
        return {
            "events": rows, "clock_status": "unsynchronized",
            "clock_mapping": None,
            "warning": "No clock offset supplied; timestamps remain on the source clock."
        }
    offset = _number("offset_s", offset_s)
    output = []
    for row in rows:
        updated = dict(row)
        updated["time_s_raw"] = row["time_s"]
        updated["time_s"] = row["time_s"] * scale_value + offset
        output.append(updated)
    return {
        "events": output, "clock_status": "mapped_from_supplied_metadata",
        "clock_mapping": {"scale": scale_value, "offset_s": offset,
                          "source": dict(sync_metadata or {})},
        "warning": "Mapping accuracy depends on external clock calibration and sync-marker quality."
    }


def calibrate_wavelengths(
    events: Iterable[Mapping[str, Any]], coefficients: Iterable[float], *,
    raw_range_nm: tuple[float, float]
) -> dict[str, Any]:
    """Apply polynomial wavelength calibration; coefficients are ascending powers."""
    rows = validate_events(events)
    coeffs = [_number("polynomial coefficient", c) for c in coefficients]
    if not coeffs:
        raise ValueError("at least one wavelength coefficient is required")
    low = _number("raw_range lower bound", raw_range_nm[0], minimum=0)
    high = _number("raw_range upper bound", raw_range_nm[1], minimum=0)
    if high <= low:
        raise ValueError("raw wavelength range must be increasing")

    def evaluate(x: float) -> float:
        return sum(c * (x ** power) for power, c in enumerate(coeffs))

    # A monotonicity screen on a dense grid prevents ambiguous inverse mapping.
    values = [evaluate(low + (high-low)*i/100) for i in range(101)]
    differences = [b-a for a, b in zip(values, values[1:])]
    if any(d <= 0 for d in differences) and any(d >= 0 for d in differences):
        raise ValueError("wavelength calibration must be strictly monotonic over raw_range_nm")
    if any(not math.isfinite(v) or v <= 0 for v in values):
        raise ValueError("calibrated wavelength must remain finite and positive")
    calibrated = []
    for row in rows:
        raw = row["wavelength_nm"]
        if raw < low or raw > high:
            raise ValueError("event wavelength lies outside the calibrated raw range")
        updated = dict(row)
        updated["wavelength_nm_raw"] = raw
        updated["wavelength_nm"] = evaluate(raw)
        calibrated.append(updated)
    return {
        "events": calibrated,
        "wavelength_calibration": {
            "polynomial_coefficients_ascending": coeffs,
            "raw_range_nm": [low, high],
            "calibrated_range_nm": [min(values), max(values)]
        }
    }


def subtract_background(
    sample_counts: int, sample_exposure_s: float, background_counts: int,
    background_exposure_s: float, *, settings_match: bool
) -> dict[str, Any]:
    """Subtract exposure-normalized background; preserve signed result and raw inputs."""
    for name, value in (("sample_counts", sample_counts), ("background_counts", background_counts)):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{name} must be a non-negative integer")
    sample_t = _number("sample_exposure_s", sample_exposure_s, minimum=1e-15)
    background_t = _number("background_exposure_s", background_exposure_s, minimum=1e-15)
    if settings_match is not True:
        raise ValueError("sample and background acquisition settings must be confirmed as matched")
    sample_rate = sample_counts / sample_t
    background_rate = background_counts / background_t
    corrected_rate = sample_rate - background_rate
    variance_rate = sample_counts/(sample_t**2) + background_counts/(background_t**2)
    return {
        "raw_sample_counts": sample_counts, "raw_background_counts": background_counts,
        "sample_rate_counts_per_s": sample_rate,
        "background_rate_counts_per_s": background_rate,
        "background_subtracted_rate_counts_per_s": corrected_rate,
        "approximate_standard_uncertainty_counts_per_s": math.sqrt(variance_rate),
        "settings_match_confirmed": True,
        "note": "Signed corrected rate is retained; negative values are not silently clipped."
    }


def correct_nonparalyzable_dead_time(
    observed_counts: int, exposure_s: float, dead_time_s: float
) -> dict[str, Any]:
    """Correct count rate under the explicitly assumed nonparalyzable detector model."""
    if isinstance(observed_counts, bool) or not isinstance(observed_counts, int) or observed_counts < 0:
        raise ValueError("observed_counts must be a non-negative integer")
    exposure = _number("exposure_s", exposure_s, minimum=1e-15)
    tau = _number("dead_time_s", dead_time_s, minimum=0)
    observed_rate = observed_counts / exposure
    occupancy = observed_rate * tau
    if occupancy >= 1:
        raise ValueError("observed_rate * dead_time_s must be < 1; correction is invalid near saturation")
    corrected_rate = observed_rate / (1.0 - occupancy)
    return {
        "observed_rate_counts_per_s": observed_rate,
        "corrected_rate_counts_per_s": corrected_rate,
        "dead_time_s": tau,
        "model": "nonparalyzable",
        "occupancy_fraction": occupancy,
        "note": "Model-specific correction; verify detector model and dead time experimentally."
    }


class EventBatchAdapter:
    """Base interface for adapters that yield already-acquired event batches."""
    def iter_batches(self, batches: Iterable[Iterable[Mapping[str, Any]]]):
        for batch_index, batch in enumerate(batches):
            yield {"batch_index": batch_index, "events": validate_events(batch)}

