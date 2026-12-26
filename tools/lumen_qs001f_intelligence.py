"""QS-001F.6 photon-signature intelligence and comparative analysis.

Analyzes supplied event records. Statistical correlations and anomalies are
descriptive outputs; they do not by themselves establish quantum coherence,
particle identity, or a physical mechanism.
"""
from __future__ import annotations

import math
from typing import Any, Iterable, Mapping, Sequence

from tools.lumen_qs001f_instrument import validate_events


def _positive_int(name: str, value: Any) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{name} must be a positive integer")
    return value


def _finite(name: str, value: Any, *, minimum: float = 0.0) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric")
    result = float(value)
    if not math.isfinite(result) or result < minimum:
        raise ValueError(f"{name} must be finite and >= {minimum}")
    return result


def _cosine_similarity(left: Sequence[float], right: Sequence[float]) -> float:
    if len(left) != len(right) or not left:
        raise ValueError("signature vectors must have the same non-zero length")
    a = math.sqrt(sum(x*x for x in left))
    b = math.sqrt(sum(x*x for x in right))
    if a == 0 or b == 0:
        return 0.0
    return sum(x*y for x, y in zip(left, right)) / (a*b)


def _histogram(values: Sequence[float], low: float, high: float, bins: int) -> list[int]:
    counts = [0] * bins
    width = (high-low)/bins
    for value in values:
        if low <= value <= high:
            index = min(bins-1, int((value-low)/width))
            counts[index] += 1
    return counts


def _robust_anomalies(counts: Sequence[int], threshold: float) -> list[dict[str, float | int]]:
    if len(counts) < 3:
        return []
    ordered = sorted(float(x) for x in counts)
    mid = len(ordered)//2
    median = ordered[mid] if len(ordered)%2 else (ordered[mid-1]+ordered[mid])/2
    deviations = sorted(abs(x-median) for x in ordered)
    mad = deviations[mid] if len(deviations)%2 else (deviations[mid-1]+deviations[mid])/2
    scale = 1.4826*mad
    if scale == 0:
        # A zero-MAD series can still flag bins that differ from a flat baseline.
        scale = math.sqrt(max(median, 1.0))
    found = []
    for index, count in enumerate(counts):
        score = (count-median)/scale
        if abs(score) >= threshold:
            found.append({"bin_index": index, "count": count, "robust_score": score})
    return found


