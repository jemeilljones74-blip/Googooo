"""DL1.14 paired robustness uncertainty summaries.

Percentile bootstrap intervals describe variation across the supplied paired
seed replicates only; they are not calibrated biological confidence intervals.
"""
from __future__ import annotations

import random
from typing import Any


def bootstrap_paired_summary(
    differences: list[float], *, seed: int = 0, resamples: int = 2000,
) -> dict[str, Any]:
    """Summarize paired differences with deterministic percentile bootstrap."""
    if not differences:
        raise ValueError("at least one paired difference is required")
    if resamples <= 0:
        raise ValueError("resamples must be positive")
    values = [float(x) for x in differences]
    if any(not (-float("inf") < x < float("inf")) for x in values):
        raise ValueError("differences must be finite")
    ordered = sorted(values)
    n = len(values)
    mean = sum(values) / n
    median = ordered[n // 2] if n % 2 else (ordered[n // 2 - 1] + ordered[n // 2]) / 2
    result = {
        "n": n,
        "mean_difference": mean,
        "median_difference": median,
        "minimum": ordered[0],
        "maximum": ordered[-1],
        "sign_consistency": all(x >= 0 for x in values) or all(x <= 0 for x in values),
        "bootstrap_resamples": resamples,
        "bootstrap_seed": seed,
        "percentile_interval_95": None,
        "interval_note": "At least two paired seeds are required for an interval.",
    }
    if n < 2:
        return result
    rng = random.Random(seed)
    means = []
    for _ in range(resamples):
        sample = [values[rng.randrange(n)] for _ in range(n)]
        means.append(sum(sample) / n)
    means.sort()
    lo = means[int(0.025 * (resamples - 1))]
    hi = means[int(0.975 * (resamples - 1))]
    result["percentile_interval_95"] = [lo, hi]
    result["interval_note"] = (
        "Percentile bootstrap interval over supplied paired seed differences; "
        "not a calibrated biological or population-level interval."
    )
    return result


def analyze_robustness_uncertainty(
    sweep: dict[str, Any], *, bootstrap_seed: int = 0, resamples: int = 2000,
) -> dict[str, Any]:
    """Produce per-cell, per-strategy paired uncertainty summaries."""
    cells = sweep.get("cells")
    if not isinstance(cells, list) or not cells:
        raise ValueError("sweep must contain non-empty cells")
    output = []
    for cell_index, cell in enumerate(cells):
        paired = cell.get("paired_net_displacement", {}).get("paired_differences", [])
        by_strategy: dict[str, list[float]] = {}
        for row in paired:
            strategy = row.get("strategy")
            value = row.get("difference")
            if not isinstance(strategy, str) or isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError("paired rows must contain strategy and numeric difference")
            by_strategy.setdefault(strategy, []).append(float(value))
        summaries = {
            strategy: bootstrap_paired_summary(
                values, seed=bootstrap_seed + cell_index * 101 + strategy_index,
                resamples=resamples,
            )
            for strategy_index, (strategy, values) in enumerate(sorted(by_strategy.items()))
        }
        output.append({"controls": cell.get("controls", {}), "strategies_vs_baseline": summaries})
    return {
        "milestone": "DL1.14",
        "metric": "net_displacement_proxy",
        "bootstrap_seed": bootstrap_seed,
        "resamples": resamples,
        "cells": output,
        "interpretation": (
            "Uncertainty summaries describe only paired seed variation in this "
            "dimensionless toy model; they do not establish biological validity."
        ),
    }
