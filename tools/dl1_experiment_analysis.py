"""DL1.11 descriptive uncertainty and parameter-effect summaries.

Uses replicate-level descriptive statistics only. Normal-approximation intervals
are summaries, not guarantees of calibrated uncertainty or biological inference.
"""
from __future__ import annotations

import math
from collections import defaultdict
from typing import Any


def summarize_replicates(rows: list[dict[str, Any]], metric: str) -> dict[str, Any]:
    """Summarize one numeric metric across independent seeded replicate rows."""
    values = []
    for row in rows:
        value = row.get("metrics", {}).get(metric)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"metric {metric!r} must be numeric in every replicate")
        values.append(float(value))
    if not values:
        raise ValueError("at least one replicate is required")
    n = len(values)
    mean = sum(values) / n
    if n < 2:
        return {"n": n, "mean": mean, "sample_sd": None, "standard_error": None,
                "ci95_normal": None}
    variance = sum((x - mean) ** 2 for x in values) / (n - 1)
    sd = math.sqrt(variance)
    se = sd / math.sqrt(n)
    return {"n": n, "mean": mean, "sample_sd": sd, "standard_error": se,
            "ci95_normal": [mean - 1.96 * se, mean + 1.96 * se]}


def analyze_factorial_design(design: dict[str, Any], metric: str) -> dict[str, Any]:
    """Group replicates by exact parameter setting and compare to reference setting."""
    rows = design.get("results")
    if not isinstance(rows, list) or not rows:
        raise ValueError("design must contain non-empty results")
    track = design.get("track")
    if any(row.get("track") != track for row in rows):
        raise ValueError("mixed experiment tracks cannot be analyzed together")
    grouped: dict[tuple, list[dict[str, Any]]] = defaultdict(list)
    parameter_maps = {}
    for row in rows:
        params = row.get("parameters")
        if not isinstance(params, dict):
            raise ValueError("each replicate must include a parameter mapping")
        key = tuple(sorted(params.items()))
        grouped[key].append(row)
        parameter_maps[key] = dict(sorted(params.items()))
    ordered = sorted(grouped, key=repr)
    summaries = []
    reference_mean = None
    for index, key in enumerate(ordered):
        summary = summarize_replicates(grouped[key], metric)
        if index == 0:
            reference_mean = summary["mean"]
        summaries.append({
            "parameters": parameter_maps[key],
            **summary,
            "difference_from_reference": summary["mean"] - reference_mean,
            "is_reference": index == 0,
        })
    return {
        "track": track,
        "metric": metric,
        "reference_parameters": parameter_maps[ordered[0]],
        "settings": summaries,
        "interpretation": "Descriptive within-track comparison; normal intervals are approximate and do not establish causality or biological validity.",
    }
