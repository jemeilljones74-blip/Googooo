"""Replicate statistics and factorial sensitivity summaries for DL1 runs."""
from __future__ import annotations

import math
from typing import Any


def summarize_replicates(rows: list[dict[str, Any]], metric: str) -> dict[str, Any]:
    values = []
    for row in rows:
        raw = row.get("metrics", {}).get(metric)
        if isinstance(raw, bool) or not isinstance(raw, (int, float)) or not math.isfinite(raw):
            raise ValueError(f"missing or nonnumeric metric: {metric}")
        values.append(float(raw))
    if not values:
        raise ValueError("at least one replicate is required")
    n = len(values)
    mean = sum(values) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in values) / (n - 1)) if n > 1 else None
    se = sd / math.sqrt(n) if sd is not None else None
    ci = [mean - 1.96 * se, mean + 1.96 * se] if se is not None else None
    return {"n": n, "mean": mean, "sample_sd": sd, "standard_error": se,
            "ci95_normal": ci}


def analyze_factorial_design(design: dict[str, Any], metric: str) -> dict[str, Any]:
    track = design.get("track")
    rows = design.get("results")
    if not isinstance(rows, list) or not rows:
        raise ValueError("design must contain non-empty results")
    if any(row.get("track", track) != track for row in rows):
        raise ValueError("mixed tracks are not allowed")
    normalized = []
    for row in rows:
        value = row.get("metrics", {}).get(metric)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"missing or nonnumeric metric: {metric}")
        normalized.append((row.get("parameters", {}), float(value)))
    reference = normalized[0][1]
    return {"track": track, "metric": metric,
            "settings": [{"parameters": params, "mean": value,
                          "difference_from_reference": value - reference}
                         for params, value in normalized]}
