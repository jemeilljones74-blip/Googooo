"""DL1.13 sensitivity and robustness sweeps for DL1.12 toy strategies."""
from __future__ import annotations

from itertools import product
from typing import Any

from tools.dl1_comparative_movement import (
    STRATEGIES, paired_differences, run_comparative_movement,
)


def run_robustness_sweep(
    *, seeds: list[int], attachment_levels: list[float],
    environment_shifts: list[float], trials: int = 200,
    p_forward: float = 0.55, p_backward: float = 0.15,
    response_gain: float = 0.5,
) -> dict[str, Any]:
    """Evaluate all declared control combinations using paired seed streams."""
    if not seeds or not attachment_levels or not environment_shifts:
        raise ValueError("seeds and both parameter grids must be non-empty")
    if len(set(seeds)) != len(seeds):
        raise ValueError("seeds must be unique")
    if any(not 0 <= float(x) <= 1 for x in attachment_levels):
        raise ValueError("attachment levels must be between 0 and 1")
    if any(float(x) < 0 for x in environment_shifts):
        raise ValueError("environment shifts must be nonnegative")
    cells = []
    for attach, shift in product(attachment_levels, environment_shifts):
        run = run_comparative_movement(
            seeds=seeds, trials=trials, p_forward=p_forward,
            p_backward=p_backward, p_attach=float(attach),
            environment_delta=float(shift), response_gain=response_gain,
        )
        cells.append({
            "controls": {"p_attach": float(attach), "environment_delta": float(shift)},
            "result": run,
            "paired_net_displacement": paired_differences(
                run, "net_displacement_proxy", reference="baseline"
            ),
        })
    return {
        "milestone": "DL1.13",
        "seeds": list(seeds),
        "trials_per_replicate": trials,
        "strategies": list(STRATEGIES),
        "grid": {
            "attachment_levels": list(attachment_levels),
            "environment_shifts": list(environment_shifts),
        },
        "cell_count": len(cells),
        "cells": cells,
        "interpretation": (
            "Robustness is assessed only over the supplied dimensionless grid and "
            "seeds. This is not a biological, molecular, or calibrated prediction."
        ),
    }


def summarize_robustness(sweep: dict[str, Any]) -> dict[str, Any]:
    """Summarize paired differences per strategy and control cell."""
    cells = sweep.get("cells")
    if not isinstance(cells, list) or not cells:
        raise ValueError("sweep must contain non-empty cells")
    summaries = []
    for cell in cells:
        comparisons = {}
        for row in cell["paired_net_displacement"]["paired_differences"]:
            comparisons.setdefault(row["strategy"], []).append(float(row["difference"]))
        by_strategy = {}
        for strategy, values in comparisons.items():
            n = len(values)
            mean = sum(values) / n
            spread = max(values) - min(values) if n > 1 else 0.0
            by_strategy[strategy] = {
                "paired_seed_count": n,
                "mean_difference": mean,
                "minimum_difference": min(values),
                "maximum_difference": max(values),
                "range": spread,
                "sign_consistent": all(x >= 0 for x in values) or all(x <= 0 for x in values),
            }
        summaries.append({"controls": cell["controls"], "strategies_vs_baseline": by_strategy})
    return {
        "milestone": "DL1.13",
        "metric": "net_displacement_proxy",
        "summaries": summaries,
        "interpretation": (
            "Sign consistency and ranges describe only the tested paired seeds and "
            "parameter grid; they are not generalization guarantees."
        ),
    }
