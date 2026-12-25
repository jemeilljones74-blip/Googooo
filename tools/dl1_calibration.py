"""DL1.19 calibration diagnostics for matched model/observation pairs.

This module reports numerical agreement only. It does not estimate biological
truth, infer molecular mechanisms, or turn synthetic data into experiments.
"""
from __future__ import annotations

from math import sqrt
from statistics import mean
from typing import Any


def validate_pairs(pairs: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    if not isinstance(pairs, list) or len(pairs) < 2:
        return ["at least two matched pairs are required"]
    required = ("pair_id", "system_class", "observable", "unit",
                "comparability_group", "observed", "predicted",
                "observed_sigma", "predicted_sigma", "source")
    for i, pair in enumerate(pairs):
        if not isinstance(pair, dict):
            errors.append(f"pair {i}: must be a mapping")
            continue
        for key in required:
            if key not in pair or pair[key] is None:
                errors.append(f"pair {i}: missing:{key}")
        for key in ("observed", "predicted", "observed_sigma", "predicted_sigma"):
            value = pair.get(key)
            if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float))):
                errors.append(f"pair {i}: invalid:{key}")
        for key in ("observed_sigma", "predicted_sigma"):
            value = pair.get(key)
            if isinstance(value, (int, float)) and value < 0:
                errors.append(f"pair {i}: negative:{key}")
    if not errors:
        for key in ("system_class", "observable", "unit", "comparability_group"):
            if len({p[key] for p in pairs}) != 1:
                errors.append(f"pairs are not matched on {key}")
    return errors


def calibration_diagnostics(pairs: list[dict[str, Any]]) -> dict[str, Any]:
    """Calculate error diagnostics for matched, same-context numeric pairs."""
    errors = validate_pairs(pairs)
    if errors:
        raise ValueError("; ".join(errors))
    residuals = [float(p["predicted"]) - float(p["observed"]) for p in pairs]
    absolute = [abs(x) for x in residuals]
    squared = [x * x for x in residuals]
    standardized = []
    for p, residual in zip(pairs, residuals):
        combined_sigma = sqrt(float(p["observed_sigma"]) ** 2 + float(p["predicted_sigma"]) ** 2)
        if combined_sigma > 0:
            standardized.append(residual / combined_sigma)
    n = len(pairs)
    return {
        "pair_count": n,
        "system_class": pairs[0]["system_class"],
        "observable": pairs[0]["observable"],
        "unit": pairs[0]["unit"],
        "comparability_group": pairs[0]["comparability_group"],
        "mean_bias": mean(residuals),
        "mae": mean(absolute),
        "rmse": sqrt(mean(squared)),
        "max_absolute_error": max(absolute),
        "mean_standardized_residual": mean(standardized) if standardized else None,
        "within_combined_1sigma_fraction": (
            sum(abs(x) <= 1 for x in standardized) / len(standardized)
            if standardized else None
        ),
        "interpretation": (
            "Descriptive agreement diagnostics for the supplied matched pairs only; "
            "not proof of predictive validity or biological mechanism."
        ),
    }