def analyze_photon_signatures(
    events: Iterable[Mapping[str, Any]],
    *,
    time_bins: int = 32,
    wavelength_bins: int = 32,
    spatial_bins: int = 16,
    correlation_window_s: float = 1e-6,
    correlation_bins: int = 32,
    max_pair_comparisons: int = 2_000_000,
    anomaly_threshold: float = 4.0,
    reference_signature: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Build temporal/spectral/spatial fingerprints and pair-delay statistics.

    Coordinates are detector pixels. Correlation counts are raw event-pair
    counts, not a normalized g2 estimate; exposure, detector response,
    accidental-coincidence and background corrections are not inferred.
    """
    tb = _positive_int("time_bins", time_bins)
    wb = _positive_int("wavelength_bins", wavelength_bins)
    sb = _positive_int("spatial_bins", spatial_bins)
    cb = _positive_int("correlation_bins", correlation_bins)
    pair_limit = _positive_int("max_pair_comparisons", max_pair_comparisons)
    window = _finite("correlation_window_s", correlation_window_s, minimum=1e-15)
    threshold = _finite("anomaly_threshold", anomaly_threshold, minimum=0.0)
    rows = validate_events(events)
    if not rows:
        raise ValueError("at least one event is required")

    times = [float(e["time_s"]) for e in rows]
    wavelengths = [float(e["wavelength_nm"]) for e in rows]
    xs = [float(e["x_px"]) for e in rows]
    ys = [float(e["y_px"]) for e in rows]
    t0, t1 = min(times), max(times)
    w0, w1 = min(wavelengths), max(wavelengths)
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)

    def expand(lo: float, hi: float) -> tuple[float, float]:
        if hi > lo:
            pad = (hi-lo)*1e-9
            return lo-pad, hi+pad
        pad = max(abs(lo)*1e-9, 1e-9)
        return lo-pad, hi+pad

    ta, tz = expand(t0, t1)
    wa, wz = expand(w0, w1)
    xa, xz = expand(x0, x1)
    ya, yz = expand(y0, y1)
    temporal = _histogram(times, ta, tz, tb)
    spectral = _histogram(wavelengths, wa, wz, wb)
    xhist = _histogram(xs, xa, xz, sb)
    yhist = _histogram(ys, ya, yz, sb)

    ordered_times = sorted(times)
    pair_count = len(ordered_times)*(len(ordered_times)-1)//2
    if pair_count > pair_limit:
        raise ValueError(
            f"pair comparison limit exceeded ({pair_count} > {pair_limit}); "
            "reduce events or explicitly raise max_pair_comparisons"
        )
    delays = []
    for i, earlier in enumerate(ordered_times):
        for later in ordered_times[i+1:]:
            delta = later-earlier
            if delta <= window:
                delays.append(delta)
            else:
                break
    correlation = _histogram(delays, 0.0, window, cb)

    count = len(rows)
    centroid = {"x_px": sum(xs)/count, "y_px": sum(ys)/count}
    covariance = {
        "xx_px2": sum((x-centroid["x_px"])**2 for x in xs)/count,
        "yy_px2": sum((y-centroid["y_px"])**2 for y in ys)/count,
        "xy_px2": sum((x-centroid["x_px"])*(y-centroid["y_px"]) for x,y in zip(xs,ys))/count,
    }
    vector = [v/count for v in temporal] + [v/count for v in spectral] + [v/count for v in xhist] + [v/count for v in yhist]
    comparisons = None
    if reference_signature is not None:
        ref = reference_signature.get("normalized_vector")
        if not isinstance(ref, list) or len(ref) != len(vector):
            raise ValueError("reference_signature.normalized_vector must match the generated vector length")
        ref_values = [_finite(f"reference vector[{i}]", v) for i,v in enumerate(ref)]
        comparisons = {
            "cosine_similarity": _cosine_similarity(vector, ref_values),
            "metric": "cosine similarity of normalized temporal+spectrum+x+y histograms",
            "interpretation": "similarity score only; not a probability or identity match",
        }

    return {
        "engine": "LUMEN-QS-001F.6",
        "event_count": count,
        "signature": {
            "normalized_vector": vector,
            "vector_layout": {"temporal": tb, "spectrum": wb, "x_position": sb, "y_position": sb},
            "temporal_histogram": temporal,
            "wavelength_histogram": spectral,
            "spatial_x_histogram": xhist,
            "spatial_y_histogram": yhist,
            "ranges": {"time_s": [t0,t1], "wavelength_nm": [w0,w1], "x_px": [x0,x1], "y_px": [y0,y1]},
        },
        "temporal_correlation": {
            "pair_delay_histogram": correlation,
            "correlation_window_s": window,
            "pairs_examined": pair_count,
            "pairs_within_window": len(delays),
            "normalization": "raw unordered event-pair counts; not normalized g2",
        },
        "spatial_reconstruction": {"centroid": centroid, "population_covariance": covariance},
        "anomalies": {
            "temporal_bins": _robust_anomalies(temporal, threshold),
            "spectral_bins": _robust_anomalies(spectral, threshold),
            "method": "median/MAD robust-score screening",
            "threshold": threshold,
        },
        "reference_comparison": comparisons,
        "scientific_boundaries": [
            "event correlations alone do not prove quantum coherence or entanglement",
            "no detector efficiency, dead-time, dark-count, background, or accidental-pair correction is applied here",
            "histogram ranges are derived from this event batch; cross-run comparisons require fixed calibrated bin edges",
            "spatial reconstruction is in detector pixel coordinates and is not a physical scene reconstruction",
            "anomaly flags are screening indicators, not diagnoses of physical causes",
        ],
    }
